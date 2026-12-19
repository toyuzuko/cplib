#!/usr/bin/env python3

from __future__ import annotations

import argparse
import ast
import builtins
import doctest
import re
import textwrap
from dataclasses import dataclass
from itertools import groupby
from pathlib import Path
from typing import Iterable

if __package__:
    from . import japanese_docs
else:
    import japanese_docs


ROOT = Path(__file__).resolve().parents[1]
CPLIB = ROOT / 'cplib'
SIGNATURE_LIMIT = 96
Function = ast.FunctionDef | ast.AsyncFunctionDef

PACKAGES = tuple(sorted(path.name for path in CPLIB.iterdir() if (path / '__init__.py').is_file()))


@dataclass(frozen=True)
class Api:
    package: str
    module: str
    name: str
    kind: str
    signature: str
    complexity: str
    lineno: int
    node: ast.ClassDef | Function
    exports: frozenset[str]
    mixins: tuple[tuple[str, ast.ClassDef], ...]

    @property
    def key(self) -> str:
        return f'{self.package}/{self.module}::{self.name}'


def public_modules(package_dir: Path) -> list[Path]:
    modules = []
    for path in sorted(package_dir.glob('*.py')):
        if path.name.startswith('_'):
            continue
        modules.append(path)
    return modules


def annotation_text(node: ast.AST | None) -> str:
    if node is None:
        return ''
    return ast.unparse(node).replace('\n', ' ')


def default_text(node: ast.AST) -> str:
    return ast.unparse(node).replace('\n', ' ')


def format_arg(arg: ast.arg, default: ast.AST | None = None) -> str:
    text = arg.arg
    ann = annotation_text(arg.annotation)
    if ann:
        text += f': {ann}'
    if default is not None:
        text += f' = {default_text(default)}'
    return text


def function_signature(
    name: str, node: Function, *, drop_self: bool = False, include_return: bool = True
) -> str:
    args = node.args
    positional = list(args.posonlyargs) + list(args.args)
    if drop_self and positional and positional[0].arg in {'self', 'cls'}:
        positional = positional[1:]

    defaults: list[ast.AST | None] = [None] * (len(positional) - len(args.defaults)) + list(args.defaults)
    parts = [format_arg(arg, default) for arg, default in zip(positional, defaults)]

    posonly_count = len(args.posonlyargs)
    if drop_self and node.args.posonlyargs and node.args.posonlyargs[0].arg in {'self', 'cls'}:
        posonly_count -= 1
    if posonly_count > 0:
        parts.insert(posonly_count, '/')

    if args.vararg is not None:
        parts.append('*' + format_arg(args.vararg))
    elif args.kwonlyargs:
        parts.append('*')

    for arg, default in zip(args.kwonlyargs, args.kw_defaults):
        parts.append(format_arg(arg, default))

    if args.kwarg is not None:
        parts.append('**' + format_arg(args.kwarg))

    ret = annotation_text(node.returns)
    suffix = f' -> {ret}' if include_return and ret else ''
    return format_signature(name, parts, suffix)


def format_signature(name: str, parts: list[str], suffix: str) -> str:
    signature = f'{name}({", ".join(parts)}){suffix}'
    if len(signature) > SIGNATURE_LIMIT and parts:
        return f'{name}(\n' + ''.join(f'    {part},\n' for part in parts) + ')' + suffix
    return signature


def constructor(node: ast.ClassDef) -> Function | None:
    return next((m for m in node.body if isinstance(m, Function) and m.name == '__init__'), None)


def base_name(base: ast.expr) -> str:
    return annotation_text(base.value if isinstance(base, ast.Subscript) else base)


def specialize(signature: str, cls: ast.ClassDef, parent: ast.ClassDef) -> str:
    """Show concrete types for methods provided by a generic helper."""
    base = next((b for b in cls.bases if base_name(b) == parent.name), None)
    generic = next((b for b in parent.bases if base_name(b) == 'Generic'), None)
    if isinstance(base, ast.Subscript) and isinstance(generic, ast.Subscript) and isinstance(generic.slice, ast.Name):
        actual = annotation_text(base.slice)
        signature = re.sub(rf'\b{generic.slice.id}\b', actual, signature)
        signature = signature.replace(f'{actual} | {actual}', actual)
    return signature


