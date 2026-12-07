"""Build the Group 4 RDS from the English source documents and their model data.

Requires python-docx, Pillow, and Microsoft Word (pywin32 or Windows PowerShell).
Use --render-dir DIR to render the exported PDF with PyMuPDF for inspection.
"""
import argparse
from collections import Counter
from copy import deepcopy
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
import re
import subprocess

from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT, WD_ROW_HEIGHT_RULE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor
from docx.text.paragraph import Paragraph
from PIL import Image

from build_design import SCHEMA_TABLES
from domain_model import ENTITIES
from rds_data import TITLE, SYSTEM, TOPIC, MEMBERS, DATE, CHANGE, DESCRIPTIONS, ENTITY_NOTES

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'
OUTPUT = ROOT / 'rds' / ('private' if __import__('os').environ.get('ARS_PRIVATE') else '') / 'G4-Archery-Recorder-RDS.docx'
TEMPLATE = ROOT / 'rds' / 'template-from-sample.docx'
HEADING = re.compile(r'^(#{1,6}) (.+)$')
IMAGE = re.compile(r'^!\[([^]]*)\]\(([^)]+)\)$')
LINK = re.compile(r'\[([^\]]+)\]\([^)]+\)')
FIG = re.compile(r'^Figure\s+([\d]+[a-zA-Z]?(?:[.\-][\da-zA-Z]+)*)\.\s+(.*)')
ORG = ('Results Manager', 'Scorer', 'Judge')
UC_FIELDS = ('Owner', 'Primary actor', 'Secondary actors', 'Description', 'Trigger', 'Preconditions',
             'Postconditions', 'Normal flow', 'Alternative flows', 'Exceptions', 'Priority', 'Business rules')


@dataclass
class Section:
    title: str
    level: int
    lines: list


@dataclass
class Figure:
    alt: str
    path: Path
    source_number: str
    caption: str
    label: str = ''


class Source:
    def __init__(self, prefix):
        self.path, = DOCS.glob(prefix + '-*.md')
        self.sections = []
        self.figures = {}
        lines = self.path.read_text(encoding='utf-8-sig').splitlines()
        for i, raw in enumerate(lines):
            line = raw.strip()
            if m := HEADING.fullmatch(line):
                self.sections.append(Section(m[2], len(m[1]), []))
            elif not line.startswith('Use case traceability across documents:'):  # Markdown navigation only
                self.sections[-1].lines.append(line)
            if m := IMAGE.fullmatch(line):
                following = next((s.strip() for s in lines[i+1:] if s.strip()), '')
                caption = FIG.fullmatch(following)
                if not caption:
                    raise ValueError(f'{self.path.name}: missing caption for {m[2]}')
                body = LINK.sub(r'\1', re.sub(r'\s*\[Open image\]\([^)]*\)\.?$', '', caption[2])).rstrip('. ·')
                self.figures[line] = Figure(m[1], (self.path.parent / m[2]).resolve(), caption[1], body)

    def get(self, title):
        hits = [s for s in self.sections if s.title.casefold() == title.casefold()]
        if len(hits) != 1:
            raise ValueError(f'{self.path.name}: expected one {title!r}, found {len(hits)}')
        return hits[0]

    def children(self, title):
        parent = self.get(title)
        result = []
        for section in self.sections[self.sections.index(parent)+1:]:
            if section.level <= parent.level:
                break
            result.append(section)
        return result

    def refs(self, text):
        mapping = {f.source_number: f.label for f in self.figures.values() if f.label}
        return re.sub(r'\bFigure (\d+[a-z]?)(?!\w)', lambda m: f'Figure {mapping[m[1]]}' if m[1] in mapping else m[0], text)


def table_rows(lines):
    rows = []
    for line in lines:
        if not line.startswith('|'):
            continue
        fields = [c.strip().replace('\\|', '|') for c in re.split(r'(?<!\\)\|', line.strip('|'))]
        if not all(re.fullmatch(r':?-{3,}:?', c) for c in fields):
            rows.append(fields)
    if not rows or any(len(r) != len(rows[0]) for r in rows):
        raise ValueError(f'Malformed or missing table: {rows[:1]}')
    return rows


def use_case(section):
    fields = {}
    for key, value in table_rows(section.lines)[1:]:
        key = key.strip('*')
        if key in UC_FIELDS:
            fields[key] = [v.strip() for v in value.split('<br>') if v.strip()]
    if set(fields) != set(UC_FIELDS):
        raise ValueError(f'{section.title}: missing or unknown fields {set(UC_FIELDS) ^ set(fields)}')
    return fields


def xml(tag, **attrs):
    el = OxmlElement('w:' + tag)
    for key, value in attrs.items():
        el.set(qn('w:' + key), str(value))
    return el


def inline(p, text, bold=False):
    text = LINK.sub(r'\1', text)
    for token in re.split(r'(`[^`]+`|\*\*.+?\*\*|(?<!\w)\*(?!\s|\])[^*]+?\*(?!\w)|<br\s*/?>)', text):
        if not token:
            continue
        if token.startswith('<br'):
            p.add_run().add_break()
            continue
        emph = token.startswith('**') and token.endswith('**')
        ital = not emph and len(token) > 1 and token[0] == token[-1] == '*'
        code = token[0] == token[-1] == '`'
        run = p.add_run(token[2:-2] if emph else token[1:-1] if ital or code else token)
        if bold or emph:
            run.bold = True
        if ital or code:
            run.italic = True
    return p


