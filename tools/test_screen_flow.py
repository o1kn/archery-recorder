"""Consumer-visible checks for the role/screen navigation diagram and Word table."""
from collections import Counter
import unittest

from docx.oxml.ns import qn

import screen_flow
from rds_word import Book


EXPECTED = {
    'A1': {
        ('UC-01', 'IF-02', 'EventConfigUI'),
        ('UC-02', 'IF-03', 'EntryListUI'),
        ('UC-03', 'IF-04', 'ScorecardSetupUI'),
        ('UC-03', 'IF-17', 'RecoveryCheckUI'),
        ('UC-09', 'IF-10', 'PublicationUI'),
        ('UC-10', 'IF-11', 'LookupUI'),
    },
    'A2': {('UC-04', 'IF-05', 'ScoreEntryUI')},
    'A3': {
        ('UC-05', 'IF-06', 'VerificationUI'),
        ('UC-06', 'IF-07', 'RankingUI'),
        ('UC-07', 'IF-08', 'MatchResultUI'),
        ('UC-08', 'IF-09', 'CorrectionUI'),
    },
    'A4': {
        ('UC-11', 'IF-16', 'ScoreboardUI'),
        ('UC-10', 'IF-11', 'LookupUI'),
    },
}


def table_cells(table):
    """Unique tc elements in document order (merged grid cells repeat)."""
    seen, cells = set(), []
    for row in table.rows:
        for cell in row.cells:
            if cell._tc not in seen:
                seen.add(cell._tc)
                cells.append(cell)
    return cells


def cell_texts(table):
    return [cell.text for cell in table_cells(table)]


class ScreenFlowDrawioTests(unittest.TestCase):
    def setUp(self):
        stem, pages = screen_flow.build()[0]
        self.stem = stem
        self.assertEqual(len(pages), 1)
        self.page = pages[0]

    def test_portrait_single_page(self):
        self.assertEqual(self.stem.name, 'screen-flow')
        self.assertLess(self.page.width, self.page.height)

    def test_role_menus_login_and_no_login(self):
        menus = {it['meta']['actor']: it for it in self.page.items
                 if it['meta'].get('kind') == 'menu'}
        self.assertEqual(set(menus), {'A1', 'A2', 'A3', 'A4'})
        for actor in ('A1', 'A2', 'A3'):
            self.assertEqual(menus[actor]['meta']['login_if'], 'IF-01')
            self.assertIn('IF-01 LoginUI', menus[actor]['value'])
            self.assertIn('Sign in', menus[actor]['value'])
        self.assertEqual(menus['A4']['meta']['login_if'], '')
        self.assertTrue(menus['A4']['meta']['no_login'])
        self.assertIn('No sign-in', menus['A4']['value'])
        self.assertNotIn('IF-01', menus['A4']['value'])

    def test_each_lane_names_its_client_and_recovery_screen_is_explicit(self):
        lanes = {it['meta']['actor']: it for it in self.page.items
                 if it['meta'].get('kind') == 'lane'}
        for actor, client in {
            'A1': 'ResultsManagerClient', 'A2': 'ScorerClient',
            'A3': 'JudgeClient', 'A4': 'ViewerClient',
        }.items():
            role = next(it for it in self.page.items
                        if it['meta'].get('kind') == 'role' and it['meta']['actor'] == actor)
            self.assertIn(client, role['value'])
            self.assertEqual(lanes[actor]['meta']['role'], role['meta']['role'])
        recovery = next(it for it in self.page.items
                        if it['meta'].get('kind') == 'screen' and it['meta']['ui'] == 'RecoveryCheckUI')
        self.assertEqual((recovery['meta']['uc'], recovery['meta']['if']), ('UC-03', 'IF-17'))
        self.assertIn('restore', recovery['meta']['note'].lower())

    def test_every_uc_screen_and_interface_is_on_its_role(self):
        screens = [it for it in self.page.items if it['meta'].get('kind') == 'screen']
        actual = {actor: set() for actor in EXPECTED}
        for item in screens:
            meta = item['meta']
            actual[meta['actor']].add((meta['uc'], meta['if'], meta['ui']))
            self.assertIn(meta['uc'], item['value'])
            self.assertIn(meta['if'], item['value'])
            self.assertIn(meta['ui'], item['value'])
        self.assertEqual(actual, EXPECTED)

    def test_export_only_on_a1_and_lookup_shared(self):
        screens = {(it['meta']['actor'], it['meta']['uc']): it for it in self.page.items
                   if it['meta'].get('kind') == 'screen'}
        a1 = screens[('A1', 'UC-10')]
        a4 = screens[('A4', 'UC-10')]
        self.assertEqual(a1['meta']['if'], 'IF-11')
        self.assertEqual(a4['meta']['if'], 'IF-11')
        self.assertIn('PDF/CSV', a1['meta']['note'])
        self.assertIn('A1 only', a1['meta']['note'])
        self.assertNotIn('PDF', a4['meta']['note'])
        self.assertNotIn('CSV', a4['meta']['note'])
        self.assertIn('read-only', a4['meta']['note'].lower())
        self.assertIn('A2', {s['meta']['actor'] for s in screens.values()})
        self.assertIn('Assigned cards only', screens[('A2', 'UC-04')]['meta']['note'])
        self.assertIn('IF-16', screens[('A4', 'UC-11')]['value'])
        self.assertIn('ScoreboardUI', screens[('A4', 'UC-11')]['value'])

    def test_arrows_are_menu_branches_not_sequence(self):
        menus = {it['id']: it for it in self.page.items if it['meta'].get('kind') == 'menu'}
        screens = {it['id']: it for it in self.page.items if it['meta'].get('kind') == 'screen'}
        navs = [it for it in self.page.items if it['meta'].get('kind') == 'nav']
        self.assertEqual(len(navs), 13)
        for edge in navs:
            self.assertIn(edge['source'], menus)
            self.assertIn(edge['target'], screens)
            self.assertEqual(menus[edge['source']]['meta']['actor'], screens[edge['target']]['meta']['actor'])
            self.assertIn('endArrow=block', edge['style'])
            self.assertNotIn(edge['source'], screens)
        counts = Counter(screens[edge['target']]['meta']['actor'] for edge in navs)
        self.assertEqual(counts, {'A1': 6, 'A2': 1, 'A3': 4, 'A4': 2})
        used_ifs = {screens[e['target']]['meta']['if'] for e in navs}
        self.assertTrue({'IF-11', 'IF-16'} <= used_ifs)
        self.assertFalse(used_ifs & {'IF-12', 'IF-13', 'IF-14', 'IF-15'})


class ScreenFlowWordTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.book = Book()
        cls.body = cls.book.doc.element.body
        cls.before_drawings = len(cls.body.findall('.//' + qn('w:drawing')))
        cls.before_picts = len(cls.body.findall('.//' + qn('w:pict')))
        cls.before_tables = len(cls.book.doc.tables)
        screen_flow.add_to_word(cls.book)
        cls.table = cls.book.doc.tables[-1]

    def test_native_editable_table_no_raster(self):
        body = self.book.doc.element.body
        self.assertEqual(len(self.book.doc.tables), self.before_tables + 1)
        self.assertEqual(len(body.findall('.//' + qn('w:drawing'))), self.before_drawings)
        self.assertEqual(len(body.findall('.//' + qn('w:pict'))), self.before_picts)
        self.assertEqual(len(self.table.columns), 4)

    def test_same_topology_and_access_text(self):
        texts = cell_texts(self.table)
        joined = '\n'.join(texts)
        for actor_screens in EXPECTED.values():
            for uc, interface, ui in actor_screens:
                self.assertIn(f'{uc} ', joined)
                self.assertIn(f'{interface} · {ui}', joined)
        self.assertEqual(joined.count('Sign in · IF-01 LoginUI'), 3)
        for client in ('ResultsManagerClient', 'ScorerClient', 'JudgeClient', 'ViewerClient'):
            self.assertIn(client, joined)
        self.assertIn('No sign-in', joined)
        self.assertIn('IF-16 · ScoreboardUI', joined)
        self.assertEqual(joined.count('IF-11 · LookupUI'), 2)
        self.assertIn('PDF/CSV export — A1 only', joined)
        a4_block = joined.split('A4 \nViewer', 1)[1] if 'A4 \nViewer' in joined else joined[
            joined.index('No sign-in'):]
        self.assertNotIn('PDF/CSV export', a4_block)
        self.assertIn('Read-only', a4_block)
        self.assertIn('Assigned cards only', joined)
        self.assertIn('After a database restore', joined)

    def test_branch_arrowheads_and_trunk_borders(self):
        card_rows = []
        for ri, row in enumerate(self.table.rows):
            card = row.cells[3]
            if 'UC-' in card.text:
                card_rows.append(ri)
                self.assertEqual(row.cells[2].text.strip(), '→')
                tcPr = row.cells[2]._tc.tcPr
                borders = tcPr.find(qn('w:tcBorders'))
                left = borders.find(qn('w:left'))
                self.assertEqual(left.get(qn('w:val')), 'single')
                self.assertEqual(left.get(qn('w:sz')), '12')
                card_borders = card._tc.tcPr.find(qn('w:tcBorders'))
                self.assertEqual(card_borders.find(qn('w:top')).get(qn('w:val')), 'single')
                self.assertEqual(card_borders.find(qn('w:left')).get(qn('w:val')), 'single')
        self.assertEqual(len(card_rows), 13)
        # The trunk continues through the 9 card spacers inside lanes, and stops
        # at the 3 gaps between role lanes and the footer.
        trunk = []
        for ri, row in enumerate(self.table.rows[:-1]):
            left = row.cells[2]._tc.tcPr.find(qn('w:tcBorders')).find(qn('w:left'))
            if left is not None and left.get(qn('w:val')) == 'single':
                trunk.append(ri)
        self.assertEqual(len(trunk), 22)
        self.assertTrue(set(card_rows) <= set(trunk))
        self.assertEqual(len([ri for ri in range(len(self.table.rows) - 1) if ri not in trunk]), 3)

    def test_legible_and_fits_one_portrait_page(self):
        sec = self.book.sec
        self.assertLess(sec.page_width, sec.page_height)
        usable = sec.page_width - sec.left_margin - sec.right_margin
        table_width = sum(int(col.get(qn('w:w'))) for col in self.table._tbl.tblGrid.findall(qn('w:gridCol')))
        self.assertLessEqual(table_width, usable // 635 + 20)
        heights = 0
        for row in self.table.rows:
            height = row._tr.trPr.find(qn('w:trHeight'))
            self.assertIsNotNone(height)
            heights += int(height.get(qn('w:val')))
        usable_twips = (sec.page_height - sec.top_margin - sec.bottom_margin) // 635
        # Reserve at least 40 mm for the two headings and the caller's caption.
        self.assertLessEqual(heights, usable_twips - 40 * 1440 // 25.4)
        sizes = []
        for cell in table_cells(self.table):
            for p in cell.paragraphs:
                for run in p.runs:
                    if run.text.strip() and run.font.size is not None:
                        sizes.append(run.font.size.pt)
        self.assertGreaterEqual(min(sizes), 7.5)
        self.assertTrue(any(size >= 9.5 for size in sizes))


if __name__ == '__main__':
    unittest.main()