def class_signature(node: ast.ClassDef, parents: list[ast.ClassDef]) -> str:
    for cls in [node, *parents]:
        init = constructor(cls)
        if init:
            signature = function_signature(node.name, init, drop_self=True, include_return=False)
            return specialize(signature, node, cls)
    bases = {base_name(b) for b in node.bases}
    if 'NamedTuple' in bases or any(annotation_text(d).split('(')[0] == 'dataclass' for d in node.decorator_list):
        fields = [
            format_arg(ast.arg(arg=f.target.id, annotation=f.annotation), f.value)
            for f in node.body if isinstance(f, ast.AnnAssign) and isinstance(f.target, ast.Name)
        ]
        return format_signature(node.name, fields, '')
    if 'Enum' in bases or 'Protocol' in bases:
        return f'class {node.name}({", ".join(map(annotation_text, node.bases))})'
    return f'class {node.name}'


def package_exports(directory: Path) -> frozenset[str]:
    init = directory / '__init__.py'
    if init.is_file():
        for node in ast.parse(init.read_text(encoding='utf-8')).body:
            if isinstance(node, ast.Assign) and annotation_text(node.targets[0]) == '__all__':
                return frozenset(ast.literal_eval(node.value))
    return frozenset()


def base_classes(package: str, path: Path, tree: ast.Module) -> dict[str, tuple[str, ast.ClassDef]]:
    """Locate local parents and shared private helpers without importing the library."""
    classes = {n.name: (path.name, n) for n in tree.body if isinstance(n, ast.ClassDef)}
    for node in tree.body:
        if isinstance(node, ast.ImportFrom) and node.module and node.module.startswith(f'cplib.{package}._'):
            module = path.parent.joinpath(*node.module.split('.')[2:])
            helper = module / '__init__.py' if module.is_dir() else module.with_suffix('.py')
            imported = {a.name: a.asname or a.name for a in node.names}
            for cls in ast.parse(helper.read_text(encoding='utf-8')).body:
                if isinstance(cls, ast.ClassDef) and cls.name in imported:
                    classes[imported[cls.name]] = (helper.relative_to(path.parent).as_posix(), cls)
    return classes


def extract_complexity(doc: str | None, label: str) -> str:
    if not doc:
        return ''
    lines = doc.splitlines()
    pattern = re.compile(rf'^\s*{re.escape(label)} Complexit(?:y|ies):\s*(.*)$')
    for i, line in enumerate(lines):
        match = pattern.match(line)
        if not match:
            continue
        parts = [cleanup_complexity(match.group(1))] if match.group(1).strip() else []
        indent = len(line) - len(line.lstrip())
        for next_line in lines[i + 1:]:
            if not next_line.strip():
                continue
            if len(next_line) - len(next_line.lstrip()) <= indent:
                break
            stripped = next_line.strip()
            if parts and re.match(r'^[-*]\s', stripped):
                parts[-1] += ';'
            parts.append(cleanup_complexity(stripped))
        return ' '.join(parts)
    return ''


def cleanup_complexity(text: str) -> str:
    text = text.strip()
    if not text:
        return ''
    text = re.sub(r'^[-*]\s*', '', text)
    return text


def extract_apis(package: str, module_path: Path) -> list[Api]:
    tree = ast.parse(module_path.read_text(encoding='utf-8'), filename=str(module_path))
    apis: list[Api] = []
    exports = package_exports(module_path.parent)
    bases = base_classes(package, module_path, tree)
    for item in tree.body:
        if not isinstance(item, ast.ClassDef | Function) or item.name.startswith('_'):
            continue
        if any(annotation_text(d) == 'overload' for d in item.decorator_list):
            continue
        doc = ast.get_docstring(item)
        mixins = ()
        if isinstance(item, ast.ClassDef):
            parents = [bases[name] for b in item.bases if (name := base_name(b)) in bases]
            mixins = tuple((path, cls) for path, cls in parents if path != module_path.name or cls.name.startswith('_'))
            kind = 'class'
            signature = class_signature(item, [cls for _, cls in parents])
        else:
            kind = 'function'
            signature = function_signature(item.name, item)
        apis.append(Api(
            package=package,
            module=module_path.name,
            name=item.name,
            kind=kind,
            signature=signature,
            exports=exports,
            mixins=mixins,
            complexity=extract_complexity(doc, 'Space' if kind == 'class' else 'Time'),
            lineno=item.lineno,
            node=item,
        ))
    return apis


