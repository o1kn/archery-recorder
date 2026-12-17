"""Role and screen navigation for ARS: one portrait topology for draw.io and Word.

Arrows mark which screens a role's menu can open; they do not describe execution
order. LoginUI (IF-01) is shared by the three operators. A4 reads without sign-in.
"""
from html import escape
from pathlib import Path

from diagram_lib import ACCENT, FONT, INK, Page

OUT = Path(__file__).resolve().parents[1] / 'diagrams' / 'design'
PALE = '#f3f8f5'
GOLD = '#fff4d9'
A4_INK = '#7a5b16'
A4_STROKE = '#b08a3e'

# One source of truth for both renderers.
ROLES = (
    {
        'key': 'a1', 'actor': 'A1', 'role': 'Results Manager', 'client': 'ResultsManagerClient', 'login_if': 'IF-01',
        'menu': 'Event menu', 'menu_sub': '',
        'screens': (
            {'key': 'uc01', 'uc': 'UC-01', 'name': 'Event setup', 'if': 'IF-02', 'ui': 'EventConfigUI'},
            {'key': 'uc02', 'uc': 'UC-02', 'name': 'Entries', 'if': 'IF-03', 'ui': 'EntryListUI'},
            {'key': 'uc03', 'uc': 'UC-03', 'name': 'Scorecards', 'if': 'IF-04', 'ui': 'ScorecardSetupUI'},
            {'key': 'uc03r', 'uc': 'UC-03', 'name': 'Recovery check', 'if': 'IF-17', 'ui': 'RecoveryCheckUI',
             'note': 'After a database restore'},
            {'key': 'uc09', 'uc': 'UC-09', 'name': 'Publish', 'if': 'IF-10', 'ui': 'PublicationUI'},
            {'key': 'uc10', 'uc': 'UC-10', 'name': 'Export files', 'if': 'IF-11', 'ui': 'LookupUI',
             'note': 'PDF/CSV export — A1 only'},
        ),
    },
    {
        'key': 'a2', 'actor': 'A2', 'role': 'Scorer', 'client': 'ScorerClient', 'login_if': 'IF-01',
        'menu': 'My scorecards', 'menu_sub': 'assigned cards',
        'screens': (
            {'key': 'uc04', 'uc': 'UC-04', 'name': 'Score entry', 'if': 'IF-05', 'ui': 'ScoreEntryUI',
             'note': 'Assigned cards only'},
        ),
    },
    {
        'key': 'a3', 'actor': 'A3', 'role': 'Judge', 'client': 'JudgeClient', 'login_if': 'IF-01',
        'menu': 'Judge worklist', 'menu_sub': 'menu',
        'screens': (
            {'key': 'uc05', 'uc': 'UC-05', 'name': 'Verification', 'if': 'IF-06', 'ui': 'VerificationUI'},
            {'key': 'uc06', 'uc': 'UC-06', 'name': 'Qualification', 'if': 'IF-07', 'ui': 'RankingUI'},
            {'key': 'uc07', 'uc': 'UC-07', 'name': 'Matches', 'if': 'IF-08', 'ui': 'MatchResultUI'},
            {'key': 'uc08', 'uc': 'UC-08', 'name': 'Corrections', 'if': 'IF-09', 'ui': 'CorrectionUI'},
        ),
    },
    {
        'key': 'a4', 'actor': 'A4', 'role': 'Viewer', 'client': 'ViewerClient', 'login_if': None,
        'menu': 'Public menu', 'menu_sub': 'Read-only',
        'screens': (
            {'key': 'uc11', 'uc': 'UC-11', 'name': 'Live scores', 'if': 'IF-16', 'ui': 'ScoreboardUI',
             'note': 'Read-only — no sign-in'},
            {'key': 'uc10', 'uc': 'UC-10', 'name': 'Published results', 'if': 'IF-11', 'ui': 'LookupUI',
             'note': 'Shared with A1 — read-only'},
        ),
    },
)

NOTE = ('Arrows show screens reachable from each role menu, not execution order. '
        'IF-11 LookupUI is shared by A1 and A4; only A1 downloads PDF/CSV. A4 reads without sign-in.')

