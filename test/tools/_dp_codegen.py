"""Test generated solvers before the external formatter runs."""

from pathlib import Path
from subprocess import CompletedProcess
from unittest import TestCase
from unittest.mock import patch


def solver_body(case: TestCase, result, *, minimal: bool) -> str:
    """Capture the input to expander.sh so unit tests can run with local cplib."""
    def capture(command: list[str], **kwargs) -> CompletedProcess[str]:
        case.assertEqual(Path(command[0]).name, 'expander.sh')
        return CompletedProcess(command, 0, stdout=Path(command[1]).read_text(encoding='utf-8'))

    with patch('cplib.tools._dp.codegen.subprocess.run', side_effect=capture) as expand:
        source = result.generate_code(minimal=minimal)
    case.assertNotIn('cplib.tools.auto_dp', source)
    case.assertNotIn('int.from_bytes', source)
    if minimal:
        if 'from cplib.mathematics import' in source:
            expand.assert_called_once()
            case.assertEqual(source, result.generate_code())
        else:
            expand.assert_not_called()
            case.assertNotIn('cplib', source)
        case.assertLess(len(source.encode()), 10_000)
    else:
        expand.assert_not_called()
    return source
