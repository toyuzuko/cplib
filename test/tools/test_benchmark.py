import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from cplib.tools.benchmark import BenchmarkTarget, Measurement, benchmark
from cplib.tools.tester import Result


class BenchmarkTest(unittest.TestCase):
    def test_aggregation_and_identical_inputs(self):
        inputs = [Path(__file__), Path(__file__).with_name("test_tester.py")]
        targets = [BenchmarkTarget(), BenchmarkTarget("other.py", "pypy3")]
        calls = []

        def measure(target, path, *, repeat_id, timeout):
            calls.append((target, path, repeat_id))
            if target == targets[1] or repeat_id == 2:
                return Measurement(path, repeat_id, Result.TLE if path == inputs[0] else Result.RE)
            value = (1, 2, 3, 6)[inputs.index(path) * 2 + repeat_id]
            return Measurement(path, repeat_id, Result.UNCHECKED, value, 100 * value)

        with patch.object(BenchmarkTarget, "measure", measure):
            report, failed = benchmark(targets, iter(inputs), repeat=3, percentiles=(0, 50, 75, 100))
        self.assertEqual(calls, [(t, p, i) for t in targets for p in inputs for i in range(3)])
        self.assertEqual(report.successes, 4)
        self.assertEqual((report.minimum, report.maximum, report.mean, report.median), (1, 6, 3, 2.5))
        self.assertEqual(report.percentiles, {0: 1, 50: 2.5, 75: 3.75, 100: 6})
        self.assertEqual(report.peak_rss_bytes, 600)
        self.assertIsNone(failed.peak_rss_bytes)
        self.assertIsNone(failed.median)
        self.assertIsNone(failed.percentiles[75])

    def trial(self, source, timeout):
        with tempfile.TemporaryDirectory() as tmp:
            script = Path(tmp) / "other solution.py"
            script.write_text(source)
            data = Path(tmp) / "case.in"
            data.write_text("ok\n")
            (report,) = benchmark([BenchmarkTarget(str(script), sys.executable)], [data], timeout=timeout)
            return report.trials[0]

    def test_measure_rejects_invalid_timeout(self):
        for timeout in (0, -1, float("inf"), float("nan")):
            with self.assertRaises(ValueError):
                BenchmarkTarget().measure(__file__, timeout=timeout)

    def test_success(self):
        trial = self.trial("assert input() == 'ok'", 3)
        self.assertIs(trial.verdict, Result.UNCHECKED)
        self.assertGreater(trial.elapsed, 0)

    def test_timeout(self):
        self.assertIs(self.trial("import time\ntime.sleep(5)", 0.2).verdict, Result.TLE)

    def test_failure(self):
        self.assertIs(self.trial("raise SystemExit(2)", 3).verdict, Result.RE)