# Portrait draw.io geometry.
PAGE_W = 760
MARGIN = 20
TOP = 22
LANE_W = PAGE_W - 2 * MARGIN
ROLE_X, ROLE_W = 30, 112
MENU_X, MENU_W, MENU_H = 152, 154, 64
BUS_X = 330
CARD_X = 354
CARD_W = PAGE_W - MARGIN - 12 - CARD_X
CARD_H, CARD_GAP, LANE_PAD, LANE_GAP = 56, 5, 10, 10


def lane_height(role):
    n = len(role['screens'])
    content = n * CARD_H + (n - 1) * CARD_GAP
    return max(content, MENU_H) + 2 * LANE_PAD


def draw_style(fill, stroke, extra=''):
    return f'rounded=1;arcSize=10;fillColor={fill};strokeColor={stroke};strokeWidth=1.2;{extra}'


def screen_label(screen):
    note = f'<br><span style="font-size:10px;color:{INK}">{escape(screen["note"])}</span>' if screen.get('note') else ''
    return (f'<span style="font-size:13px"><b>{escape(screen["uc"])} · {escape(screen["name"])}</b></span><br>'
            f'<span style="font-size:11px;color:{ACCENT}">{escape(screen["if"])} · {escape(screen["ui"])}</span>{note}')


def role_label(role):
    a4 = role['login_if'] is None
    extra = '<br><span style="font-size:9.5px">read-only</span>' if a4 else ''
    return (f'<span style="font-size:11px"><b>{escape(role["actor"])}</b></span><br>'
            f'<span style="font-size:13px"><b>{escape(role["role"])}</b></span>{extra}'
            f'<br><span style="font-size:9.5px">«client» {escape(role["client"])}</span>')


def menu_label(role):
    if role['login_if']:
        lines = [f'<span style="font-size:9.5px;color:{ACCENT}"><b>Sign in · {escape(role["login_if"])} LoginUI</b></span>',
                 f'<span style="font-size:13px"><b>{escape(role["menu"])}</b></span>']
        if role['menu_sub']:
            lines.append(f'<span style="font-size:10px">{escape(role["menu_sub"])}</span>')
        fill, stroke, extra = '#ffffff', ACCENT, ''
    else:
        lines = [f'<span style="font-size:11px;color:{A4_INK}"><b>No sign-in</b></span>',
                 f'<span style="font-size:13px"><b>{escape(role["menu"])}</b></span>',
                 f'<span style="font-size:10px;color:{A4_INK}">{escape(role["menu_sub"])}</span>']
        fill, stroke, extra = GOLD, A4_INK, 'dashed=1;'
    return '<br>'.join(lines), fill, stroke, extra


