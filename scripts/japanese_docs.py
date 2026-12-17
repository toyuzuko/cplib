"""Render Japanese siblings from English Markdown and checked-in translation catalogs."""

from __future__ import annotations

import json
import re
from pathlib import Path

CATALOG = Path(__file__).with_name('ja')
GENERATED = '<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->'
LABELS = {
    'API': 'API', 'Kind': '種類', 'Purpose': '概要', 'Parameter': '引数', 'Type': '型',
    'Description': '説明', 'Exception': '例外', 'Attribute': '属性', 'Member': 'メンバー',
    'Examples': '使用例', 'Example': '使用例', 'Construction example': '初期化の例',
    'Construction time': '構築時間', 'Construction space': '構築時の空間計算量',
    'Time': '時間計算量', 'Space': '空間計算量', 'Notes': '注意点', 'Returns': '戻り値',
    'Yields': '生成する値', 'Requirements': '前提条件', 'Warning': '注意',
    'Methods': 'メソッド', 'References': '参考文献', 'Reference': '参考文献',
    'Callback Contract': 'コールバックの要件', 'Value Ownership': '値の所有権',
    'Version Contract': 'バージョンの規約', 'Complexity Notation': '計算量の記号',
    'Type Parameters': '型パラメータ', 'Mathematical Model': '数理モデル',
    'Potential Convention': 'ポテンシャルの規約', 'IMPORTANT CONDITIONS': '重要な条件',
    'Algorithm': 'アルゴリズム', 'Strategy': '方針', 'Implementation Details': '実装の詳細',
    'function': 'function', 'class': 'class', 'None.': 'なし。', 'None': 'なし',
}


def blocks(markdown: str) -> list[str]:
    """Separate paragraphs while keeping fenced code and HTML details intact."""
    result = []
    lines = []
    end = None
    for line in markdown.splitlines():
        if end:
            lines.append(line)
            if line.endswith(end):
                end = None
                result.append('\n'.join(lines))
                lines = []
        elif line.startswith('<!--'):
            if lines:
                result.append('\n'.join(lines))
                lines = []
            if line.endswith('-->'):
                result.append(line)
            else:
                lines.append(line)
                end = '-->'
        elif not line.strip():
            if lines:
                result.append('\n'.join(lines))
                lines = []
        else:
            lines.append(line)
            if line.startswith('```'):
                end = '```'
            elif line.startswith('<details>'):
                end = '</details>'
    if lines:
        result.append('\n'.join(lines))
    return result


def prose(text: str, translate) -> str:
    text = ' '.join(text.split())
    if text in LABELS:
        return LABELS[text]
    plain = re.sub(r'`+[^`]+`+|https?://\S+', '', text)
    # Leave standalone formulae and code spans in sync with the original.
    plain = re.sub(r'\b(?:log|ln|sqrt|max|min|ceil|floor|popcount|mod|inf)\b', '', plain)
    if not re.search(r'[A-Za-z]{3,}|\b(?:[Ii]f|or|is|at|on|by|of|in|as|to|no)\b', plain):
        return text
    return translate(text)


def reference_block(block: str, translate) -> str:
    if block.startswith(('```', '<!--', '# ', '## ')):
        return block
    if block.startswith('### '):
        return block.removesuffix(' methods') + (' メソッド' if block.endswith(' methods') else '')
    if block.startswith('<details>'):
        return block.replace('Judge solutions (', '問題の解答例 (')
    if block.startswith(('[Package guide]', '[Source]', '[Methods]', '[`')) or re.match(r'^\[\w+ methods\]', block):
        return (block.replace('[Package guide]', '[パッケージガイド]').replace('[Source]', '[ソース]')
                .replace('[Methods]', '[メソッド]').replace(' methods]', ' のメソッド]'))
    if block.startswith('Inherits methods from '):
        return block.removeprefix('Inherits methods from ').removesuffix('.') + ' のメソッドを継承します。'
    if block.startswith('| '):
        rows = []
        for i, row in enumerate(block.splitlines()):
            cells = re.split(r'(?<!\\)\|', row[1:-1])
            translated = []
            for j, cell in enumerate(cells):
                cell = cell.strip()
                if i == 0:
                    cell = LABELS[cell] if cell in LABELS else translate(cell)
                elif i > 1 and j:
                    cell = prose(cell.replace(r'\|', '|'), translate).replace('|', r'\|')
                translated.append(cell)
            rows.append('| ' + ' | '.join(translated) + ' |')
        return '\n'.join(rows)
    label = re.match(r'^\*\*([^*]+)\*\*(?: — |$)', block)
    if label:
        title = LABELS[label[1]] if label[1] in LABELS else translate(label[1])
        return block[:label.end()].replace(label[1], title) + prose(block[label.end():], translate)
    parts = []
    for part in re.split(r'\n(?=\s*(?:[-*]|\d+[.)]) )', block):
        bullet = re.match(r'^\s*(?:[-*]|\d+[.)]) ', part)
        prefix = bullet[0] if bullet else ''
        parts.append(prefix + prose(part[len(prefix):], translate))
    return '\n'.join(parts)


