from __future__ import annotations

import json
import random
import sys
import tempfile
import unittest
from contextlib import chdir, redirect_stdout
from io import StringIO
from pathlib import Path

from test_tester_batch import cli, initialize

from cplib.tools.tester import Result, Tester, run_tester


class TesterExtensionsTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.enterContext(chdir(self.root))
        self.enterContext(redirect_stdout(StringIO()))
        initialize(self.root)

    def test_solution_and_log_preservation(self):
        Path("log").mkdir()
        Path("log/editor.log").write_text("keep")
        Path("main.py").rename("other solution.py")
        Path("my python").symlink_to(sys.executable)
        args = ("--solution", "other solution.py", "--python-executable", "./my python", "-n", "1")
        for options in [(), ("--naive-script",), ("--record", "--record-with", "main"), ("--mode", "cases")]:
            result = cli(self.root, *args, *options)
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertIn("other solution.py", Path("log/case_0.log").read_text())
        self.assertEqual(Path("log/editor.log").read_text(), "keep")
        self.assertFalse(run_tester(solution="missing.py", num_of_cases=1))
        self.assertIn("missing.py", Path("log/case_0.log").read_text())
        Path("judge.py").write_text(
            'class InteractiveJudge:\n    init_input="1\\n"\n    finished=accepted=True\n'
        )
        self.assertTrue(run_tester(interactive=True, solution="other solution.py", num_of_cases=1))

    def test_saved_input_and_helpers(self):
        from cplib.tools.tester import TesterError

        tester = Tester(judge="strict.py")
        Path("strict.py").write_text("")
        Path("judge.py").write_text("def is_accepted(i, o, e): return True")
        self.assertIsNone(tester.validate_input("2"))
        Path("generator.py").write_text("def is_valid_input(data): return data.isdigit()")
        self.assertTrue(tester.validate_input("2"))
        self.assertFalse(tester.validate_input("x"))
        self.assertEqual(tester.run_reference("2"), "4\n")
        self.assertTrue(tester.check_output("2", "4\n", "4\n"))
        self.assertFalse(tester.check_output("2", "4\n", ""))
        self.assertIsNone(tester.check_output("2", "4\n"))
        for inp in ("12", "2"):
            self.assertIs(tester.run_input(inp, expected_output="").verdict, Result.WA)
        Path("naive.py").write_text("def solve(data): raise ValueError('bad ref')")
        with self.assertRaisesRegex(TesterError, "bad ref"):
            tester.run_reference("2")
        self.assertFalse(Path("log").exists())

    def test_report_and_classification(self):
        events = []
        report = Tester(mode="stress", num_of_cases=2, stop_on_failure=True).run_report(
            retain="none", on_case=events.append
        )
        self.assertTrue(report.passed)
        self.assertEqual(report.executed, 2)
        self.assertEqual(report.counts[Result.UNCHECKED], 2)
        self.assertEqual(report.cases, [])
        self.assertEqual(len(events), 2)
        self.assertTrue(Tester(num_of_cases=0).run_report().passed)
        for filename, func, expected in [
            ("judge", "is_accepted", Result.JUDGE_ERROR),
            ("naive", "solve", Result.REFERENCE_ERROR),
            ("generator", "generate_testcase", Result.GENERATOR_ERROR),
        ]:
            initialize(self.root)
            Path(filename + ".py").write_text(f"def {func}(*args): raise ValueError('broken')")
            tester = Tester(num_of_cases=2, stop_on_failure=True)
            report = tester.run_report(retain="failures")
            self.assertFalse(report.passed)
            self.assertFalse(tester.run())
            self.assertEqual((report.executed, report.planned), (1, 2))
            (case,) = report.failures
            self.assertIs(case.verdict, expected)
            self.assertIn(func, case.stage)
            self.assertIn("broken", case.diagnostic)
            if filename == "naive":
                self.assertTrue(case.input_data)

    def test_callback_deadlines(self):
        for filename, func, flag, mode, expected in [
            ("generator", "generate_testcase", "--generator-timeout", "random", "GENERATOR_ERROR"),
            ("naive", "solve", "--reference-timeout", "random", "REFERENCE_ERROR"),
            ("judge", "is_accepted", "--judge-timeout", "random", "JUDGE_ERROR"),
            ("judge", "is_valid", "--judge-timeout", "stress", "JUDGE_ERROR"),
        ]:
            initialize(self.root)
            Path(filename + ".py").write_text(f"def {func}(*args):\n    while True: pass")
            result = cli(self.root, "-n", "1", flag, "0.4", "--mode", mode)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertIn(expected, result.stdout)
            self.assertIn("deadline exceeded", result.stdout)
        Path("main.py").write_text("print('?', flush=True)\ninput()")
        Path("judge.py").write_text(
            "class InteractiveJudge:\n    init_input=''\n    finished=False\n"
            "    def next_input(self, line):\n        while True: pass\n"
        )
        result = cli(self.root, "-n", "1", "-i", "--judge-timeout", "0.5", "--log-format", "json")
        self.assertEqual(result.returncode, 1, result.stderr)
        case = json.loads(next(Path("log").glob("run-*/case_0.json")).read_text())
        self.assertEqual(case["verdict"], "JUDGE_ERROR")
        self.assertTrue(case["timed_out"])
        self.assertEqual(case["dialogue"][-1], {"sender": "solution", "text": "?\n"})

    def test_json_scope_and_stderr(self):
        Path("main.py").write_text(
            "import sys\nprint('日本語\\n[output]')\nsys.stderr.write('bad')\nsys.exit(4)"
        )
        report = Tester(
            log_format="both", log_scope="failures", stop_on_failure=True, num_of_cases=2, log_dir="my logs"
        ).run_report()
        path = Path(report.json_dir)
        case = json.loads((path / "case_0.json").read_text())
        self.assertEqual(case["output"], "日本語\n[output]\n")
        self.assertTrue(case["stderr"].endswith("bad"))
        self.assertNotIn("exited with status", case["stderr"])
        self.assertIn("status 4", case["diagnostic"])
        self.assertIsNone(case["elapsed"])
        self.assertTrue(Path("my logs/case_0.log").exists())
        summary = json.loads((path / "summary.json").read_text())
        self.assertEqual((summary["executed"], summary["planned"], summary["stop_reason"]), (1, 2, "failure"))
        Tester(log_scope="none", num_of_cases=1).run_report()
        self.assertFalse(Path("log").exists())

    def test_independent_seeds_and_default_stream(self):
        rng = random.Random(12)
        actual = Tester(num_of_cases=3, random_seed=12).run_report()
        self.assertEqual(
            [c.input_data for c in actual.cases], [f"{rng.randrange(10000)}\n" for _ in range(3)]
        )
        tester = Tester(
            independent_case_seeds=True,
            num_of_cases=3,
            random_seed=12,
            judge_timeout=3,
            reference_timeout=3,
            generator_timeout=3,
        )
        report = tester.run_report()
        self.assertTrue(report.passed)
        for case in reversed(report.cases):
            self.assertEqual(case.input_data, tester.run_case(case.case_id).input_data)
            self.assertEqual(case.input_data, Tester().run_case(case_seed=case.case_seed).input_data)

    def test_comparisons(self):
        Path("judge.py").write_text("def is_accepted(*args): return False\ndef is_valid(*args): return True")
        self.assertFalse(Tester().check_output("", "", ""))
        for mode, out, exp, passed in [
            ("exact", "", "", True),
            ("exact", "a", "a\n", False),
            ("tokens", "a b", "a\nb", True),
            ("tokens", "a b", "a", False),
            ("unordered_tokens", "a a b", "a b b", False),
            ("unordered_tokens", "a b", "b a", True),
            ("unordered_lines", "a b\nc\n", "c\na b", True),
            ("unordered_lines", "a\na\nb", "b\nb\na", False),
            ("numeric", "1.125", "1", True),
            ("numeric", "1.126", "1", False),
            ("numeric", "110", "100", True),
            ("numeric", "nan", "nan", False),
            ("numeric", "inf", "1", False),
            ("numeric", "1 2", "1", False),
            ("numeric", "0.30000000000000004", "0.3", True),
        ]:
            tester = Tester(comparison=mode, abs_tol=0.125, rel_tol=0.1)
            self.assertIs(tester.check_output("", out, exp), passed)
            self.assertTrue(tester.check_output("", out))

    def test_query_counts_and_protocol(self):
        Path("judge.py").write_text('''import random
class InteractiveJudge:
    def __init__(self):
        self.init_input = str(random.randrange(100000)) + "\\n"
        self.finished = self.accepted = False
        self.query_count = 0
        self.query_limit = 1
    def next_input(self, line):
        if line.startswith("!"):
            self.final_answer = line.strip()
            self.finished = self.accepted = True
        elif line.startswith("?"):
            self.query_count += 1
        else:
            self.protocol_error = "unexpected command"
        return "ok\\n"
''')
        tester = Tester(interactive=True, num_of_cases=2, judge_timeout=2, independent_case_seeds=True)
        Path("main.py").write_text("input()\nprint('?')\nprint('! 42')\n")
        report = tester.run_report(retain="all")
        self.assertTrue(report.passed)
        self.assertEqual(
            (report.query_cases, report.query_min, report.query_max, report.query_mean), (2, 1, 1, 1)
        )
        self.assertEqual(report.cases[0].final_answer, "! 42")
        self.assertEqual(report.cases[1].dialogue, tester.run_case(1).dialogue)
        Path("main.py").write_text("print('?')\nprint('?')\nprint('! 42')")
        self.assertEqual(tester.run_report().counts[Result.QLE], 2)
        Path("main.py").write_text("print('bad')")
        case = tester.run_case(0)
        self.assertEqual((case.verdict, case.stage), (Result.WA, "protocol"))

    def test_saved_settings_reproduce_exact_failure(self):
        Path("judge.py").write_text("def is_accepted(i, o, e): return o.split() == e.split()")
        Path("strict.py").write_text("def is_accepted(i, o, e): return o == e")
        Path("generator.py").write_text(r'def generate_testcase(): return "0\n[output]\n1\n"')
        Path("naive.py").write_text(r'def solve(i): return "5\n"')
        Path("main.py").write_text("print('5 ')")
        report = Tester(judge="strict.py", num_of_cases=1, log_format="json").run_report()
        run = Path(report.json_dir)
        settings = json.loads((run / "summary.json").read_text())["settings"]
        saved = json.loads((run / "case_0.json").read_text())
        self.assertEqual(saved["input_data"], "0\n[output]\n1\n")
        self.assertEqual(saved["verdict"], "WA")
        replay = Tester(**settings).run_input(saved["input_data"], expected_output=saved["expected_output"])
        self.assertEqual(replay.verdict, Result.WA)

    def test_interrupted_summary(self):
        def stop(case):
            raise KeyboardInterrupt

        with self.assertRaises(KeyboardInterrupt):
            Tester(num_of_cases=3, log_format="json").run_report(on_case=stop)
        summary = json.loads(next(Path("log").glob("run-*/summary.json")).read_text())
        self.assertFalse(summary["passed"])
        self.assertEqual((summary["executed"], summary["stop_reason"]), (1, "interrupted"))

    def test_reference_script_and_invalid_input_hook(self):
        Path("naive.py").write_text("raise RuntimeError('broken script')")
        (case,) = Tester(naive_script=True, num_of_cases=1).run_report().cases
        self.assertEqual(case.verdict, Result.REFERENCE_ERROR)
        self.assertIn("broken script", case.diagnostic)
        Path("generator.py").write_text("def is_valid_input(data): raise ValueError('broken validator')")
        from cplib.tools.tester import TesterError

        with self.assertRaises(TesterError) as error:
            Tester().validate_input("1")
        self.assertEqual(error.exception.verdict, Result.GENERATOR_ERROR)
