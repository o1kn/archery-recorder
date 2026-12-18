"""Cross-checks of the Markdown documents: links, images, anchors and requirement identifiers."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
DOCS = sorted((ROOT / 'docs').rglob('*.md')) + [ROOT / 'README.md']
LINK = re.compile(r'!?\[[^\]]*\]\(([^)\s]+)\)')
FENCE = re.compile(r'^```.*?^```', re.M | re.S)
IDENT = re.compile(r'\b(UC|BR|NFR|DD|F|IF)-\d{2}\b')


def text(path):
    return FENCE.sub('', path.read_text(encoding='utf-8'))


def slug(heading):
    """GitHub's anchor for a heading."""
    heading = re.sub(r'[`*_]|\[([^\]]*)\]\([^)]*\)', r'\1', heading).strip().lower()
    return re.sub(r'[^\w\- ]', '', heading).replace(' ', '-')


def anchors(path):
    seen, result = {}, set()
    for heading in re.findall(r'^#{1,6} (.+)$', text(path), re.M):
        base = slug(heading)
        n = seen.get(base, 0)
        seen[base] = n + 1
        result.add(base if n == 0 else f'{base}-{n}')
    return result


class DocsConsistency(unittest.TestCase):
    def test_links_and_images_resolve(self):
        cache = {}
        for doc in DOCS:
            for target in LINK.findall(text(doc)):
                if re.match(r'[a-z]+:', target):
                    continue
                file, _, anchor = target.partition('#')
                dest = (doc.parent / file).resolve() if file else doc
                with self.subTest(doc=doc.name, target=target):
                    self.assertTrue(dest.exists(), f'missing {dest}')
                    if anchor and dest.suffix == '.md':
                        if dest not in cache:
                            cache[dest] = anchors(dest)
                        self.assertIn(anchor, cache[dest])

    def test_every_figure_has_a_numbered_caption(self):
        for doc in (ROOT / 'docs').glob('0*.md'):
            lines = [l for l in text(doc).splitlines() if l.strip()]
            for i, line in enumerate(lines):
                if line.startswith('!['):
                    with self.subTest(doc=doc.name, image=line):
                        self.assertRegex(lines[i + 1] if i + 1 < len(lines) else '', r'^Figure \w+\. ')

    def test_identifiers_are_defined(self):
        defined = set()
        for doc in DOCS:
            body = text(doc)
            defined |= set(m.group(0) for m in re.finditer(r'^\| \**((UC|BR|NFR|DD|F|IF)-\d{2})', body, re.M)
                           for m in [IDENT.search(m.group(0))])
            defined |= {m.group(0) for line in re.findall(r'^#{1,6} .*$', body, re.M) for m in [IDENT.search(line)] if m}
        for doc in DOCS:
            for ident in sorted({m.group(0) for m in IDENT.finditer(text(doc))}):
                with self.subTest(doc=doc.name, ident=ident):
                    self.assertIn(ident, defined)

    def test_interface_and_quality_ids_are_consecutive(self):
        srs = text(ROOT / 'docs' / '02-software-requirements.md')
        expected = {
            'IF': [f'{n:02}' for n in range(1, 18)],
            'NFR': [f'{n:02}' for n in range(1, 10)],
        }
        for prefix, wanted in expected.items():
            with self.subTest(prefix=prefix):
                ids = re.findall(rf'^\| {prefix}-(\d+) \|', srs, re.M)
                self.assertEqual(ids, wanted)

    def test_paris_replay_references_the_right_interactions(self):
        from build_sequences import SEQ

        analysis = text(ROOT / 'docs' / '03-analysis-model.md')
        replay = analysis.split('### Gold medal match 176:', 1)[1].split('\n### ', 1)[0]
        cells = re.findall(r'^\| \d+ \| ([^|]+) \|', replay, re.M)
        self.assertTrue(cells, 'Missing replay interactions for match 176')
        for cell in cells:
            uc = re.search(r'UC-\d+', cell)[0]
            calls = {}
            for kind, *args in SEQ[uc][2]:
                if kind in ('m', 'a', 'c'):
                    number, label = args[-1].split(': ', 1)
                    calls[number] = label
            for number, operation in re.findall(r'(?:(\d+) )?`([^`]+)`', cell):
                with self.subTest(uc=uc, operation=operation, message=number):
                    self.assertEqual(calls.get(number), operation)

    def test_design_mappings_match_the_receiver_and_its_declared_signature(self):
        from build_design import boundaries, controls, entities
        from build_sequences import SEQ
        from rds_markdown import Source, table_rows

        declared = {(item['meta']['name'], op)
                    for page in (entities(), controls(), boundaries()) for item in page.items
                    for op in item['meta'].get('ops', ())}
        lines = Source('04').get('2. Design decisions and transformations').lines
        mappings = table_rows([line for line in lines if line.startswith('| ') and '`' in line.split('|')[1]])
        for origin, signature, _ in mappings:
            name, = re.findall(r'`(\w+)`', origin)
            receiver, operation = signature.strip('`').split('.', 1)
            with self.subTest(origin=origin):
                self.assertIn((receiver, operation), declared)
                self.assertEqual(operation.partition('(')[0], name)
                for uc in re.findall(r'UC-\d+', origin):
                    _, parts, rows = SEQ[uc]
                    targets = {key: label for key, label, _ in parts}
                    calls = {(targets[args[1]], args[2].split(': ', 1)[1])
                             for kind, *args in rows if kind in ('m', 'a', 'c')}
                    self.assertIn((receiver, name), calls)

    def test_design_figures_are_numbered_in_order(self):
        body = text(ROOT / 'docs' / '04-architecture-design.md')
        numbers = [int(n) for n in re.findall(r'^Figure (\d+)[a-z]?\. ', body, re.M)]
        self.assertEqual(sorted(set(numbers)), list(range(1, max(numbers) + 1)))
        self.assertEqual(numbers, sorted(numbers))


if __name__ == '__main__':
    unittest.main()