def page():
    p = Page('Screen flow', PAGE_W, 894)
    y = TOP
    for role in ROLES:
        a4 = role['login_if'] is None
        lh = lane_height(role)
        lane_id = f'lane-{role["key"]}'
        p.vertex('', MARGIN, y, LANE_W, lh,
                 draw_style('#fffaf0' if a4 else PALE, A4_STROKE if a4 else '#c8dbd4',
                            'dashed=1;' if a4 else ''),
                 cid=lane_id, kind='action',
                 meta={'kind': 'lane', 'actor': role['actor'], 'role': role['role']})
        p.vertex(role_label(role), ROLE_X, y + 8, ROLE_W, lh - 16,
                 f'rounded=1;arcSize=8;html=1;whiteSpace=wrap;align=center;verticalAlign=middle;'
                 f'fontColor=#ffffff;fillColor={A4_INK if a4 else INK};strokeColor={A4_STROKE if a4 else INK};'
                 f'spacing=4;{FONT}',
                 cid=f'role-{role["key"]}', kind='action',
                 meta={'kind': 'role', 'actor': role['actor'], 'role': role['role']})
        menu_id = f'menu-{role["key"]}'
        menu_text, fill, stroke, extra = menu_label(role)
        menu_cy = y + lh / 2
        p.vertex(menu_text, MENU_X, menu_cy - MENU_H / 2, MENU_W, MENU_H,
                 draw_style(fill, stroke, extra) +
                 f'html=1;whiteSpace=wrap;align=center;verticalAlign=middle;spacing=4;{FONT}',
                 cid=menu_id, kind='action',
                 meta={'kind': 'menu', 'actor': role['actor'], 'menu': role['menu'],
                       'login_if': role['login_if'] or '', 'no_login': a4})

        n = len(role['screens'])
        content = n * CARD_H + (n - 1) * CARD_GAP
        card_y = y + (lh - content) / 2
        for i, screen in enumerate(role['screens']):
            sy = card_y + i * (CARD_H + CARD_GAP)
            card_id = f'screen-{screen["key"]}-{role["key"]}'
            card_cy = sy + CARD_H / 2
            p.vertex(screen_label(screen), CARD_X, sy, CARD_W, CARD_H,
                     draw_style('#fffdf6' if a4 else '#ffffff', A4_STROKE if a4 else '#7fa89d') +
                     f'html=1;whiteSpace=wrap;align=left;verticalAlign=middle;spacingLeft=10;spacingRight=8;{FONT}',
                     cid=card_id, kind='action',
                     meta={'kind': 'screen', 'actor': role['actor'], 'uc': screen['uc'],
                           'name': screen['name'], 'if': screen['if'], 'ui': screen['ui'],
                           'note': screen.get('note', '')})
            color = A4_INK if a4 else ACCENT
            p.edge('', f'endArrow=block;endFill=1;endSize=8;strokeWidth=1.5;strokeColor={color};'
                       f'edgeStyle=orthogonalEdgeStyle;rounded=0;jettySize=auto;html=1;'
                       f'exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;{FONT}',
                   source=menu_id, target=card_id, points=[(BUS_X, menu_cy), (BUS_X, card_cy)],
                   cid=f'nav-{role["key"]}-{screen["key"]}', kind='line',
                   meta={'kind': 'nav', 'actor': role['actor'], 'menu': menu_id, 'screen': card_id,
                         'uc': screen['uc'], 'if': screen['if']})
        y += lh + LANE_GAP
    p.height = y - LANE_GAP + 50
    p.vertex(escape(NOTE), 30, p.height - 42, PAGE_W - 60, 32,
             f'shape=text;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;'
             f'fontSize=10;fontColor={INK};spacing=0;{FONT}',
             cid='note', kind='text', meta={'text': NOTE})
    return p


def build():
    return [(OUT / 'screen-flow', [page()])]


# ---------- Word rendering: native table layout, shaded cells, border trunk + arrowheads ----------

def _el(tag, **attrs):
    # Generating the draw.io files alone does not require python-docx.
    from rds_word import xml
    return xml(tag, **attrs)


def _rgb(color):
    from docx.shared import RGBColor
    return RGBColor.from_string(color.lstrip('#'))


def _set_tbl_borders_none(table):
    from docx.oxml.ns import qn
    tblPr = table._tbl.tblPr
    borders = tblPr.find(qn('w:tblBorders'))
    if borders is None:
        borders = _el('tblBorders')
        tblPr.append(borders)
    for child in list(borders):
        borders.remove(child)
    for side in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        borders.append(_el(side, val='nil'))


def _tcPr(cell):
    return cell._tc.get_or_add_tcPr()


def _cell_borders(cell, **sides):
    from docx.oxml.ns import qn
    tcPr = _tcPr(cell)
    old = tcPr.find(qn('w:tcBorders'))
    if old is not None:
        tcPr.remove(old)
    borders = _el('tcBorders')
    for side in ('top', 'left', 'bottom', 'right'):
        spec = sides.get(side)
        if spec is None:
            borders.append(_el(side, val='nil'))
        else:
            borders.append(_el(side, val=spec.get('val', 'single'), sz=spec.get('sz', 8),
                                space=0, color=spec.get('color', INK).lstrip('#')))
    tcPr.insert_element_before(borders, 'w:shd', 'w:noWrap', 'w:tcMar', 'w:textDirection',
                               'w:tcFitText', 'w:vAlign', 'w:hideMark')


