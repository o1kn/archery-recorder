"""Word document writer for the RDS: the Book wrapper over the sample template, and Word export."""
from collections import Counter
from copy import deepcopy
from io import BytesIO
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import urljoin

from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT, WD_ROW_HEIGHT_RULE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor
from docx.text.paragraph import Paragraph
from PIL import Image

from rds_data import TITLE, SYSTEM, TOPIC, MEMBERS, UC_CREATED, CHANGES, VERSION, RELEASE_DATES
from rds_markdown import ROOT, DOCS, LINK, FIG, HEADING, UC_FIELDS, table_rows

TEMPLATE = ROOT / 'rds' / 'template-from-sample.docx'
REPOSITORY = 'https://github.com/o1kn/archery-recorder'
GITHUB = REPOSITORY + '/blob/main/'
RAW_GITHUB = 'https://raw.githubusercontent.com/o1kn/archery-recorder/refs/heads/main/'
PUNCTUATION = str.maketrans({'–': '-', '—': '-', '’': "'", '‘': "'", '“': '"', '”': '"', '…': '...'})


def xml(tag, **attrs):
    el = OxmlElement('w:' + tag)
    for key, value in attrs.items():
        el.set(qn('w:' + key), str(value))
    return el


def hyperlink(p, label, url, size=12):
    if url.startswith('#'):
        link = xml('hyperlink', anchor=url[1:])
    else:
        link = xml('hyperlink')
        link.set(qn('r:id'), p.part.relate_to(url, RT.HYPERLINK, is_external=True))
    run = p.add_run(label.translate(PUNCTUATION))
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor.from_string('14558A')
    run.underline = False
    link.append(run._r)
    p._p.append(link)


def inline(p, text, bold=False):
    text = LINK.sub(r'\1', text).translate(PUNCTUATION)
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


def _linked_text(p, text, size=12):
    pos = 0
    for match in LINK.finditer(text):
        inline(p, text[pos:match.start()])
        url = match[2]
        if not url.startswith('#'):
            url = urljoin(GITHUB + DOCS.relative_to(ROOT).as_posix() + '/', url)
        hyperlink(p, match[1], url, size)
        pos = match.end()
    inline(p, text[pos:])