class Book:
    def __init__(self):
        self.doc = Document(TEMPLATE)
        self.retain_sample()
        self.part = 'I'
        self.count = Counter()
        self.emitted = set()
        self.next_break = False
        self.wide = False
        self.sec = self.doc.sections[0]
        self.paper_size()
        from docx.enum.style import WD_STYLE_TYPE
        from docx.enum.text import WD_TAB_ALIGNMENT, WD_TAB_LEADER
        styles = self.doc.styles
        for name in ('Caption','Footer'):
            if name not in styles:
                styles.add_style(name,WD_STYLE_TYPE.PARAGRAPH).base_style = styles['Normal']
        for name, size in [('Normal',12), ('Caption',12), ('Footer',12),
                           ('toc 1',12), ('toc 2',12), ('toc 3',12)]:
            st = styles[name]
            st.font.name, st.font.size, st.font.color.rgb = 'Times New Roman', Pt(size), RGBColor(0,0,0)
            st.font.bold, st.font.italic = False, name == 'Caption'
            fonts = st.element.get_or_add_rPr().find(qn('w:rFonts'))
            for key in ('asciiTheme', 'hAnsiTheme', 'eastAsiaTheme', 'cstheme'):
                fonts.attrib.pop(qn('w:'+key), None)
            pf = st.paragraph_format
            pf.left_indent = pf.right_indent = Pt(0)
            pf.line_spacing = 1.15
            pf.space_before, pf.space_after = Pt(0), Pt(6)
            pf.first_line_indent = Pt(36 if name == 'Normal' else 0)
            pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY if name == 'Normal' else WD_ALIGN_PARAGRAPH.LEFT
            if name.startswith('toc'):
                level = int(name[-1])-1
                pf.keep_with_next = False
                pf.left_indent = Pt((36,47,58)[level])
                pf.space_after = Pt(5.7)
                pf.tab_stops.add_tab_stop(Pt((60,84,96)[level]))
                pf.tab_stops.add_tab_stop(Pt(468),WD_TAB_ALIGNMENT.RIGHT,WD_TAB_LEADER.DOTS)
        styles['Caption'].paragraph_format.keep_with_next = False
        self.doc.settings.element.append(xml('doNotAutoCompressPictures'))
        self.doc.settings.odd_and_even_pages_header_footer = False
        self.set_footer()
        props = self.doc.core_properties
        props.title, props.subject, props.author = TITLE + ' — ' + SYSTEM, 'SWD392', 'Group 4'

    @staticmethod
    def replace_text(paragraph,text):
        runs = paragraph.runs
        if not runs:
            paragraph.add_run(text)
            return
        runs[0].text = text
        for run in runs[1:]:
            run._r.getparent().remove(run._r)

    def retain_sample(self):
        body = self.doc.element.body
        paragraphs = self.doc.paragraphs
        toc = next(Paragraph(p,self.doc) for p in body.iter(qn('w:p'))
                   if ''.join(t.text or '' for t in p.iter(qn('w:t'))).strip()=='Contents')
        # The converted Contents title lives inside the native Word TOC control.
        control = next(element for element in body if element.tag==qn('w:sdt') and toc._p in element.iter())
        control.addprevious(toc._p)
        self.footer_prototype = deepcopy(self.doc.sections[0].footer.paragraphs[0]._p)
        def named(text):
            return next(p for p in paragraphs if p.text.strip() == text)
        self.front = {
            'logo': next(p for p in paragraphs if p._p.xpath('.//w:drawing')),
            'title': named(TITLE), 'system': named('FreshFood Online System (FOS)'),
            'subject': named('Subject: SWD392'), 'version': named('Version: 1.0'),
            'place': named('– Hanoi, August 2024 –'), 'changes': named('Record of Changes'),
            'legend': named('*A - Added M - Modified D - Deleted'), 'toc': toc,
        }
        tables = self.doc.tables
        self.change_table = next(t for t in tables if t.cell(0,0).text.strip()=='Version')
        uc = next(t for t in tables if t.cell(0,0).text.strip()=='ID and Name:')
        dictionary = next(t for t in tables if t.cell(0,0).text.strip()=='Name')
        widths = [col.width for col in dictionary.columns]
        # Word split "Name" into one text cell and an empty sliver on the first
        # dictionary page. Rejoin them, as the converted continuation pages do.
        if len(widths)==5 and not dictionary.cell(0,1).text.strip():
            widths[:2] = [sum(widths[:2])]
        self.prototypes = {'uc': ([col.width for col in uc.columns],deepcopy(uc._tbl.tblPr)),
                           'dictionary': (widths,deepcopy(dictionary._tbl.tblPr))}
        keep = {p._p for p in self.front.values()} | {self.change_table._tbl, body.sectPr}
        keep.update(list(body)[:body.index(self.front['title']._p)])
        for element in list(body):
            if element not in keep:
                body.remove(element)
        for ref in list(body.sectPr.findall(qn('w:footerReference'))):
            if ref.get(qn('w:type'))!='default':
                body.sectPr.remove(ref)
        # Original case-study drawings are not part of the filled document.
        in_use = {value for element in body.iter() for key,value in element.attrib.items()
                  if key.startswith('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}')}
        for rid,rel in list(self.doc.part.rels.items()):
            if rel.reltype.endswith(('/image','/hyperlink','/footer')) and rid not in in_use:
                self.doc.part.drop_rel(rid)

    def set_footer(self):
        foot = self.sec.footer
        foot.is_linked_to_previous = False
        existing = foot.paragraphs[0]._p
        p = deepcopy(self.footer_prototype)
        existing.getparent().replace(existing,p)
        for t in p.iter(qn('w:t')):
            if t.text: t.text=t.text.replace('FOS','ARS')
        # Preserve the converted document's rule, typography and live PAGE field.
        # Its rule was imported at absolute page coordinates: reposition/extend
        # that same drawing on the wider (and shorter) landscape sheets.
        if self.wide:
            for anchor in p.iter(qn('wp:anchor')):
                offset = anchor.find('./'+qn('wp:positionV')+'/'+qn('wp:posOffset'))
                offset.text = str(int(offset.text)-int(Pt(180)))
                for extent in anchor.iter(qn('wp:extent'),qn('a:ext'),qn('a:chExt')):
                    if 'cx' in extent.attrib:
                        extent.set('cx',str(int(extent.get('cx'))+int(Pt(180))))
        # Replace the conversion's spacer tabs with a margin-relative right tab.
        tabs = list(p.iter(qn('w:tab')))
        for tab in tabs:
            if tab.getparent().tag==qn('w:r'):
                tab.getparent().remove(tab)
        page = next(t for t in p.iter(qn('w:t')) if t.text.startswith('Page '))
        page.addprevious(xml('ptab',alignment='right',relativeTo='margin',leader='none'))
        Paragraph(p,foot).paragraph_format.first_line_indent = Pt(36)

    def paper_size(self):
        s = self.sec
        s.orientation = WD_ORIENT.LANDSCAPE if self.wide else WD_ORIENT.PORTRAIT
        s.page_width, s.page_height = (Pt(792), Pt(612)) if self.wide else (Pt(612), Pt(792))
        s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = Pt(72)
        s.footer_distance = Pt(43.9)

    def layout(self, wide=False, fresh=False):
        if wide == self.wide:
            self.next_break |= fresh
            return
        self.sec = self.doc.add_section(WD_SECTION.NEW_PAGE)
        # A section break should not consume a whole spare line below a full-page figure/table.
        boundary = self.doc.paragraphs[-1].paragraph_format
        boundary.space_before = boundary.space_after = Pt(0)
        boundary.line_spacing = Pt(1)
        self.wide, self.next_break = wide, False
        self.paper_size()
        self.set_footer()

    def para(self, text='', style=None):
        p = self.doc.add_paragraph(style=style)
        if self.next_break:
            p.paragraph_format.page_break_before = True
            self.next_break = False
        return inline(p, text)

    def heading(self, text, level):
        if level > 3:
            p = self.para('**'+text.rstrip(':')+':**')
            p.paragraph_format.keep_with_next = True
            return p
        number, title = text.split(' ',1)
        p = self.para(style='Heading ' + str(level))
        p.paragraph_format.tab_stops.add_tab_stop(Pt((21.6,28.8,43.2)[level-1]))
        if level < 3:
            p.paragraph_format.space_after = Pt(8.4 if level==1 else 7.6)
        run = p.add_run(number)
        if level == 1:
            run.font.color.rgb = RGBColor.from_string('2F5496')
        elif level == 3:
            run.italic, run.bold = True, False
        title_run = p.add_run('\t'+title)
        if level==3:
            title_run.bold,title_run.italic=True,False
        return p

    def caption(self, label, text, above):
        p = self.para(style='Caption')
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Pt(36)
        p.add_run(label + ' ' + LINK.sub(r'\1',text))
        p.paragraph_format.keep_with_next = above
        p.paragraph_format.space_before, p.paragraph_format.space_after = Pt(5), Pt(5)

    def new_table(self, widths, outside=4, prototype=None):
        if prototype:
            widths, template_properties = self.prototypes[prototype]
        usable = self.sec.page_width - self.sec.left_margin - self.sec.right_margin
        sizes = [int(usable*w/sum(widths)) for w in widths]
        t = self.doc.add_table(rows=0,cols=len(sizes))
        if prototype:
            t._tbl.replace(t._tbl.tblPr,deepcopy(template_properties))
        t.alignment, t.autofit, t.style = WD_TABLE_ALIGNMENT.CENTER, False, 'TableGrid'
        width = t._tbl.tblPr.find(qn('w:tblW'))
        width.set(qn('w:type'),'dxa'); width.set(qn('w:w'),str(round(usable/635)))
        margins = t._tbl.tblPr.find(qn('w:tblCellMar'))
        if margins is None:
            margins=xml('tblCellMar');t._tbl.tblPr.append(margins)
        for side in ('left','right'):
            inset=margins.find(qn('w:'+side))
            if inset is None:
                inset=xml(side,type='dxa');margins.append(inset)
            inset.set(qn('w:w'),str(max(80,int(inset.get(qn('w:w'),'0')))))
        for col, size in zip(t.columns,sizes):
            col.width = size
        borders = xml('tblBorders')
        for side in ('top','bottom','left','right','insideH','insideV'):
            borders.append(xml(side,val='single',sz=4 if side.startswith('inside') else outside,color='000000'))
        t._tbl.tblPr.append(borders)
        return t

    @staticmethod
    def cell_text(p, text, *, size=12, bold=False, alignment=WD_ALIGN_PARAGRAPH.LEFT, after=3):
        pf = p.paragraph_format
        pf.first_line_indent = pf.left_indent = Pt(0)
        pf.alignment = alignment
        pf.space_before, pf.space_after, pf.line_spacing = Pt(0), Pt(after), 1.0
        inline(p,text,bold)
        for run in p.runs:
            run.font.size = Pt(size)

    def table_caption(self, caption):
        self.count[self.part] += 1
        self.caption(f'Table {self.part}-{self.count[self.part]}',caption,True)

    @staticmethod
    def paginate_row(row, keep_next):
        pr = row._tr.get_or_add_trPr()
        if pr.find(qn('w:cantSplit')) is None:
            pr.insert_element_before(xml('cantSplit'), 'w:trHeight', 'w:tblHeader')
        for cell in row._tr.tc_lst:
            for p in cell.iter(qn('w:p')):
                Paragraph(p, row).paragraph_format.keep_with_next = keep_next

    def grid(self, rows, caption=None, widths=None, bands=(), size=11, after=3, prototype=None):
        if caption:
            self.table_caption(caption)
        widths = widths or COL_WIDTHS.get(tuple(rows[0])) or [1] * len(rows[0])
        if len(widths) != len(rows[0]):
            raise ValueError(f'Unbalanced widths for {rows[0]}')
        t = self.new_table(widths,prototype=prototype)
        for i, row in enumerate(rows):
            r = t.add_row()
            rp = r._tr.get_or_add_trPr()
            # Repeat the header on continuation pages.
            if i == 0:
                rp.append(xml('tblHeader', val='true'))
            cells = r.cells
            for cell, col in zip(cells,t.columns):
                cell.width = col.width
            if i in bands:
                cells = (cells[0].merge(cells[2]), cells[3])
            for j, (c, content) in enumerate(zip(cells, row, strict=True)):
                c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
                p = c.paragraphs[0]
                self.cell_text(p,content,size=size,bold=i==0 or (i in bands and j==0),after=after,
                               alignment=WD_ALIGN_PARAGRAPH.CENTER if i == 0 or i in bands and j==0 else WD_ALIGN_PARAGRAPH.LEFT)
            # Keep small grids whole. Larger grids may break after the header
            # and three records, but never immediately after a group heading.
            self.paginate_row(r, i+1 < len(rows) and (len(rows) <= 8 or i < 3 or i in bands))
        return t

    def numbering(self, start=1, bullets=False):
        root = self.doc.part.numbering_part.element
        num = root.add_num(0 if bullets else 1)
        num.add_lvlOverride(0).add_startOverride(start)
        return num.numId

    def num_list(self, items, start=1, bullets=False):
        num_id = self.numbering(start,bullets)
        for text in items:
            p = self.para(text)
            n = p._p.get_or_add_pPr().get_or_add_numPr()
            n.get_or_add_ilvl().val = 0
            n.get_or_add_numId().val = num_id
            p.paragraph_format.left_indent, p.paragraph_format.first_line_indent = Pt(36), Pt(-18)
            p.paragraph_format.tab_stops.add_tab_stop(Pt(36))

    def use_case_table(self, name, fields):
        self.table_caption('Use case description for '+name[6:])
        table = self.new_table(None,outside=12,prototype='uc')
        rows = [
            [('ID and Name', [name])],
            [('Created By',fields['Owner']), ('Date Created',[DATE])],
            [('Primary Actor',fields['Primary actor']), ('Secondary Actors',fields['Secondary actors'])],
            *[[(k.title(), fields[k])] for k in UC_FIELDS[3:]],
        ]
        for i, pairs in enumerate(rows):
            row = table.add_row()
            cells = row.cells
            for c, col in zip(cells,table.columns):
                c.width = col.width
            if len(pairs) == 1:
                cells = (cells[0], cells[1].merge(cells[3]))
            for j,(label,values) in enumerate(pairs):
                key, val = cells[2*j:2*j+2]
                self.cell_text(key.paragraphs[0],label+':',alignment=WD_ALIGN_PARAGRAPH.RIGHT,after=5)
                num_id = None
                for k,line in enumerate(values):
                    p = val.paragraphs[0] if not k else val.add_paragraph()
                    line = line.removeprefix('- ')
                    step = re.match(r'^(\d+)\.\s+(.*)',line)
                    self.cell_text(p, step[2] if step else line, bold=i==0,after=3)
                    if step:
                        if step[1]=='1' or num_id is None: num_id=self.numbering(int(step[1]))
                        n=p._p.get_or_add_pPr().get_or_add_numPr()
                        n.get_or_add_ilvl().val=0
                        n.get_or_add_numId().val=num_id
                        p.paragraph_format.left_indent, p.paragraph_format.first_line_indent = Pt(24),Pt(-16)
                        p.paragraph_format.tab_stops.add_tab_stop(Pt(24))
                    else:
                        num_id=None
            # Hold the identifying fields and preconditions with the caption.
            self.paginate_row(row, i < 6)

    def image(self, fig, height_limit=None):
        self.emitted.add(fig.path)
        with Image.open(fig.path) as im:
            w, h = im.size
            # Tall multi-stage interactions need overlapping panels rather than thumbnail text.
            panels = (int(h / w / 1.35) + 1) if h/w > 1.72 else 1
            for part in range(panels):
                if part:
                    self.next_break = True
                top, bottom = max(0, part*h//panels-50), min(h, (part+1)*h//panels+50)
                if panels > 1:
                    data = BytesIO()
                    im.crop((0, top, w, bottom)).save(data, format='PNG')
                    data.seek(0)
                else:
                    data = str(fig.path)
                maxw, maxh = (228.6, 139) if self.wide else (165.1, 196)
                width = min(maxw, min(maxh, height_limit or maxh)*w/(bottom-top))
                p = self.para()
                p.paragraph_format.first_line_indent = Pt(0)
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.keep_with_next = True
                p.paragraph_format.space_after = Pt(0)
                p.add_run().add_picture(data, width=Mm(width))._inline.docPr.set('descr', fig.alt)
                suffix = f' (panel {part+1} of {panels})' if panels > 1 else ''
                self.caption(f'Figure {fig.label}', fig.caption + suffix, False)

    def markdown(self, source, lines, table_title='', *, figures=True, tables=True, height_limit=None):
        i = 0
        while i < len(lines):
            line, i = lines[i], i+1
            if not line or FIG.fullmatch(line):
                continue
            if line in source.figures:
                if figures:
                    self.image(source.figures[line], height_limit)
            elif line.startswith('|'):
                end = i
                while end < len(lines) and lines[end].startswith('|'):
                    end += 1
                if tables:
                    rows = table_rows(lines[i-1:end])
                    self.grid(rows, table_title or ' / '.join(rows[0][:2]))
                i = end
            elif m := re.match(r'^(\d+\.|-)\s+(.*)', line):
                bullets = m[1] == '-'
                pattern = r'^-\s+(.*)' if bullets else r'^\d+\.\s+(.*)'
                items = [source.refs(m[2])]
                while i < len(lines) and (other := re.match(pattern, lines[i])):
                    items.append(source.refs(other[1]))
                    i += 1
                self.num_list(items, 1 if bullets else int(m[1][:-1]), bullets)
            elif m := HEADING.fullmatch(line):
                self.heading(m[2], min(5,len(m[1])))
            else:
                self.para(source.refs(line))

    def cover(self):
        f = self.front
        self.replace_text(f['system'],SYSTEM)
        self.replace_text(f['place'],'– Hanoi, December 2026 –')
        # Word's conversion retained the actual cover paragraphs and blank
        # spacers above the title. Centre them on the original visual axis.
        for name in ('logo','title','system','subject','version','place'):
            pf = f[name].paragraph_format
            pf.left_indent = pf.right_indent = Pt(0)
            pf.first_line_indent = Pt(36)
            pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
        # Correct the PDF reflow's compressed vertical gaps using the original
        # cover paragraphs; the imported title and logo are not reconstructed.
        spacer = Paragraph(f['title']._p.getprevious(),self.doc).paragraph_format
        spacer.space_after = Pt(spacer.space_after.pt+36)
        f['title'].paragraph_format.space_after = Pt(18.4)
        f['system'].paragraph_format.space_after = Pt(15)
        place = f['place']
        for text in ('Group 4',TOPIC):
            p = self.para(text)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pf = p.paragraph_format
            pf.first_line_indent = Pt(0)
            pf.line_spacing, pf.space_after = 1, Pt(3)
            if text == 'Group 4':
                pf.space_before = Pt(5)
            place._p.addprevious(p._p)
        members = self.grid([['No','Roll number','Full name'], *[[str(i),*m] for i,m in enumerate(MEMBERS,1)]],
                            widths=(1,3,5),size=12,after=0)
        place._p.addprevious(members._tbl)
        place.paragraph_format.space_before,place.paragraph_format.space_after = Pt(82),Pt(0)
        # Word suppresses Space Before on the first paragraph of a new page.
        # A short spacer retains the sample's page-2 title baseline.
        padding = self.para()
        f['changes']._p.addprevious(padding._p)
        pf = padding.paragraph_format
        pf.page_break_before, pf.line_spacing, pf.space_after = True,Pt(30.4),Pt(0)
        changes = f['changes'].paragraph_format
        changes.space_before,changes.space_after,changes.left_indent = Pt(0),Pt(8.6),Pt(0)
        table = self.change_table
        widths = [c.width for c in table.rows[0].cells]
        for col,width in zip(table.columns,widths):
            col.width = width
        for i,row in enumerate(table.rows):
            row.height_rule=WD_ROW_HEIGHT_RULE.EXACTLY
            for c in row.cells:
                c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
                if i:
                    pr=c._tc.get_or_add_tcPr()
                    mar=pr.find(qn('w:tcMar'))
                    if mar is None: mar=xml('tcMar');pr.append(mar)
                    top=mar.find(qn('w:top'))
                    if top is None: top=xml('top',type='dxa');mar.append(top)
                    top.set(qn('w:w'),'64')
        for c,text in zip(table.rows[1].cells,CHANGE,strict=True):
            p = c.paragraphs[0]
            self.replace_text(p,text)
            p.runs[0].font.name, p.runs[0].font.size = 'Tahoma',Pt(9)
        for i, row in enumerate(table.rows):
            self.paginate_row(row, i+1 < len(table.rows))
        f['legend'].paragraph_format.left_indent = Pt(36)
        f['legend'].alignment = WD_ALIGN_PARAGRAPH.LEFT
        f['legend'].paragraph_format.space_after = Pt(0)
        toc = f['toc'].paragraph_format
        toc.page_break_before = True
        toc.left_indent, toc.space_before, toc.space_after = Pt(21.6),Pt(1),Pt(30.5)
        p = self.para(); p._p.append(xml('fldSimple', instr='TOC \\o "1-3" \\h \\z \\u \\w'))
        self.next_break = True


COL_WIDTHS = {
    ('ID','Use case','Actor','Owner'): (1.4,5,1,1),
    ('ID','Interface','Input, action and response'): (1,2.8,5.4),
    ('ID','Acceptance criterion','How to measure'): (1.05,3.5,4.4),
    ('Class group','What to look up'): (2.6,5.6),
    ('ID','Decision','Alternative considered','Rationale'): (1,3.5,2.4,3.8),
    ('Diagram file','Model','Classification basis'): (4.4,.8,3.1),
    ('Screen','Required interface','Signature','Permission and effect'): (1.65,1.6,3.2,3.7),
    ('Class','State or associations','Operation signatures','Condition and invariant'): (1.8,3,2.7,3.8),
    ('Class','Operation signatures','Guard and effect'): (2,3.3,4.4),
    ('Class','Signature','Input condition and decision'): (2,3.1,4.2),
    ('Class','Signature','Guard and effect'): (2,3.2,4.4),
    ('From','Trigger and guard','Destination and effect','Message'): (1.8,3.2,3.8,1.3),
    ('View','Stakeholders','Questions answered','Model kind','Decisions'): (1.5,1.9,3.5,2.0,1.4),
    ('Tables','Keys and integrity boundary'): (2.2,6.4),
    ('Group','Contents'): (1.4,7.2),
}


def figures_in(source, section):
    return [source.figures[l] for l in section.lines if l in source.figures]


def wide_image(fig):
    with Image.open(fig.path) as im:
        return im.width/im.height >= 1.30 or 'entity-classes' in fig.path.name


def assign_labels(sources, part):
    for i, fig in enumerate(sources, 1):
        if fig.label:
            raise ValueError(f'Duplicate RDS figure: {fig.path}')
        fig.label = f'{part}-{i}'


def dictionary(book, analysis, design):
    groups = table_rows(analysis.get('Entity classes').lines)[1:]
    supported = ENTITY_NOTES
    domains = {row[0]:row[-1] for row in table_rows(design.get('Domain classes').lines)[1:]}
    entities = {e.name:e for e in ENTITIES.values()}
    seen = set()
    rows, bands = [['Attribute','Type','Size','Description']], []
    book.para('Size denotes a suggested character allowance for identifiers and free text, not a database constraint.')
    for names, _, _ in groups:
        for name in names.split(', '):
            ent = entities[name]
            seen.add(name)
            bands.append(len(rows))
            rows.append([name, supported.get(name) or domains[name]])
            for declaration in ent.attributes:
                attr, typ = declaration.split(': ',1)
                desc = DESCRIPTIONS.get(name + '.' + attr) or DESCRIPTIONS[attr]
                base = typ.split()[0]
                size = ('255' if base=='Text' else
                        '20' if base=='String' and attr in ('code','matchNo') else
                        '100' if base=='String' else '')
                display_type = typ
                if '|' in typ:
                    display_type = 'Enum'
                    desc += ' Values: ' + typ + '.'
                rows.append([attr, display_type, size, desc])
    book.grid(rows,'Data Description (Data dictionary)',bands=bands,size=12,after=5,prototype='dictionary')
    if seen != set(entities):
        raise ValueError(f'Unmapped dictionary entities: {set(entities)-seen}')


def relational_schema(book):
    book.heading('Relational schema', 4)
    book.para('Selected physical tables and columns are shown below. A question mark marks a nullable column; all other listed columns are required.')
    for _, _, name, lines, _ in SCHEMA_TABLES:
        cols = []
        for line in lines:
            for col in line.split(' · '):
                attr, typ, *_ = col.split()
                cols.append(attr + ': ' + typ)
        book.para(f'**{name}**(' + ', '.join(cols) + ')')


def build():
    business, srs, analysis, design = (Source(prefix) for prefix in ('01','02','03','04'))
    b = Book()
    h = b.heading
    def sec(source, name, caption='', **kwargs):
        b.markdown(source, source.get(name).lines, caption or name, **kwargs)
    def layout_section(title, level, wide=False):
        b.layout(wide); h(title, level)
    uc_title = '3.2 Use case specifications'
    uc_sections = srs.children(uc_title)
    specs = [(s.title, use_case(s)) for s in uc_sections]
    dynamic = analysis.children('3. Dynamic model')
    states = analysis.children('4. State-dependent control')
    context, entity, control = (analysis.get(k) for k in ('Context and external boundaries','Entity classes','Control hierarchy'))
    logical = design.get('Logical and structural view')
    logical_f = figures_in(design, logical)
    package, = (f for f in logical_f if f.path.stem == 'packages')
    component, = (f for f in logical_f if f.path.stem == 'components')
    class_f = [f for f in logical_f if f not in (package, component)]
    ordered = lambda src, sections: [f for s in sections for f in figures_in(src,s)]
    assign_labels(figures_in(analysis,context)+figures_in(srs,srs.get('3.1 Use case diagram and owners'))+
                  figures_in(business,business.get('Business process'))+figures_in(analysis,entity), 'I')
    assign_labels(ordered(analysis, [control]+dynamic+states), 'II')
    design_first = ['1. From communication diagrams to architecture','2. Design decisions and transformations',
                    '3. Design evaluation and improved architecture','Dynamic view','Deployment view']
    assign_labels(ordered(design,[design.get(n) for n in design_first])+[package,component]+class_f+
                  figures_in(design,design.get('6. Database design')), 'III')
    b.cover()
    brief_sections = {'1.':'I.1 Problem description', '2.':'I.5.3 Activity diagrams', '3.':'I.5.1 Use case diagrams',
                      '4.':'I.5.2 Use case descriptions', '5.':'I.4 Nonfunction Requirements (External interfaces)',
                      '6.':'I.4 Nonfunction Requirements', '7.a.1':'I.3 System context', '7.a.2':'I.6 Data Requirements',
                      '7.a.3':'II.1 Interaction diagrams (Control class hierarchy)', '7.b.1':'II.1 Interaction diagrams',
                      '7.b.2':'II.2 State diagram', '8.':'III.1 Integrated Communication Diagrams',
                      '9.':'III.2 System High-Level Design (Design decisions and transformations)',
                      '10.':'III.2 System High-Level Design (Design evaluation and improved architecture)',
                      '11.':'III.2 System High-Level Design (Architecture views); III.3 Component and Package Diagram',
                      '12.':'III.4 Detail Design; III.5 Database Design', '13.':'III.2 System High-Level Design (PIM and PSM grouping)'}
    items = [row[0] for row in table_rows(Source('00').get('Item map').lines)[1:]]
    if {i.split()[0] for i in items} != set(brief_sections):
        raise ValueError('Brief item index is out of step with docs/00 Item map')
    b.next_break = True; h('Brief item index',4)
    b.grid([['Brief item','RDS section']]+[[i, brief_sections[i.split()[0]]] for i in items],'Brief item index',widths=(4,4.6))
    b.next_break = True
    h('I. Requirement Specification', 1); h('I.1 Problem description', 2)
    purpose = ' '.join(filter(None,business.get('Purpose and background').lines))
    b.para('**Purpose:** '+purpose+' The business requirements are as follows:')
    b.num_list([f'**{i}.** {outcome} ({uc})' for i,outcome,uc in table_rows(business.get('Business requirements').lines)[1:]])
    sec(business,'Scope')
    h('Business objectives',4); sec(business,'Business objectives')
    h('Terms and abbreviations',4); sec(srs,'1.2 Definitions and acronyms','Terms and abbreviations')
    h('I.2 Major Features',2)
    for idx,role in enumerate(ORG,1):
        h(f'I.2.{idx} Features for the {role}',3)
        b.num_list([f'F{name[3:5]}: {name[6:]}: {fields["Description"][0]}' for name,fields in specs if role in fields['Primary actor'][0]], bullets=True)
    h('I.3 System context',2); sec(srs,'2.1 Product perspective'); sec(analysis,context.title)
    h('External Users',4)
    b.num_list([f'**{actor}:** {work} {restriction}' for actor,work,restriction in table_rows(srs.get('2.2 User classes and permissions').lines)[1:]])
    h('External Systems',4)
    b.para('None. ARS has no direct connection to another results system. The Results Manager uploads approved entry files and downloads published rankings as PDF or CSV (IF-13, IF-14).')
    h('Stakeholders and operating constraints',4); sec(business,'Stakeholders'); sec(srs,'2.3 Operating environment and constraints'); sec(srs,'2.4 Assumptions and limitations')
    h('I.4 Nonfunction Requirements',2)
    quality = srs.get('3.5 Non-functional requirements')
    quality_names = {'NFR-01':'Correctness','NFR-02':'Submission response time','NFR-03':'Worklist freshness',
                     'NFR-07':'Authorization','NFR-08':'Audit integrity','NFR-09':'Usability',
                     'NFR-11':'Export privacy','NFR-12':'Time integrity'}
    for line in quality.lines:
        if line and not line.startswith('|'):
            b.para(line)
        elif line.startswith('| NFR-'):
            ident, criterion, measure = table_rows([line])[0]
            b.para(f'{ident} {quality_names[ident]}: {criterion}')
            b.num_list([measure],bullets=True)
    h('External interfaces',4); sec(srs,'3.4 External interfaces','External interfaces')
    h('I.5 Functional requirements',2); h('I.5.1 Use case diagrams',3)
    sec(srs,'3.1 Use case diagram and owners','Use cases and responsible members')
    h('I.5.2 Use case descriptions',3); sec(srs,uc_title)
    for name,fields in specs:
        b.use_case_table(name,fields)
    br = table_rows(srs.get('3.3 Business rules').lines)
    b.grid(br,'Business rules',widths=(1,5,2.5))
    for line in srs.get('3.3 Business rules').lines:
        if line and not line.startswith('|'): b.para(line)
    h('I.5.3 Activity diagrams',3)
    sec(business,'Business process',height_limit=166)
    layout_section('I.6 Data Requirements',2,wide=True)
    cut = next(i for i,l in enumerate(entity.lines) if l.startswith('Figure ')) + 1
    b.markdown(analysis, entity.lines[:cut], tables=False)
    b.layout(False)
    b.markdown(analysis, entity.lines[cut:], tables=False)
    b.grid(table_rows(entity.lines),'Entity classes',widths=(2.2,3.0,3.4))
    h('Data dictionary',4)
    b.grid(table_rows(srs.get('3.6 Data requirements summary').lines), 'Data requirements by record group', widths=(2.8,5.8))
    dictionary(b,analysis,design)
    b.part = 'II'
    h('II. Analysis models',1); h('II.1 Interaction diagrams',2)
    sec(analysis,'1. Object structuring')
    h('Control class hierarchy',4); sec(analysis,control.title)
    h('Algorithm specifications',4); sec(analysis,'Algorithm specifications','Algorithm formulas')
    sec(analysis,'3. Dynamic model', tables=False)
    for i,uc in enumerate(dynamic):
        figs = figures_in(analysis,uc)
        b.layout(wide_image(figs[0]))
        h(uc.title,4)
        for line in uc.lines:
            if line in analysis.figures:
                fig = analysis.figures[line]
                if fig != figs[0]: b.layout(wide_image(fig))
                b.image(fig, 156 if i == 0 and fig == figs[0] else None)
            elif line and not FIG.fullmatch(line): b.para(analysis.refs(line))
    layout_section('II.2 State diagram',2); sec(analysis,'4. State-dependent control')
    for section in states:
        h(section.title,4)
        b.markdown(analysis,section.lines,section.title+' transitions')
    b.part = 'III'; h('III. Design specification',1); h('III.1 Integrated Communication Diagrams',2)
    sec(design,design.sections[0].title)
    sec(design,design_first[0],height_limit=172)
    h('III.2 System High-Level Design',2)
    h('Design decisions and transformations',4); sec(design,design_first[1], 'Design decisions and transformations')
    h('Design evaluation and improved architecture',4); sec(design,design_first[2],'Evaluation scenarios')
    h('Architecture views',4); sec(design,'4. Architecture views','Architecture viewpoints'); h(logical.title,5); b.markdown(design, logical.lines, figures=False)
    b.para(f'Figure {package.label} groups the design classes. Figure {component.label} shows the components. Figures {class_f[0].label}–{class_f[-1].label} give the class details.')
    for name in ('Dynamic view','Deployment view'):
        view_figures = figures_in(design,design.get(name))
        layout_section(name,5,wide=bool(view_figures) and name=='Dynamic view' and wide_image(view_figures[0]))
        if name == 'Dynamic view':  # the UC-09 interaction lives in 03; cite its generated label instead of a link
            uc09 = next(f for f in analysis.figures.values() if f.path.name.startswith('UC-09') and f.path.parent.name == 'sequence')
            text = re.sub(r'\[UC-09 publication interaction\]\([^)]*\)', f'UC-09 sequence (Figure {uc09.label})', ' '.join(filter(None, design.get(name).lines)))
            b.para(design.refs(text))
        else: sec(design,name)
    b.layout(False); h('PIM and PSM grouping',4)
    sec(design,'7. PIM and PSM grouping','PIM and PSM grouping')
    b.layout(False, fresh=True)
    h('III.3 Component and Package Diagram',2)
    b.para('The presentation package uses the service contracts. Only the application server accesses the database.')
    b.image(package)
    b.image(component)
    h('III.4 Detail Design',2)
    for f in class_f:
        b.layout(wide_image(f) and f == class_f[0])
        b.image(f)
    b.layout(False); h('Detailed class specifications',4)
    sec(design,'5. Detailed class specifications','Class specification index')
    for s in design.children('5. Detailed class specifications'):
        h(s.title,min(5,s.level+1)); b.markdown(design,s.lines,s.title)
    h('III.5 Database Design',2)
    db_section = design.get('6. Database design')
    lines = db_section.lines
    img = next(i for i,l in enumerate(lines) if l in design.figures)
    cap = next(i for i in range(img,len(lines)) if lines[i].startswith('Figure ')) + 1
    b.markdown(design,lines[:img],tables=False)
    b.layout(True, fresh=True)
    b.markdown(design,lines[img:cap],tables=False)
    b.layout(False)
    b.markdown(design,lines[cap:],tables=False)
    b.grid(table_rows(db_section.lines),'Keys and integrity boundaries',widths=(2.2,6.4))
    relational_schema(b)
    h('III.6 References',2)
    refs=[]
    for source in (business,srs,analysis,design):
        for line in source.get('References').lines:
            if (('http' in line or 'project-brief' in line or line.startswith(('- Hassan','- ISO/'))) and line not in refs): refs.append(line)
    b.markdown(business,refs)
    for source in (business,srs,analysis,design):
        for fig in source.figures.values():
            if not fig.label or fig.path not in b.emitted:
                raise ValueError(f'Unmapped figure: {fig.path}')
    OUTPUT.parent.mkdir(parents=True,exist_ok=True)
    b.doc.save(OUTPUT)
    return OUTPUT


def export_word(docx):
    from tempfile import TemporaryDirectory
    result = docx.with_suffix('.pdf')
    with TemporaryDirectory(dir=result.parent) as directory:
        staged = Path(directory)/result.name
        update_and_export(docx,staged)
        staged.replace(result)
    return result


def keep_fitting_tables(doc):
    """Let Word measure split tables; keep a table whole if it fits with its caption."""
    def span(r):
        return (doc.Range(r.End-1, r.End-1).Information(3)
                - doc.Range(r.Start, r.Start).Information(3))

    for table in doc.Tables:
        r = table.Range
        if span(r) != 1:
            continue
        caption = doc.Range(r.Start-1, r.Start-1).Paragraphs.First
        if not caption.Range.Text.startswith('Table '):
            continue
        caption.Format.PageBreakBefore = True
        if span(r) == 0:
            doc.Range(r.Start, table.Rows.Last.Range.Start).ParagraphFormat.KeepWithNext = True
        caption.Format.PageBreakBefore = False


def update_and_export(docx,pdf):
    try:
        from win32com.client import DispatchEx
    except ImportError:
        script = '''$ErrorActionPreference='Stop'; $w=New-Object -ComObject Word.Application
        try { $w.Visible=$false; $w.DisplayAlerts=0; $d=$w.Documents.Open($env:RDS_DOCX)
          $d.Fields.Update() | Out-Null; $d.TablesOfContents.Item(1).Update(); $d.Repaginate();
          function Span($r) {
            $d.Range($r.End-1,$r.End-1).Information(3) - $d.Range($r.Start,$r.Start).Information(3)
          }
          foreach ($table in $d.Tables) {
            $r=$table.Range; if ((Span $r) -ne 1) {continue}
            $cap=$d.Range($r.Start-1,$r.Start-1).Paragraphs.First
            if (!$cap.Range.Text.StartsWith('Table ')) {continue}
            $cap.Format.PageBreakBefore=-1
            if ((Span $r) -eq 0) {$d.Range($r.Start,$table.Rows.Last.Range.Start).ParagraphFormat.KeepWithNext=-1}
            $cap.Format.PageBreakBefore=0
          }
          $d.Repaginate()
          $toc=$d.TablesOfContents.Item(1); $toc.UpdatePageNumbers(); $toc.Range.Font.Bold=0; $toc.Range.Font.Italic=0; $d.Save();
          $d.ExportAsFixedFormat2($env:RDS_PDF,17,$false,0,0,1,1,0,$true,$true,1,$true,$true,$false,$true)
        } finally { if ($d) {$d.Close(0)}; $w.Quit() }'''
        import os
        subprocess.run(['powershell','-NoProfile','-Command',script], check=True,
                       env={**os.environ,'RDS_DOCX':str(docx),'RDS_PDF':str(pdf)})
    else:
        word = DispatchEx('Word.Application'); doc = None
        try:
            word.Visible = False; word.DisplayAlerts = 0
            doc = word.Documents.Open(str(docx), ReadOnly=False, AddToRecentFiles=False)
            doc.Fields.Update()
            toc = doc.TablesOfContents.Item(1)
            toc.Update(); doc.Repaginate()
            keep_fitting_tables(doc)
            doc.Repaginate(); toc.UpdatePageNumbers()
            toc.Range.Font.Bold = 0
            toc.Range.Font.Italic = 0
            doc.Save()
            doc.ExportAsFixedFormat2(str(pdf),17,CreateBookmarks=1,OptimizeForImageQuality=True)
        finally:
            if doc is not None: doc.Close(0)
            word.Quit()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--render-dir',type=Path,help='directory for rendered PDF page PNGs')
    args=parser.parse_args()
    docx=build(); pdf=export_word(docx)
    print(docx, pdf, sep='\n')
    if args.render_dir:
        import pymupdf
        args.render_dir.mkdir(parents=True,exist_ok=True)
        with pymupdf.open(pdf) as document:
            for i,page in enumerate(document,1):
                page.get_pixmap(dpi=100, alpha=False).save(args.render_dir/f'page-{i:03}.png')
            print(f'{len(document)} pages rendered to {args.render_dir}')
