import doctest
import importlib
import inspect
import unittest

from cplib import sequence


class SequenceExamplesTest(unittest.TestCase):
    def test_public_examples(self) -> None:
        modules: set[str] = set()
        for name in sequence.__all__:
            api = getattr(sequence, name)
            modules.add(api.__module__)
            with self.subTest(api=name):
                self.assertIn('>>>', inspect.getdoc(api) or '')
                if inspect.isclass(api):
                    for method, func in inspect.getmembers(api, inspect.isfunction):
                        if not method.startswith('_'):
                            self.assertIn('>>>', inspect.getdoc(func) or '', method)
        for module in sorted(modules):
            with self.subTest(module=module):
                failures, _ = doctest.testmod(importlib.import_module(module))
                self.assertEqual(failures, 0)