def collect(selected: Iterable[str] = PACKAGES) -> dict[str, dict[str, list[Api]]]:
    packages: dict[str, dict[str, list[Api]]] = {}
    for package in selected:
        package_dir = CPLIB / package
        modules: dict[str, list[Api]] = {}
        for module_path in public_modules(package_dir):
            modules[module_path.name] = extract_apis(package, module_path)
        packages[package] = modules
    return packages


def escape_cell(text: str) -> str:
    text = text or '—'
    text = text.replace('\n', ' ')
    text = text.replace('|', '\\|')
    return text


INDEX_START = '<!-- BEGIN GENERATED API -->'
INDEX_END = '<!-- END GENERATED API -->'
GENERATED = '<!-- Generated by scripts/generate_readmes.py from source docstrings. -->'


def markdown_doc(node: ast.ClassDef | Function) -> str:
    return re.sub(r':(?:func|class|meth|attr|mod|data):(?=`)', '', ast.get_docstring(node) or '')


def summary(node: ast.ClassDef | Function) -> str:
    """Keep wrapped sentences intact in the index."""
    doc = markdown_doc(node)
    paragraph = ' '.join(doc.split('\n\n', 1)[0].split())
    return re.split(r'(?<=\.)\s+(?=[A-Z])', paragraph, maxsplit=1)[0]


def update_index(readme: str, modules: dict[str, list[Api]]) -> str:
    if readme.count(INDEX_START) != 1 or readme.count(INDEX_END) != 1 or readme.index(INDEX_START) > readme.index(INDEX_END):
        raise ValueError('Expected exactly one BEGIN/END GENERATED API pair in README.md')
    before = readme.split(INDEX_START)[0]
    after = readme.split(INDEX_END)[1]
    lines = [INDEX_START, '', '## API reference', '']
    for filename, apis in sorted(modules.items()):
        if not apis:
            continue
        path = f'docs/{Path(filename).stem}.md'
        lines += [
            f'### [`{filename}`]({path})', '',
            '| API | Kind | Purpose |',
            '| --- | --- | --- |',
        ]
        for api in apis:
            link = f'[`{api.name}`]({path}#{api.name.lower()})'
            lines.append(f'| {link} | {api.kind} | {escape_cell(summary(api.node))} |')
        lines.append('')
    return before + '\n'.join([*lines, INDEX_END]) + after


def solution_links() -> dict[tuple[str, str], list[str]]:
    links: dict[tuple[str, str], list[str]] = {}
    for directory, judge in [('library_checker', 'Library Checker'), ('aoj', 'AOJ')]:
        for path in sorted((ROOT / 'test' / directory).glob('*.test.py')):
            tree = ast.parse(path.read_text(encoding='utf-8'), filename=str(path))
            for item in ast.walk(tree):
                if not isinstance(item, ast.ImportFrom) or not item.module:
                    continue
                if not item.module.startswith('cplib.'):
                    continue
                for alias in item.names:
                    title = path.name.removesuffix('.test.py')
                    link = f'[{judge} · {title}](../../../{path.relative_to(ROOT).as_posix()})'
                    links.setdefault((item.module, alias.name), []).append(link)
    return links


SECTION = re.compile(
    r'^(Args|Attributes|Returns|Yields|Raises|Examples?|Notes|References?|Methods|Algorithm|Warning|Strategy|Implementation Details|'
    r'(?:Time|Space) Complexit(?:y|ies)|Callback Contract|Complexity Notation|'
    r'Mathematical Model|Potential Convention|Requirements|Type Parameters|'
    r'Value Ownership|Version Contract|IMPORTANT CONDITIONS):[ \t]*', re.MULTILINE
)


