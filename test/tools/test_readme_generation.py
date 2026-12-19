import ast
import io
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from scripts import generate_readmes as generator, japanese_docs
from scripts.generate_readmes import extract_apis, extract_complexity, public_modules, render_package


ROOT = Path(__file__).resolve().parents[2]


class ReadmeGenerationTest(unittest.TestCase):
    def test_nested_private_helper(self) -> None:
        with TemporaryDirectory() as directory:
            package = Path(directory)
            (package / '_dp').mkdir()
            (package / '_dp/base.py').write_text('class Base: pass\n', encoding='utf-8')
            tree = ast.parse('from cplib.tools._dp.base import Base as Parent')
            classes = generator.base_classes('tools', package / 'model.py', tree)
            self.assertEqual(classes['Parent'][0], '_dp/base.py')

    def test_complexity_keeps_wrapped_conditions_and_stops_at_next_section(self) -> None:
        doc = '''Summary.

Time Complexity:
    O(n log n) for a fixed threshold. In general,
    O(n log n + n * threshold).

    Integer operations are counted as constant time.

Space Complexity:
    O(n).
'''
        self.assertEqual(extract_complexity(doc, 'Time'), 'O(n log n) for a fixed threshold. In general, O(n log n + n * threshold). Integer operations are counted as constant time.')
        self.assertEqual(extract_complexity(doc, 'Space'), 'O(n).')
        self.assertEqual(extract_complexity('Time Complexity:\n\nNotes:\n    Not a bound.', 'Time'), '')

    def test_inline_and_bulleted_bounds(self) -> None:
        self.assertEqual(extract_complexity('Time Complexity: O(n),\n    including the output.\nReturns:\n    Values.', 'Time'), 'O(n), including the output.')
        self.assertEqual(extract_complexity('Time Complexities:\n    - Build: O(n)\n    - Query: O(log n)\n      in the worst case.', 'Time'), 'Build: O(n); Query: O(log n) in the worst case.')

    def test_generated_rows_keep_real_docstring_qualifications(self) -> None:
        apis = extract_apis('algorithm', ROOT / 'cplib/algorithm/dp.py')
        fibonacci = next(api for api in apis if api.name == 'fibonacci_number')
        self.assertIn('Integer arithmetic is not', fibonacci.complexity)
        source = ast.parse((ROOT / 'cplib/algorithm/dp.py').read_text())
        node = next(node for node in source.body if isinstance(node, ast.FunctionDef) and node.name == 'fibonacci_number')
        doc = ast.get_docstring(node)
        assert doc is not None
        bound = doc.split('Time Complexity:', 1)[1].split('Space Complexity:', 1)[0]
        self.assertEqual(fibonacci.complexity, ' '.join(bound.split()))
        index = render_package('algorithm', {'dp.py': apis})
        self.assertIn('[`fibonacci_number`](docs/dp.md#fibonacci_number)', index)
        rendered = generator.render_reference(apis, {})
        self.assertIn(fibonacci.complexity, ' '.join(rendered.split()))

    def test_fastio_is_documented_without_importing_it(self) -> None:
        path = ROOT / 'cplib/tools/fastio.py'
        self.assertIn(path, public_modules(path.parent))
        apis = extract_apis('tools', path)
        self.assertIn('FastIO', [api.name for api in apis])
        page = generator.render_reference(apis, {})
        self.assertIn('from cplib.tools.fastio import FastIO', page)

    def test_same_named_geometry_symbols_use_their_own_module(self) -> None:
        apis = extract_apis('geometry', ROOT / 'cplib/geometry/floating.py')
        page = generator.render_reference(apis, {
            ('cplib.geometry.integer', 'Point'): ['integer_example'],
            ('cplib.geometry.floating', 'Point'): ['floating_example'],
        })
        self.assertIn('floating_example', page)
        self.assertNotIn('integer_example', page)
        self.assertIn('from cplib.geometry.floating import Point, abs', page)
        self.assertIn('### `AffineTransform.translation`', page)
        self.assertIn('AffineTransform.translation(dx: float | int, dy: float | int)', page)
        self.assertIn('[Source](../_planar.py#L', page)

    def test_record_signatures_and_prose_after_attributes(self) -> None:
        apis = extract_apis('graph', ROOT / 'cplib/graph/lowlink.py')
        page = generator.render_reference(apis, {})
        self.assertIn('order: list[int]', page)
        self.assertIn('| `low` | Lowest discovery order', page)
        self.assertIn('This is the public summary returned by `lowlink`.', page)
        self.assertIn('from cplib.graph import Graph, lowlink', page)
        apis = extract_apis('heuristic', ROOT / 'cplib/heuristic/simulated_annealing.py')
        page = generator.render_reference(apis, {})
        self.assertIn('AnnealingSchedule(start_temp: float, end_temp: float)', page)

    def test_every_package_has_an_editable_guide_and_generated_index(self) -> None:
        for package in generator.PACKAGES:
            with self.subTest(package=package):
                path = ROOT / 'cplib' / package / 'README.md'
                guide = path.read_text()
                self.assertEqual(guide.count(generator.INDEX_START), 1)
                self.assertEqual(guide.count(generator.INDEX_END), 1)
                self.assertIn('```python', guide.split(generator.INDEX_START)[0])

    def test_manual_guide_survives_regeneration_and_check_never_writes(self) -> None:
        with TemporaryDirectory() as tmp, patch.object(generator, 'CPLIB', Path(tmp)):
            package = Path(tmp) / 'datastructure'
            package.mkdir()
            readme = package / 'README.md'
            page = package / 'docs/sample.md'
            readme.write_text('Intro\n' + generator.INDEX_START + '\n' + generator.INDEX_END + '\nFooter\n')
            (package / 'sample.py').write_text(
                'raise RuntimeError("must not import")\n'
                'def combine(x: int | None = None) -> int:\n'
                '    """Combine values across\n    multiple lines.\n\n'
                '    Args:\n        x: Input value or None.\n    """\n'
            )
            packages = generator.collect(['datastructure'])
            self.assertEqual(list(packages), ['datastructure'])
            catalog = Path(tmp) / 'datastructure.json'
            catalog.write_text(json.dumps({
                'Intro': '導入',
                'Footer': '末尾',
                'Combine values across multiple lines.': '複数行の値を結合します。',
                'Input value or None.': '入力値または None。',
            }))
            with patch.object(generator, 'solution_links', return_value={}), patch.object(japanese_docs, 'CATALOG', Path(tmp)):
                self.assertTrue(generator.write_readmes(packages))
                japanese_index = (package / 'README.ja.md').read_text()
                self.assertIn('導入', japanese_index)
                self.assertIn('[`combine`](docs/sample.ja.md#combine)', japanese_index)
                self.assertIn('複数行の値を結合します。', japanese_index)
                self.assertIn('入力値または None。', (package / 'docs/sample.ja.md').read_text())
                result = readme.read_text()
                self.assertTrue(result.startswith('Intro\n'))
                self.assertTrue(result.endswith('\nFooter\n'))
                self.assertIn('[`combine`](docs/sample.md#combine)', result)
                self.assertIn('Combine values across multiple lines.', result)
                self.assertIn(r'`int \| None`', page.read_text())
                self.assertTrue(generator.write_readmes(packages, check=True))
                page.write_text('stale')
                with patch('sys.stdout', new_callable=io.StringIO) as output:
                    self.assertFalse(generator.write_readmes(packages, check=True))
                    self.assertIn('docs/sample.md', output.getvalue())
                self.assertEqual(page.read_text(), 'stale')
                self.assertTrue(generator.write_readmes(packages))
                self.assertEqual(result, readme.read_text())
                self.assertTrue(generator.write_readmes(packages, check=True))

    def test_changed_english_invalidates_only_the_changed_translation(self) -> None:
        with TemporaryDirectory() as tmp, patch.object(japanese_docs, 'CATALOG', Path(tmp)):
            catalog = Path(tmp) / 'sample.json'
            original = json.dumps({'Old text.': '古い訳。', 'Unchanged.': '変更なし。'})
            catalog.write_text(original)
            source = Path(tmp) / 'docs/sample.md'
            files = {source: '# sample\n\nNew text.\n\nUnchanged.\n\n```python\nprint("Old text.")\n```\n'}
            with patch('sys.stdout', new_callable=io.StringIO) as log:
                pages, complete = japanese_docs.localized_files('sample', files, check=True)
                self.assertFalse(complete)
                self.assertIn('New text.', log.getvalue())
                self.assertEqual(catalog.read_text(), original)
                page = pages[source.with_suffix('.ja.md')]
                self.assertIn('変更なし。', page)
                self.assertNotIn('古い訳。', page)
                self.assertIn('print("Old text.")', page)
                japanese_docs.localized_files('sample', files, check=False)
                self.assertEqual(json.loads(catalog.read_text())['New text.'], '')

    def test_removed_module_reports_both_obsolete_pages_without_deleting_them(self) -> None:
        with TemporaryDirectory() as tmp, patch.object(generator, 'CPLIB', Path(tmp)):
            docs = Path(tmp) / 'sample/docs'
            docs.mkdir(parents=True)
            (docs / 'old.md').write_text(generator.GENERATED)
            (docs / 'old.ja.md').write_text(japanese_docs.GENERATED)
            (docs / 'notes.md').write_text('Handwritten notes.')
            with patch.object(generator, 'package_files', return_value={}), patch.object(generator, 'solution_links', return_value={}):
                with patch('sys.stdout', new_callable=io.StringIO) as output:
                    self.assertFalse(generator.write_readmes({'sample': {}}, check=True))
                self.assertIn('old.md', output.getvalue())
                self.assertIn('old.ja.md', output.getvalue())
                self.assertNotIn('notes.md', output.getvalue())
                self.assertEqual(len(list(docs.iterdir())), 3)

    def test_japanese_navigation_and_source_links(self) -> None:
        md = '# sample\n\n[Package guide](../README.md) · [Source](../sample.py#L5)\n\n'
        md += '### `Tree` methods\n\n[Tree methods](#tree-methods) · [Source](../sample.py#L8)'
        ja = japanese_docs.render_japanese(Path('sample.md'), md, str)
        self.assertIn('[English](sample.md)', ja)
        self.assertIn('(../README.ja.md)', ja)
        self.assertIn('### `Tree` メソッド', ja)
        self.assertIn('(#tree-メソッド)', ja)
        self.assertIn('(../sample.py#L8)', ja)

    def test_japanese_pages_mirror_english_structure_and_examples(self) -> None:
        def structure(text: str) -> list[str]:
            return re.findall(r'^(?:#+ |\| |[-*] |\d+\. |<details>)', text, re.MULTILINE)

        def code(text: str) -> list[str]:
            return re.findall(r'^```.*?^```$', text, re.MULTILINE | re.DOTALL)

        def links(text: str) -> list[str]:
            return sorted(re.findall(r'\]\(([^)]+)\)', text))

        pages = [ROOT / 'README.md', *generator.CPLIB.glob('*/README.md')]
        pages.extend(p for p in generator.CPLIB.glob('*/docs/*.md') if not p.name.endswith('.ja.md'))
        for path in pages:
            with self.subTest(path=path):
                target = japanese_docs.japanese_path(path)
                english = path.read_text(encoding='utf-8')
                japanese = target.read_text(encoding='utf-8')
                self.assertEqual(structure(english), structure(japanese))
                self.assertEqual(code(english), code(japanese))
                kinds = r'\| (class|function) \|'
                self.assertEqual(re.findall(kinds, english), re.findall(kinds, japanese))
                switch = f'[日本語]({target.name})'
                back = f'[English]({path.name})'
                self.assertIn(switch, english)
                self.assertIn(back, japanese)
                expected = japanese_docs.japanese_links(english.replace(switch, ''))
                self.assertEqual(links(expected), links(japanese.replace(back, '')))

    def test_index_requires_unambiguous_markers(self) -> None:
        start, end = generator.INDEX_START, generator.INDEX_END
        for guide in ['Intro', end + start, start + start + end, start + end + end]:
            with self.assertRaises(ValueError):
                generator.update_index(guide, {})

    def test_class_signatures_contracts_examples_and_member_links(self) -> None:
        apis = extract_apis('datastructure', ROOT / 'cplib/datastructure/segtree.py')
        page = generator.render_reference(apis, {})
        self.assertNotIn('…', page)
        self.assertIn('composition: Callable[[ActionT, ActionT], ActionT]', page)
        self.assertIn('**Construction time**', page)
        self.assertIn('**Space** — O(n + 1).', page)
        self.assertIn('Inherits methods from [`SegmentTree`](#segmenttree)', page)
        self.assertIn('[`prod`](#segmenttreeprod)', page)
        self.assertIn('### `SegmentTree.prod`', page)
        self.assertNotIn('SegmentTree._update', page)
        self.assertIn('from cplib.datastructure import LazySegmentTree', page)
        self.assertIn('tree.prod(0, 3)  # => (18, 3)', page)
        self.assertNotIn('>>>', page)

    def test_overloads_and_transcripts(self) -> None:
        apis = extract_apis('datastructure', ROOT / 'cplib/datastructure/hash.py')
        page = generator.render_reference(apis, {})
        self.assertEqual(page.count('### `SafeIntegerDict.get`'), 1)
        self.assertIn('SafeIntegerDict.fromkeys(', page)
        example = 'Before.\n\n>>> print("a\\nb")\na\nb\n\nAfter.'
        rendered = generator.render_examples(example, apis[0])
        self.assertIn('```pycon\n>>> from cplib.datastructure import SafeIntegerDict', rendered)
        self.assertTrue(rendered.startswith('Before.'))
        self.assertTrue(rendered.endswith('After.'))


if __name__ == '__main__':
    unittest.main()