def guide_block(block: str, translate) -> str:
    """Translate a hand-written guide a paragraph, list item or table row at a time."""
    if block.startswith(('# ', '```', '<!--')):
        return block
    if block.startswith('| '):
        return '\n'.join(row if i == 1 else translate(row) for i, row in enumerate(block.splitlines()))
    if block.startswith('- '):
        return '\n'.join('- ' + translate(' '.join(part[2:].split())) for part in re.split(r'\n(?=- )', block))
    if block.startswith('##'):
        level, title = block.split(' ', 1)
        return level + ' ' + translate(title)
    return translate(' '.join(block.split()))


def japanese_path(path: Path) -> Path:
    return path.with_suffix('.ja.md')


def japanese_links(block: str) -> str:
    # Only the document targets change. Source, judge and external URLs stay intact.
    def convert(match: re.Match[str]) -> str:
        target = match[1]
        if '://' in target:
            return match[0]
        name, separator, anchor = target.partition('#')
        if name.endswith('.md') and not name.endswith('.ja.md'):
            name = name[:-3] + '.ja.md'
        if anchor == 'api-reference':
            anchor = 'api-リファレンス'
        if anchor.endswith('-methods'):
            anchor = anchor[:-8] + '-メソッド'
        return '](' + name + separator + anchor + ')'
    return re.sub(r'\]\(([^)]+)\)', convert, block)


def render_japanese(path: Path, english: str, translate) -> str:
    guide = path.name == 'README.md'
    result = [GENERATED]
    for block in blocks(english):
        if block.startswith('<!--'):
            if block == '<!-- BEGIN GENERATED API -->':
                guide = False
            elif block == '<!-- END GENERATED API -->':
                guide = True
            continue
        if block == f'[日本語]({japanese_path(path).name})':
            continue
        if block.startswith('```'):
            result.append(block)
            continue
        if block == '## API reference':
            translated = '## API リファレンス'
        elif guide:
            translated = guide_block(block, translate)
        else:
            translated = reference_block(block, translate)
        result.append(japanese_links(translated))
        if block.startswith('# '):
            result.append(f'[English]({path.name})')
    return '\n\n'.join(result) + '\n'


def localized_files(package: str, files: dict[Path, str], *, check: bool) -> tuple[dict[Path, str], bool]:
    """Exact English keys prevent either changed or new prose from reusing stale translations."""
    catalog = CATALOG / f'{package}.json'
    entries = json.loads(catalog.read_text(encoding='utf-8')) if catalog.exists() else {}
    missing = {}
    outputs = {}
    for path, english in files.items():
        def translate(source: str) -> str:
            if not entries.get(source, '').strip():
                missing.setdefault(source, path.name)
                return source
            return entries[source]

        outputs[japanese_path(path)] = render_japanese(path, english, translate)
    if missing:
        print(f'{catalog.name}: {len(missing)} missing Japanese translations')
        for source, name in list(missing.items())[:8]:
            print(f'  {name}: {source[:120]}')
        if not check:
            for key in missing:
                entries.setdefault(key, '')
            catalog.parent.mkdir(parents=True, exist_ok=True)
            catalog.write_text(json.dumps(entries, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    return outputs, not missing