def sections(node: ast.ClassDef | Function) -> dict[str, str]:
    doc = markdown_doc(node)
    parts = SECTION.split(doc)
    result = {'': parts[0].strip()}
    for key, body in zip(parts[1::2], parts[2::2]):
        # Unindented prose after a field list belongs outside the table.
        prose = ''
        if key in {'Args', 'Raises', 'Attributes'}:
            split = re.split(r'\n\n(?=\S)', body, maxsplit=1)
            body, prose = split[0], split[-1] if len(split) > 1 else ''
        body = textwrap.dedent(body).strip()
        if key == 'Args' and body in {'None', 'None.'}:
            continue
        result[key] = (result.get(key, '') + '\n\n' + body).strip()
        if prose.strip():
            result[f'after {key}'] = textwrap.dedent(prose).strip()
    return result


def field_table(label: str, body: str, function: Function | None) -> str:
    types = {}
    if function and label == 'Args':
        args = function.args
        types = {a.arg: annotation_text(a.annotation) for a in [*args.posonlyargs, *args.args, *args.kwonlyargs]}
        if args.vararg:
            types['*' + args.vararg.arg] = annotation_text(args.vararg.annotation)
        if args.kwarg:
            types['**' + args.kwarg.arg] = annotation_text(args.kwarg.annotation)
    title = {'Args': 'Parameter', 'Attributes': 'Attribute', 'Raises': 'Exception'}[label]
    rows = []
    for entry in re.split(r'\n(?=\S)', body):
        match = re.fullmatch(r'([\w*]+)(?: \((.*?)\))?:\s*(.*)', entry, re.DOTALL)
        if not match:
            return f'**{label}**\n\n{body}'
        name, annotation, description = match.groups()
        if label == 'Args':
            annotation = types.get(name) or annotation
            type_cell = f'`{escape_cell(annotation)}`' if annotation else '—'
            rows.append(f'| `{name}` | {type_cell} | {escape_cell(" ".join(description.split()))} |')
        else:
            name = name + (f' ({annotation})' if annotation else '')
            rows.append(f'| `{escape_cell(name)}` | {escape_cell(" ".join(description.split()))} |')
    if label == 'Args':
        return '\n'.join(['| Parameter | Type | Description |', '| --- | --- | --- |', *rows])
    return '\n'.join([f'| {title} | Description |', '| --- | --- |', *rows])


def render_transcript(transcript: str, api: Api) -> str:
    examples = doctest.DocTestParser().get_examples(transcript)
    # Examples run in their defining module's namespace in doctest. Restore
    # dependencies such as Point or Graph when copying one block in isolation.
    tree = ast.parse('\n'.join(ex.source for ex in examples))
    bound = set(dir(builtins)) - {api.name}
    referenced = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            (referenced if isinstance(node.ctx, ast.Load) else bound).add(node.id)
        elif isinstance(node, ast.alias):
            bound.add(node.asname or node.name.split('.')[0])
        elif isinstance(node, ast.arg):
            bound.add(node.arg)
        elif isinstance(node, ast.ClassDef | Function):
            bound.add(node.name)
    names = sorted(referenced - bound) or [api.name]
    module = f'cplib.{api.package}'
    if not api.exports.issuperset(names):
        module += '.' + Path(api.module).stem
    statement = f'from {module} import {", ".join(names)}'
    if any(ex.exc_msg or ex.options.get(doctest.SKIP) or len(ex.want.splitlines()) > 1 for ex in examples):
        return f'```pycon\n>>> {statement}\n{transcript}\n```'

    # Strip prompts in place to retain comment-only lines omitted by doctest.
    lines = [statement, '']
    for line in transcript.splitlines():
        if line.startswith(('>>>', '...')):
            lines.append(line[4:])
        elif not line:
            lines.append('')
        else:
            _, marker, comment = lines[-1].partition('  # ')
            if not marker:
                lines[-1] += f'  # => {line}'
            elif not (comment == line or comment.startswith(line + ' ') or comment.endswith('= ' + line)):
                lines[-1] += f'  => {line}'
    return '```python\n' + '\n'.join(lines) + '\n```'