def _shade(cell, fill):
    from docx.oxml.ns import qn
    tcPr = _tcPr(cell)
    old = tcPr.find(qn('w:shd'))
    if old is not None:
        tcPr.remove(old)
    tcPr.insert_element_before(_el('shd', val='clear', color='auto', fill=fill.lstrip('#')),
                               'w:noWrap', 'w:tcMar', 'w:textDirection', 'w:tcFitText', 'w:vAlign', 'w:hideMark')


def _margins(cell, top=40, bottom=40, left=80, right=80):
    tcPr = _tcPr(cell)
    old = tcPr.find('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}tcMar')
    if old is not None:
        tcPr.remove(old)
    mar = _el('tcMar')
    for side, value in (('top', top), ('left', left), ('bottom', bottom), ('right', right)):
        mar.append(_el(side, w=value, type='dxa'))
    tcPr.insert_element_before(mar, 'w:textDirection', 'w:tcFitText', 'w:vAlign', 'w:hideMark')


def _clear(cell):
    cell.text = ''


def _write_lines(cell, lines, align=None, valign=None):
    from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Pt
    if valign is not None:
        cell.vertical_alignment = valign
    _clear(cell)
    p = cell.paragraphs[0]
    for i, (text, size, bold, color, italic) in enumerate(lines):
        if i:
            p = cell.add_paragraph()
        pf = p.paragraph_format
        pf.first_line_indent = pf.left_indent = Pt(0)
        pf.space_before = Pt(0)
        pf.space_after = Pt(1 if i < len(lines) - 1 else 0)
        pf.line_spacing = 1.0
        pf.alignment = align if align is not None else WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(text)
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = _rgb(color)


def _row_height(row, twips, rule='atLeast'):
    pr = row._tr.get_or_add_trPr()
    pr.append(_el('cantSplit'))
    pr.append(_el('trHeight', val=twips, hRule=rule))