class Book:
    def __init__(self):
        self.doc = Document(TEMPLATE)
        self.retain_sample()
        self.part = 'I'
        self.count = Counter()
        self.emitted = {}
        self.bookmarks = set()
        self.next_break = False
        self.wide = False
        self.sec = self.doc.sections[0]
        self.paper_size()
        from docx.enum.style import WD_STYLE_TYPE
        from docx.enum.text import WD_TAB_ALIGNMENT, WD_TAB_LEADER
        styles = self.doc.styles
        # Word applies these character styles when refreshing the linked table of contents.
        for name in ('Hyperlink', 'FollowedHyperlink'):
            if name not in styles:
                styles.add_style(name, WD_STYLE_TYPE.CHARACTER, builtin=True)
            styles[name].font.underline = False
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
        props.title, props.subject, props.author = TITLE + ': ' + SYSTEM, 'SWD392', 'Group 4'
        props.version = VERSION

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
        # Drop the template's floating line and its VML fallback together.
        for rule in self.footer_prototype.xpath('./w:r[.//wp:anchor]'):
            self.footer_prototype.remove(rule)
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
        # Retain the sample's table style, but fit the longest attribute on one line.
        self.prototypes = {'uc': ([col.width for col in uc.columns],deepcopy(uc._tbl.tblPr)),
                           'dictionary': ((112, 60, 32, 264),deepcopy(dictionary._tbl.tblPr))}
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
            if t.text and 'FOS' in t.text:
                t.text = f'ARS-RDS_v{VERSION} '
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
        elif p._p.getprevious().tag == qn('w:tbl'):
            p.paragraph_format.space_before = Pt(12)
        return inline(p, text)

    def bookmark(self, name, p):
        if name in self.bookmarks:
            raise ValueError(f'Duplicate RDS bookmark: {name}')
        self.bookmarks.add(name)
        ident = len(self.bookmarks)
        p._p.get_or_add_pPr().addnext(xml('bookmarkStart', id=ident, name=name))
        p._p.append(xml('bookmarkEnd', id=ident))

    def linked_para(self, text):
        p = self.para()
        p.paragraph_format.first_line_indent = Pt(0)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        _linked_text(p, text)
        return p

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
        p.paragraph_format.first_line_indent = Pt(0)
        p.add_run(label + ' ' + LINK.sub(r'\1',text).translate(PUNCTUATION))
        p.paragraph_format.keep_with_next = above
        # The short gap faces the object. Consecutive tables need a clear break.
        if above:
            p.paragraph_format.space_before = Pt(20 if p._p.getprevious().tag == qn('w:tbl') else 10)
            p.paragraph_format.space_after = Pt(4)
        else:
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(12)
        return p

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
    def cell_text(p, text, *, size=12, bold=False, alignment=WD_ALIGN_PARAGRAPH.LEFT, after=3, linked=False):
        pf = p.paragraph_format
        pf.first_line_indent = pf.left_indent = Pt(0)
        pf.alignment = alignment
        pf.space_before, pf.space_after, pf.line_spacing = Pt(0), Pt(after), 1.0
        if linked and not bold:
            _linked_text(p, text, size)
        else:
            inline(p,text,bold)
        for run in p.runs:
            run.font.size = Pt(size)

    def table_caption(self, caption):
        self.count[self.part] += 1
        return self.caption(f'Table {self.part}-{self.count[self.part]}',caption,True)

    @staticmethod
    def paginate_row(row, keep_next):
        pr = row._tr.get_or_add_trPr()
        if pr.find(qn('w:cantSplit')) is None:
            pr.insert_element_before(xml('cantSplit'), 'w:trHeight', 'w:tblHeader')
        for cell in row._tr.tc_lst:
            for p in cell.iter(qn('w:p')):
                Paragraph(p, row).paragraph_format.keep_with_next = keep_next

    def grid(self, rows, caption=None, widths=None, bands=(), size=11, after=3, prototype=None, linked=False, bookmark=None):
        if caption:
            title = self.table_caption(caption)
            if bookmark:
                self.bookmark(bookmark, title)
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
                self.cell_text(p,content,size=size,bold=i==0 or (i in bands and j==0),after=after,linked=linked,
                               alignment=WD_ALIGN_PARAGRAPH.CENTER if i == 0 or i in bands and j==0 else WD_ALIGN_PARAGRAPH.LEFT)
            # Keep the first three records with the caption. Word measures
            # whether the whole table fits, since row count alone cannot tell.
            self.paginate_row(r, i+1 < len(rows) and (i < 3 or i in bands))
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

    def references(self, items):
        for text in items:
            p = self.linked_para(text)
            p.paragraph_format.left_indent = Pt(18)
            p.paragraph_format.first_line_indent = Pt(-18)

    def use_case_table(self, name, fields):
        self.bookmark('UC' + name[3:5], self.table_caption('Use case description for '+name[6:]))
        table = self.new_table(None,outside=12,prototype='uc')
        rows = [
            [('ID and Name', [name])],
            [('Owner',fields['Owner']), ('Date Created',[UC_CREATED[name[:5]]])],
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
                self.emitted.setdefault(fig.path, p)
                p.paragraph_format.first_line_indent = Pt(0)
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.keep_with_next = True
                p.paragraph_format.space_before = Pt(12)
                p.paragraph_format.space_after = Pt(0)
                p.add_run().add_picture(data, width=Mm(width))._inline.docPr.set('descr', fig.alt)
                suffix = f' (panel {part+1} of {panels})' if panels > 1 else ''
                caption = self.caption(f'Figure {fig.label}', fig.caption + suffix, False)
                caption.paragraph_format.keep_together = True
                caption.add_run().add_break()
                hyperlink(caption, 'View full-size', RAW_GITHUB + fig.path.relative_to(ROOT).as_posix())

    def markdown(self, source, lines, table_titles=(), *, figures=True, tables=True, height_limit=None):
        captions = iter((table_titles,) if isinstance(table_titles, str) else table_titles)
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
                    rows = table_rows(source.refs(row) for row in lines[i-1:end])
                    title = next(captions, None)
                    if not title:
                        raise ValueError(f'Missing table caption in {source.path.name}: {rows[0]}')
                    self.grid(rows, title)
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
        if not isinstance(table_titles, str) and next(captions, None) is not None:
            raise ValueError(f'Unused table caption in {source.path.name}: {table_titles}')

    def cover(self):
        f = self.front
        self.replace_text(f['system'],SYSTEM)
        self.replace_text(f['version'], 'Version: ' + VERSION)
        self.replace_text(f['place'], 'Hanoi, December 2026')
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
        group = f['subject'].insert_paragraph_before()
        group.alignment = WD_ALIGN_PARAGRAPH.CENTER
        group.paragraph_format.space_after = Pt(15)
        name = group.add_run('Group 4')
        name.font.size, name.bold = Pt(18), True
        place = f['place']
        topic = place.insert_paragraph_before(TOPIC)
        topic.alignment = WD_ALIGN_PARAGRAPH.CENTER
        topic.paragraph_format.first_line_indent = Pt(0)
        topic.paragraph_format.line_spacing = 1
        topic.paragraph_format.space_after = Pt(3)
        members = self.grid([['No','Roll number','Full name'], *[[str(i),*m] for i,m in enumerate(MEMBERS,1)]],
                            widths=(1,3,5),size=12,after=0)
        place._p.addprevious(members._tbl)
        place.paragraph_format.space_before,place.paragraph_format.space_after = Pt(38),Pt(0)
        changes = f['changes'].paragraph_format
        changes.page_break_before = True
        changes.space_before,changes.space_after,changes.left_indent = Pt(0),Pt(6),Pt(0)
        table = self.change_table
        action = table.cell(0, 2).paragraphs[0]
        self.replace_text(action, 'A*, M, D')
        action.paragraph_format.left_indent = action.paragraph_format.right_indent = Pt(0)
        self.replace_text(f['legend'], '*A - Added, M - Modified, D - Deleted')
        widths = [Pt(w) for w in (47, 61, 51, 74, 257)]
        table.autofit = False
        # Remove the converted template's top inset so the rows can centre their text.
        for top in table._tbl.xpath('./w:tblPr/w:tblCellMar/w:top'):
            top.set(qn('w:w'), '0')
        while len(table.rows) <= len(CHANGES):
            table._tbl.append(deepcopy(table.rows[-1]._tr))
        for col,width in zip(table.columns,widths):
            col.width = width
        for row in table.rows:
            row.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
            row.height = Pt(20)
            for c,width in zip(row.cells,widths,strict=True):
                c.width = width
                c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        for row, (version, action, author, detail) in zip(table.rows[1:], CHANGES, strict=True):
            values = ('V' + version, RELEASE_DATES[version], action, author, detail)
            for c, text in zip(row.cells, values, strict=True):
                p = c.paragraphs[0]
                self.replace_text(p,text.translate(PUNCTUATION))
                pf = p.paragraph_format
                pf.left_indent = pf.right_indent = pf.first_line_indent = Pt(0)
                pf.line_spacing, pf.space_after = 0.95,Pt(0)
                p.runs[0].font.name, p.runs[0].font.size = 'Tahoma',Pt(9)
        for i, row in enumerate(table.rows):
            self.paginate_row(row, i+1 < len(table.rows))
        f['legend'].paragraph_format.left_indent = Pt(36)
        f['legend'].alignment = WD_ALIGN_PARAGRAPH.LEFT
        f['legend'].paragraph_format.space_after = Pt(0)
        for level in (1, 2, 3):
            self.doc.styles[f'toc {level}'].paragraph_format.space_after = Pt(4)
        toc = f['toc'].paragraph_format
        toc.page_break_before = True
        toc.left_indent, toc.space_before, toc.space_after = Pt(21.6),Pt(1),Pt(10)
        p = self.para(); p._p.append(xml('fldSimple', instr='TOC \\o "1-3" \\h \\z \\u \\w'))
        self.next_break = True


COL_WIDTHS = {
    ('ID','Use case','Actor','Owner'): (1.4,4.4,1,1.6),
    ('ID','Interface','Input, action and response'): (1,2.8,5.4),
    ('ID','Acceptance criterion','How to measure'): (1.05,3.5,4.4),
    ('Class group','What to look up'): (2.6,5.6),
    ('Signature','Purpose'): (4,6),
    ('ID','Decision','Alternative considered','Rationale'): (1,3.5,2.4,3.8),
    ('Analysis artifact','Design transformation','Result'): (1.75,4.6,3.1),
    ('Operation','Allowed when','Result'): (2.1,3.3,4.2),
    ('Diagram file','Model','Classification basis'): (4.4,.8,3.1),
    ('Screen','Required interface','Signature','Permission and effect'): (1.65,1.6,3.2,3.7),
    ('Class','State or associations','Operation signatures','Condition and invariant'): (1.8,3,2.7,3.8),
    ('Class','Operation signatures','Guard and effect'): (2,3.3,4.4),
    ('Class','Signature','Input condition and decision'): (2,3.1,4.2),
    ('Class','Signature','Guard and effect'): (2,3.2,4.4),
    ('From','Trigger and guard','Destination and effect','Message'): (1.8,3.2,3.8,1.3),
    ('View','Stakeholders','Questions answered','Model kind','Decisions'): (1.5,1.9,3.5,2.0,1.4),
    ('Tables','Keys and integrity boundary'): (2.2,6.4),
    ('Role or group','ARS actor','Reason'): (2.1,2.1,4.4),
    ('Link','Messages by use case (→ from the first object to the second)'): (2.4,6.2),
    ('Group','Figures','Classification basis'): (1,2,5.6),
    ('Quality attribute','Refinement','Scenario','Importance, difficulty'): (2,3.6,1.2,1.8),
    ('Point','Kind','Attributes and scenarios','Effect'): (2.4,1.3,2.2,4.1),
    ('Style','Consistency (S1, S3)','Availability (S5, S6)','Modifiability (S8, S9)','Operations and team cost','Verdict'): (1.9,1.8,1.5,1.5,1.7,1.6),
    ('PIM element','Platform mechanism','Notes'): (2.6,3.2,3.2),
    ('Use case','Method and path','PIM operation','Main responses'): (1.2,3.6,2.6,1.4),
}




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


def update_and_export_mac(docx,pdf):
    """Word for Mac through AppleScript. Word is sandboxed, so it works on a copy inside its container.
    shortcut: skips keep_fitting_tables (no page-range queries here), so a table may split; build on Windows for that."""
    import shutil
    box = Path.home()/'Library/Containers/com.microsoft.Word/Data/tmp/ars-rds'
    box.mkdir(parents=True, exist_ok=True)
    work, out = box/docx.name, box/pdf.name
    shutil.copy(docx, work)
    script = f'''with timeout of 1800 seconds
    tell application "Microsoft Word"
      set d to open file name (POSIX file "{work}" as text)
      set c to table of contents 1 of d
      update c
      repaginate d
      update page numbers c
      set bold of font object of text object of c to false
      set italic of font object of text object of c to false
      save d
      save as d file name (POSIX file "{out}" as text) file format format PDF
      close d saving no
    end tell
    end timeout'''
    subprocess.run(['osascript', '-e', script], check=True)
    shutil.copy(work, docx)
    shutil.move(out, pdf)
    work.unlink()


def update_and_export(docx,pdf):
    if sys.platform == 'darwin':
        return update_and_export_mac(docx,pdf)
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