def render_examples(body: str, api: Api) -> str:
    blocks = []
    paragraphs = re.split(r'\n\s*\n', body)
    for is_code, group in groupby(paragraphs, key=lambda p: p.startswith('>>>')):
        block = '\n\n'.join(group)
        blocks.append(render_transcript(block, api) if is_code else block)
    return '\n\n'.join(blocks)


def render_sections(
    parts: dict[str, str], api: Api, function: Function | None = None
) -> list[str]:
    blocks = []
    for key, body in parts.items():
        if not body:
            continue
        if not key or key.startswith('after '):
            blocks.append(body)
        elif key in {'Args', 'Attributes', 'Raises'}:
            blocks.append(field_table(key, body, function))
        elif key in {'Example', 'Examples'}:
            label = 'Construction example' if function and function.name == '__init__' else key
            blocks.append(f'**{label}**\n\n' + render_examples(body, api))
        else:
            label = {'Time Complexity': 'Time', 'Space Complexity': 'Space'}.get(key, key)
            if function and function.name == '__init__':
                label = {'Time': 'Construction time', 'Space': 'Construction space'}.get(label, label)
            separator = '\n\n' if '\n' in body or body.startswith('- ') else ' — '
            blocks.append(f'**{label}**{separator}{body}')
    return blocks


def render_members(api: Api, cls: ast.ClassDef, names: set[str]) -> list[str]:
    blocks = []
    for base in cls.bases:
        parent = base.value if isinstance(base, ast.Subscript) else base
        if isinstance(parent, ast.Name) and parent.id in names:
            blocks.append(f'Inherits methods from [`{parent.id}`](#{parent.id.lower()}).')
    members = {}
    for filename, owner in [(api.module, cls), *api.mixins]:
        for node in owner.body:
            if not isinstance(node, Function) or node.name in {'__init__', '__post_init__'}:
                continue
            if node.name.startswith('_') and not node.name.endswith('__'):
                continue
            decorators = {annotation_text(d) for d in node.decorator_list}
            if 'overload' not in decorators:
                members.setdefault(node.name, (node, decorators, filename, owner))
    if members or blocks:
        blocks.insert(0, f'### `{cls.name}` methods')
    if not members:
        return blocks
    show_time = any(extract_complexity(ast.get_docstring(m), 'Time') for m, _, _, _ in members.values())
    rows = ['| Member | Purpose | Time |', '| --- | --- | --- |'] if show_time else [
        '| Member | Purpose |', '| --- | --- |'
    ]
    details = []
    for node, decorators, filename, owner in sorted(members.values(), key=lambda pair: pair[0].name.startswith('__')):
        name = f'{cls.name}.{node.name}'
        link = f'[`{node.name}`](#{name.lower().replace(".", "")})'
        time = extract_complexity(markdown_doc(node), 'Time')
        cost = f' {escape_cell(time)} |' if show_time else ''
        rows.append(f'| {link} | {escape_cell(summary(node))} |{cost}')
        if 'property' in decorators:
            signature = f'{node.name}: {annotation_text(node.returns)}'
        else:
            signature = function_signature(node.name, node, drop_self=True)
            if 'classmethod' in decorators or 'staticmethod' in decorators:
                signature = f'{cls.name}.{signature}'
        signature = specialize(signature, cls, owner)
        details += [
            f'### `{name}`',
            f'[{cls.name} methods](#{cls.name.lower()}-methods) · [Source](../{filename}#L{node.lineno})',
            f'```python\n{signature}\n```',
            *render_sections(sections(node), api, node),
        ]
    return [*blocks, '\n'.join(rows), *details]