def add_to_word(book):
    """Append the same role/screen topology to the current Word location as native cells.

    Headings and caption are owned by the caller; this adds only the diagram table.
    """
    from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Pt
    book.layout(False)
    table = book.new_table([19, 31, 7.5, 107.5], outside=4)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_tbl_borders_none(table)

    lanes = []
    for li, role in enumerate(ROLES):
        cards = []
        lanes.append((role, cards))
        n = len(role['screens'])
        for si in range(n):
            cards.append(len(table.rows))
            table.add_row()
            if si < n - 1:
                gap = table.add_row()
                _row_height(gap, 90, 'exact')
                for cell in gap.cells:
                    _cell_borders(cell)
                _cell_borders(gap.cells[2], left={'val': 'single', 'sz': 12,
                                                  'color': A4_INK if role['login_if'] is None else ACCENT})
        if li < len(ROLES) - 1:
            sep = table.add_row()
            _row_height(sep, 120, 'exact')
            for cell in sep.cells:
                _cell_borders(cell)
    footer = table.add_row()
    _row_height(footer, 240)
    for cell in footer.cells:
        _cell_borders(cell)

    # Card rows + arrowhead cells; the trunk is the left border of the arrow column.
    def add_card(role, screen, row_idx):
        row = table.rows[row_idx]
        a4 = role['login_if'] is None
        color = A4_INK if a4 else ACCENT
        _row_height(row, 620)
        cells = row.cells
        for cell in cells[:2]:
            _cell_borders(cell)
        arrow, card = cells[2], cells[3]
        _cell_borders(arrow, left={'val': 'single', 'sz': 12, 'color': color})
        _margins(arrow, 0, 0, 0, 0)
        arrow.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        _clear(arrow)
        ap = arrow.paragraphs[0]
        ap.alignment = WD_ALIGN_PARAGRAPH.LEFT
        ap.paragraph_format.space_before = ap.paragraph_format.space_after = Pt(0)
        ap.paragraph_format.first_line_indent = Pt(0)
        ap.paragraph_format.left_indent = Pt(0)
        run = ap.add_run('→')
        run.font.size = Pt(10)
        run.font.bold = True
        run.font.color.rgb = _rgb(color)

        border = {'color': A4_STROKE if a4 else '7fa89d'}
        _cell_borders(card, top=border, left=border, bottom=border, right=border)
        _shade(card, '#fffdf6' if a4 else '#ffffff')
        _margins(card, 50, 50, 110, 90)
        lines = [
            (f'{screen["uc"]} · {screen["name"]}', 9.5, True, INK, False),
            (f'{screen["if"]} · {screen["ui"]}', 8.5, False, A4_INK if a4 else ACCENT, False),
        ]
        if screen.get('note'):
            lines.append((screen['note'], 8, False, INK, True))
        _write_lines(card, lines, align=WD_ALIGN_PARAGRAPH.LEFT, valign=WD_CELL_VERTICAL_ALIGNMENT.CENTER)

    # Role strips and compact menu boxes; these are ordinary native cells.
    for role, cards in lanes:
        for screen, idx in zip(role['screens'], cards, strict=True):
            add_card(role, screen, idx)
        a4 = role['login_if'] is None
        role_cell = table.cell(cards[0], 0).merge(table.cell(cards[-1], 0))
        border = {'color': A4_INK if a4 else INK}
        _cell_borders(role_cell, top=border, left=border, bottom=border, right=border)
        _shade(role_cell, border['color'])
        _margins(role_cell, 80, 80, 40, 40)
        role_lines = [
            (role['actor'], 11, True, '#ffffff', False),
            (role['role'], 8.5, True, '#ffffff', False),
            (f'«client» {role["client"]}', 7.5, False, '#ffffff', False),
        ]
        if a4:
            role_lines.append(('read-only', 7.5, False, '#fff4d9', False))
        _write_lines(role_cell, role_lines, align=WD_ALIGN_PARAGRAPH.CENTER,
                     valign=WD_CELL_VERTICAL_ALIGNMENT.CENTER)

        # Menu box sits on the central card rows and touches the trunk at its right edge.
        mi, mj = (len(cards) - 1) // 2, len(cards) // 2
        menu_cell = table.cell(cards[mi], 1).merge(table.cell(cards[mj], 1))
        border_color = A4_INK if a4 else ACCENT
        _cell_borders(menu_cell,
                      top={'val': 'dashed' if a4 else 'single', 'sz': 12, 'color': border_color},
                      left={'val': 'dashed' if a4 else 'single', 'sz': 12, 'color': border_color},
                      bottom={'val': 'dashed' if a4 else 'single', 'sz': 12, 'color': border_color},
                      right={'val': 'single', 'sz': 12, 'color': border_color})
        _shade(menu_cell, GOLD if a4 else '#eef6f3')
        _margins(menu_cell, 70, 70, 70, 70)
        if a4:
            menu_lines = [
                ('No sign-in', 8.5, True, A4_INK, False),
                (role['menu'], 9, True, INK, False),
                (role['menu_sub'], 7.5, False, A4_INK, False),
            ]
        else:
            menu_lines = [
                (f'Sign in · {role["login_if"]} LoginUI', 7.5, True, ACCENT, False),
                (role['menu'], 9, True, INK, False),
            ]
            if role['menu_sub']:
                menu_lines.append((role['menu_sub'], 7.5, False, INK, False))
        _write_lines(menu_cell, menu_lines, align=WD_ALIGN_PARAGRAPH.CENTER,
                     valign=WD_CELL_VERTICAL_ALIGNMENT.CENTER)

    # Tiny explanatory note inside the diagram; the caller owns the figure caption.
    footer_cell = footer.cells[0].merge(footer.cells[3])
    _cell_borders(footer_cell)
    _margins(footer_cell, 30, 20, 40, 40)
    _clear(footer_cell)
    p = footer_cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(0)
    run = p.add_run(NOTE)
    run.font.size = Pt(7.5)
    run.font.italic = True
    run.font.color.rgb = _rgb(INK)

    # Keep the diagram with its headings/caption on one portrait page.
    for row in table.rows[:-1]:
        book.paginate_row(row, True)
    for paragraph in footer_cell.paragraphs:
        paragraph.paragraph_format.keep_together = True
    return table


if __name__ == '__main__':
    import sys
    import drawio_writer
    from build_all import validate
    out = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None
    for stem, pages in build():
        target = out / stem.name if out else stem
        src = drawio_writer.write_drawio(target.with_suffix('.drawio'), pages)
        validate(src, pages)
        drawio_writer.export_png(src, 0, target.with_suffix('.png'))
        print(src)
