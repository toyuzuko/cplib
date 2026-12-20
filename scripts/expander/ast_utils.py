#!/usr/bin/env python3
"""
Shared AST helpers for the expander pipeline.
"""

import ast
import io
import tokenize
from typing import Sequence, Set, cast

LIBRARY_END_MARKER = '__cplib_expander_library_end__'


def is_kept_comment(token: tokenize.TokenInfo) -> bool:
    return token.type == tokenize.COMMENT and token.string[1:].lstrip().startswith('keep:')


def kept_comments(source: str) -> list[str]:
    """Collect marked comments before rewriting imports or unparsing library code."""
    if 'keep:' not in source:
        return []
    return [t.string for t in tokenize.generate_tokens(io.StringIO(source).readline) if is_kept_comment(t)]


def type_checking_comments(source: str) -> dict[int, str]:
    """Collect inline type-checker directives, excluding text in strings."""
    return {token.start[0]: token.string for token in tokenize.generate_tokens(io.StringIO(source).readline) if token.type == tokenize.COMMENT and ('pyright: ignore' in token.string or 'type: ignore' in token.string)}


def unparse_with_comments(node: ast.AST, comments: dict[int, str]) -> str:
    """Unparse a rewritten node while retaining its statement directives."""
    code = ast.unparse(node)
    if not comments:
        return code
    original = [item for item in ast.walk(node) if isinstance(item, ast.stmt)]
    emitted = [item for item in ast.walk(ast.parse(code)) if isinstance(item, ast.stmt)]
    lines = code.splitlines()
    for before, after in zip(original, emitted):
        first = getattr(before, 'lineno', 0)
        last = getattr(before, 'end_lineno', first)
        # Compound-statement directives apply to the header, not the body.
        compound = isinstance(before, (ast.If, ast.For, ast.AsyncFor, ast.While, ast.With, ast.AsyncWith, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Try, ast.Match))
        source_line = first if compound else last
        comment = comments.get(source_line)
        if comment is not None:
            line = after.lineno if compound else (after.end_lineno or after.lineno)
            if comment not in lines[line - 1]:
                lines[line - 1] += '  ' + comment
    return '\n'.join(lines)


def extract_loaded_names(node: ast.AST) -> Set[str]:
    """Extract names referenced in load context from an AST node."""

    class NameExtractor(ast.NodeVisitor):
        def __init__(self) -> None:
            self.names: Set[str] = set()

        def _add_identifier_string(self, node: ast.AST) -> None:
            if (
                isinstance(node, ast.Constant)
                and isinstance(node.value, str)
                and node.value.isidentifier()
            ):
                self.names.add(node.value)

        def visit_Name(self, node: ast.Name) -> None:
            if isinstance(node.ctx, ast.Load):
                self.names.add(node.id)
            self.generic_visit(node)

        def visit_Attribute(self, node: ast.Attribute) -> None:
            if isinstance(node.value, ast.Name):
                self.names.add(node.value.id)
            self.generic_visit(node)

        def visit_Call(self, node: ast.Call) -> None:
            if isinstance(node.func, ast.Name):
                self.names.add(node.func.id)
            elif isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name):
                self.names.add(node.func.value.id)
            if isinstance(node.func, ast.Name) and node.func.id == 'TypeVar':
                for keyword in node.keywords:
                    if keyword.arg in {'bound', 'constraints'}:
                        self._add_identifier_string(keyword.value)
            self.generic_visit(node)

        def visit_Subscript(self, node: ast.Subscript) -> None:
            if isinstance(node.slice, ast.Name):
                self.names.add(node.slice.id)
            self.generic_visit(node)

    extractor = NameExtractor()
    extractor.visit(node)
    return extractor.names


def is_string_statement(node: ast.stmt) -> bool:
    """Return whether the statement is a string literal with no other use."""
    return (
        isinstance(node, ast.Expr)
        and isinstance(node.value, ast.Constant)
        and isinstance(node.value.value, str)
    )


def strip_code_comments(source: str) -> str:
    """Remove unmarked comments and standalone strings without reformatting executable code."""
    # AST columns count UTF-8 bytes, whereas tokenize columns count characters.
    # Keep line indices stable until all replacements have been made.
    lines = source.encode('utf-8').splitlines(keepends=True)
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        if token.type != tokenize.COMMENT or is_kept_comment(token):
            continue
        row, column = token.start
        prefix = token.line[:column].rstrip(' \t\f')
        # An explicit line continuation still needs a terminating newline.
        if prefix or (row > 1 and lines[row - 2].endswith(b'\\\n')):
            lines[row - 1] = (prefix + token.line[token.end[1]:]).encode('utf-8')
        else:
            lines[row - 1] = b''

    for parent in ast.walk(ast.parse(source)):
        for field, items in ast.iter_fields(parent):
            if field not in ('body', 'orelse', 'finalbody') or not isinstance(items, list):
                continue
            suite = cast(list[ast.stmt], items)
            strings = [stmt for stmt in suite if is_string_statement(stmt)]
            needs_pass = not isinstance(parent, ast.Module) and len(strings) == len(suite)
            for stmt in reversed(strings):
                assert stmt.end_lineno is not None and stmt.end_col_offset is not None
                start, end = stmt.lineno - 1, stmt.end_lineno - 1
                before = lines[start][:stmt.col_offset]
                after = lines[end][stmt.end_col_offset:]
                # Preserve one-line suites and semicolon-separated statements.
                continued = start > 0 and lines[start - 1].endswith(b'\\\n')
                if before.strip() or after.strip() or continued or (needs_pass and stmt is suite[0]):
                    lines[start] = before + b'pass' + after
                else:
                    lines[start] = b''
                for index in range(start + 1, end + 1):
                    lines[index] = b''

    return b''.join(lines).decode('utf-8').lstrip('\n')


def assignment_target_names(node: ast.AST) -> list[str]:
    """Return simple name targets from an assignment."""
    if isinstance(node, ast.Assign):
        return [target.id for target in node.targets if isinstance(target, ast.Name)]
    if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
        return [node.target.id]
    return []


def is_simple_name_assignment(node: ast.AST) -> bool:
    """Return whether the node assigns to one or more simple module-level names."""
    if isinstance(node, ast.Assign):
        return bool(node.targets) and all(isinstance(target, ast.Name) for target in node.targets)
    if isinstance(node, ast.AnnAssign):
        return isinstance(node.target, ast.Name) and node.value is not None
    return False


def split_initial_import_block(body: Sequence[ast.stmt]) -> tuple[list[ast.stmt], list[ast.stmt]]:
    """Split a module body into the leading docstring/import block and the remaining body."""
    index = 0
    if body and is_string_statement(body[0]):
        index = 1

    while index < len(body) and isinstance(body[index], (ast.Import, ast.ImportFrom)):
        index += 1

    return list(body[:index]), list(body[index:])


def find_initial_import_block_end_line(code: str) -> int:
    """Find the line number after the initial contiguous import block."""
    tree = ast.parse(code)
    import_block, _ = split_initial_import_block(tree.body)

    end_line = 0
    for node in import_block:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            end_line = max(end_line, node.end_lineno or 0)

    return end_line