def render_reference(apis: list[Api], solutions: dict[tuple[str, str], list[str]]) -> str:
    package, module = apis[0].package, apis[0].module
    blocks = [
        GENERATED,
        f'# cplib.{package}.{Path(module).stem}',
        f'[日本語]({Path(module).stem}.ja.md)',
        f'[Package guide](../README.md) · [Source](../{module})',
        ' · '.join(f'[`{a.name}`](#{a.name.lower()})' for a in apis),
    ]
    names = {api.name for api in apis}
    for api in apis:
        node = api.node
        parts = sections(node)
        members = render_members(api, node, names) if isinstance(node, ast.ClassDef) else []
        links = [f'[Source](../{module}#L{api.lineno})']
        examples = list(solutions.get((f'cplib.{package}.{Path(module).stem}', api.name), []))
        if api.name in api.exports:
            examples += solutions.get((f'cplib.{package}', api.name), [])
        examples = sorted(set(examples))
        if len(examples) <= 4:
            links += examples
        if members:
            links.insert(0, f'[Methods](#{api.name.lower()}-methods)')
        blocks += [
            f'## `{api.name}`',
            ' · '.join(links),
            parts.pop(''),
            f'```python\n{api.signature}\n```',
        ]
        if len(examples) > 4:
            blocks.append(
                f'<details><summary>Judge solutions ({len(examples)})</summary>\n\n'
                + '\n'.join(f'- {link}' for link in examples)
                + '\n\n</details>'
            )
        if isinstance(node, ast.ClassDef):
            init = constructor(node)
            if init:
                ctor = sections(init)
                ctor.pop('Returns', None)
                if 'Args' in parts:
                    ctor.setdefault('Args', parts.pop('Args'))
                blocks += render_sections(ctor, api, init)
            blocks += render_sections(parts, api)
            blocks += members
        else:
            blocks += render_sections(parts, api, node)
    return '\n\n'.join(block for block in blocks if block) + '\n'


def render_package(package: str, modules: dict[str, list[Api]]) -> str:
    readme = (CPLIB / package / 'README.md').read_text(encoding='utf-8')
    return update_index(readme, modules)


def all_apis(packages: dict[str, dict[str, list[Api]]]) -> Iterable[Api]:
    for package in packages:
        for module_name in sorted(packages[package]):
            yield from packages[package][module_name]


def write_readmes(
    packages: dict[str, dict[str, list[Api]]], *, check: bool = False, include_root: bool = False
) -> bool:
    current = True
    links = solution_links()
    if include_root:
        packages = {**packages, 'root': {}}
    for package, modules in packages.items():
        if package == 'root':
            path = ROOT / 'README.md'
            files, complete = japanese_docs.localized_files(package, {path: path.read_text(encoding='utf-8')}, check=check)
        else:
            files = package_files(package, modules, links)
            japanese, complete = japanese_docs.localized_files(package, files, check=check)
            files.update(japanese)
            for old in sorted((CPLIB / package / 'docs').glob('*.md')):
                if old not in files and old.read_text(encoding='utf-8').startswith((GENERATED, japanese_docs.GENERATED)):
                    print(f'Obsolete generated page: {old}')
                    current = False
        current &= complete
        for path, content in files.items():
            if path.is_file() and path.read_text(encoding='utf-8') == content:
                continue
            if check:
                print(f'Out of date: {path.relative_to(ROOT) if path.is_relative_to(ROOT) else path}')
                current = False
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding='utf-8')
    return current


def package_files(
    package: str, modules: dict[str, list[Api]], links: dict[tuple[str, str], list[str]]
) -> dict[Path, str]:
    package_dir = CPLIB / package
    files = {package_dir / 'README.md': render_package(package, modules)}
    for filename, apis in modules.items():
        if apis:
            files[package_dir / 'docs' / Path(filename).with_suffix('.md')] = render_reference(apis, links)
    return files


def report_missing_complexity(packages: dict[str, dict[str, list[Api]]]) -> list[str]:
    return [api.key for api in all_apis(packages) if not api.complexity]


def main() -> int:
    parser = argparse.ArgumentParser(description='Generate package READMEs and API references from cplib source docstrings.')
    parser.add_argument('--package', choices=PACKAGES, help='Limit generation or checks to one package.')
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--check', action='store_true', help='Check English and Japanese pages and missing translations without writing.')
    modes.add_argument('--report-missing-complexity', action='store_true', help='List public APIs whose primary complexity section could not be parsed.')
    args = parser.parse_args()

    packages = collect([args.package] if args.package else PACKAGES)

    if args.report_missing_complexity:
        missing = report_missing_complexity(packages)
        for key in missing:
            print(key)
        print(f'missing primary complexities: {len(missing)}')
        return 1 if missing else 0

    try:
        return 0 if write_readmes(packages, check=args.check, include_root=not args.package) else 1
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    raise SystemExit(main())
