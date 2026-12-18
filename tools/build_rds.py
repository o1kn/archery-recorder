"""Build the Group 4 RDS from the English source documents and their model data.

Requires python-docx, Pillow, and Microsoft Word (pywin32 or Windows PowerShell).
Use --render-dir DIR to render the exported PDF with PyMuPDF for inspection.
"""
import argparse
from pathlib import Path

from build_design import SCHEMA_TABLES
from domain_model import ENTITIES
from rds_data import DESCRIPTIONS, ENTITY_NOTES
from rds_markdown import ROOT, FIG, LINK, Source, table_rows, use_case, figures_in, wide_image, assign_labels
from rds_word import Book, REPOSITORY, export_word
from screen_flow import add_to_word as screen_flow
OUTPUT = ROOT / 'rds' / ('private' if __import__('os').environ.get('ARS_PRIVATE') else '') / 'G4-Archery-Recorder-RDS.docx'
ORG = ('Results Manager', 'Scorer', 'Judge', 'Viewer')


def dictionary(book, analysis, design):
    groups = table_rows(analysis.get('Entity classes').lines)[1:]
    supported = ENTITY_NOTES
    domains = {row[0]:row[-1] for row in table_rows(design.get('Domain classes').lines)[1:]}
    entities = {e.name:e for e in ENTITIES.values()}
    seen = set()
    rows, bands = [['Attribute','Type','Size','Description']], []
    book.para('Size is a suggested length for identifiers and text, not a database constraint.')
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
            if name == 'Entry':
                bands.append(len(rows))
                rows.append(['Entry membership', 'One athlete in one entry (entry_member).'])
                rows.append(['noticeReceivedAt', 'DateTime [0..1]', '',
                             "When the committee received the written substitution notice for this replacement "
                             "(entry_member.notice_received_at). Empty for original members. Compare with "
                             "Event.substitutionDeadline, not the time of data entry."])
    book.grid(rows,'Data Description (Data dictionary)',bands=bands,size=12,after=4,prototype='dictionary')
    if seen != set(entities):
        raise ValueError(f'Unmapped dictionary entities: {set(entities)-seen}')


def relational_schema(book):
    book.heading('Relational schema', 4)
    book.para('Only columns marked ? allow nulls in these tables.')
    for _, _, name, lines, _ in SCHEMA_TABLES:
        cols = []
        for line in lines:
            for col in line.split(' · '):
                attr, typ, *_ = col.split()
                cols.append(attr + ': ' + typ)
        book.para(f'**{name}**(' + ', '.join(cols) + ')')


def review_index(book, trace):
    rows = table_rows(trace.get('Use case ownership').lines)
    sections = {
        'BRD': 'Purpose', 'workflow': 'Workflow', 'actors and use cases': 'Actors',
        'system context': 'Context', 'External and boundary classes': 'Boundaries',
        'data requirements': 'DataRequirements', 'entity model': 'EntityModel',
        'Quality requirements': 'Quality', 'integration': 'Integration',
        'design decisions': 'Decisions', 'evaluation': 'Evaluation',
        'Control hierarchy': 'ControlHierarchy', 'components and packages': 'Components',
        'scoring policies': 'Policies', 'Deployment': 'Deployment', 'database schema': 'Schema',
        'PIM and PSM': 'ModelGroups',
    }
    book.heading('Interaction diagrams, business rules and design decisions by member', 4)
    index = [['Member', 'Interaction diagrams', 'Business rules', 'Design decisions']]
    checklists = {s.title.split()[0]: s for s in trace.children('Use case ownership')}
    for row in rows[1:]:
        name = LINK.fullmatch(row[0])[1]
        member = name.split()[0]
        cases = [label for label, _ in LINK.findall(row[1])]
        scope = [label for label, _ in LINK.findall('\n'.join(checklists[member].lines))]
        rules, = (label for label in scope if label.startswith('BR-'))
        decisions, = (label for label in scope if label.startswith('DD-'))
        diagrams = ', '.join(f'[{uc[:5]}](#Interaction{uc[3:5]})' for uc in cases)
        index.append([name, diagrams, f'[{rules}](#BusinessRules)', f'[{decisions}](#Decisions)'])
        row[0] = f'[{name}](#{member})'
        row[1] = '<br>'.join(f'[{uc}](#UC{uc[3:5]})' for uc in cases)
        row[2] = ', '.join(f'[{label}](#{sections[label]})' for label, url in LINK.findall(row[2])
                           if url != '../README.md#rds-document')
    table = book.grid(index, widths=(2.6, 2.3, 2.4, 2.7), linked=True, size=10.5)
    for row in table.rows[1:]:
        name = row.cells[0].paragraphs[0]
        book.bookmark(name.text.split()[0], name)
    return rows


def interface_appendix(book, ui):
    book.layout(False, fresh=True)
    book.para('Appendix A. User interface design', style='Heading 1')
    book.bookmark('ScreenFlow', book.heading('A.1 Screen flow', 2))
    screen_flow(book)
    book.caption('Figure A-1', 'Screen navigation by role', False)
    for line in ui.get('Screen flow').lines:
        if line:
            book.linked_para(line)

    mockups = figures_in(ui, ui.get('Screen mockups'))
    for i, fig in enumerate(mockups, 2):
        book.layout(True, fresh=True)
        if i == 2:
            book.bookmark('ScreenMockups', book.heading('A.2 Screen mockups', 2))
        fig.label = f'A-{i}'
        book.image(fig, height_limit=121 if i == 2 else 131)

    book.layout(False, fresh=True)
    book.heading('A.3 Exceptions and permissions', 2)
    cases = ui.get('Exceptions and permissions').lines
    for line in cases:
        if line and not line.startswith('|'):
            book.linked_para(line)
    book.grid(table_rows(cases), widths=(2, 4.3, 3.7), linked=True, size=10.5)
    components, = figures_in(ui, ui.get('Components'))
    components.label = f'A-{len(mockups) + 2}'
    book.image(components, height_limit=92)


def build():
    business, srs, analysis, design, ui = (Source(prefix) for prefix in ('01','02','03','04','05'))
    b = Book()
    h = b.heading
    def sec(source, name, caption='', **kwargs):
        b.markdown(source, source.get(name).lines, caption or name, **kwargs)
    def layout_section(title, level, wide=False):
        b.layout(wide)
        return h(title, level)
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
                    '3. Design evaluation and improved architecture','Concurrent tasks','Dynamic view','Deployment view',
                    '7. PIM and PSM grouping']
    assign_labels(ordered(design,[design.get(n) for n in design_first])+[package,component]+class_f+
                  figures_in(design,design.get('6. Database design')), 'III')
    analysis.link_labels = {'#3-dynamic-model': 'section II.1',
                            '01-business-requirements.md#scope': 'section I.1',
                            '02-software-requirements.md#22-user-classes-and-permissions': 'section I.3'}
    uc09 = next(f for f in analysis.figures.values() if f.path.name.startswith('UC-09') and f.path.parent.name == 'sequence')
    design.link_labels = {'03-analysis-model.md#uc-09-publish-official-results': f'UC-09 sequence (Figure {uc09.label})',
                          '02-software-requirements.md#24-assumptions-and-limitations': 'section I.3'}
    # The classification table links to the first and last drawing of each range.
    for source in (business, srs, analysis, design):
        for fig in source.figures.values():
            design.link_labels['../' + fig.path.relative_to(ROOT).as_posix()] = fig.label
            fig.caption = source.refs(fig.caption)
    b.cover()
    quality_title = 'I.4 Non-functional Requirements'
    states_title = 'II.2 State diagrams'
    detail_title = 'III.4 Detailed Design'
    brief_sections = {'1.':'I.1 Problem description', '2.':'I.5.3 Activity diagrams', '3.':'I.5.1 Use case diagrams',
                      '4.':'I.5.2 Use case descriptions', '5.':quality_title + ' (External interfaces)',
                      '6.':quality_title, '7.a.1':'I.3 System context', '7.a.2':'I.6 Data Requirements',
                      '7.a.3':'II.1 Interaction diagrams (Control class hierarchy)', '7.b.1':'II.1 Interaction diagrams',
                      '7.b.2':states_title, '8.':'III.1 Integrated Communication Diagrams',
                      '9.':'III.2 System High-Level Design (Design decisions and transformations)',
                      '10.':'III.2 System High-Level Design (Design evaluation and improved architecture)',
                      '11.':'III.2 System High-Level Design (Architecture views); III.3 Component and Package Diagram',
                      '12.':detail_title + '; III.5 Database Design', '13.':'III.2 System High-Level Design (PIM and PSM grouping)'}
    trace = Source('00')
    items = [row[0] for row in table_rows(trace.get('Item map').lines)[1:]]
    if {i.split()[0] for i in items} != set(brief_sections):
        raise ValueError('Brief item index is out of step with docs/00 Item map')
    b.next_break = True; h('Brief item index',4)
    b.grid([['Brief item','RDS section']]+[[i, brief_sections[i.split()[0]]] for i in items],'Brief item index',widths=(4,4.6))
    team = review_index(b, trace)
    b.next_break = True
    h('I. Requirement Specification', 1); b.bookmark('Purpose', h('I.1 Problem description', 2))
    purpose = ' '.join(filter(None,business.get('Purpose and background').lines))
    b.para('**Purpose:** '+purpose)
    b.num_list([f'**{i}.** {outcome} ({uc})' for i,outcome,uc in table_rows(business.get('Business requirements').lines)[1:]])
    sec(business,'Scope')
    h('Business objectives',4); sec(business,'Business objectives')
    h('Terms and abbreviations',4); sec(srs,'1.2 Definitions and acronyms','Terms and abbreviations')
    h('I.2 Major Features',2)
    for idx,role in enumerate(ORG,1):
        h(f'I.2.{idx} Features for the {role}',3)
        b.num_list([f'F{name[3:5]}: {name[6:]}: {fields["Description"][0]}' for name,fields in specs if role in fields['Primary actor'][0]], bullets=True)
    b.bookmark('Context', h('I.3 System context',2)); sec(srs,'2.1 Product perspective'); sec(analysis,context.title)
    h('Actor-facing clients',4); sec(analysis,'Actor-facing clients','View classification by actor and client')
    h('External Users',4)
    b.num_list([f'**{actor}:** {work} {restriction}' for actor,work,restriction in table_rows(srs.get('2.2 User classes and permissions').lines)[1:]])
    sec(srs,'Tournament roles and ARS actors')
    h('External Systems',4)
    b.para('ARS has no direct link to other results systems. The Results Manager imports entries and exports rankings (IF-12, IF-13).')
    h('Stakeholders and operating constraints',4); sec(business,'Stakeholders'); sec(srs,'2.3 Operating environment and constraints'); sec(srs,'2.4 Assumptions and limitations')
    b.bookmark('Quality', h(quality_title,2))
    quality = srs.get('3.5 Non-functional requirements')
    quality_names = {'NFR-01':'Audit integrity','NFR-02':'Usability and recovery reconciliation',
                     'NFR-03':'Recoverability','NFR-04':'Authorization',
                     'NFR-05':'Export privacy','NFR-06':'Login and read isolation',
                     'NFR-07':'Submission response time','NFR-08':'Worklist freshness',
                     'NFR-09':'Live scoreboard latency'}
    for line in quality.lines:
        if line and not line.startswith('|'):
            b.para(line)
        elif line.startswith('| NFR-'):
            ident, criterion, measure = table_rows([line])[0]
            b.para(f'{ident} {quality_names[ident]}: {criterion}')
            b.num_list([measure],bullets=True)
    h('External interfaces',4); sec(srs,'3.4 External interfaces','External interfaces')
    b.linked_para('Appendix A shows [which screens each role can open](#ScreenFlow) '
                  'and [the screen mockups](#ScreenMockups).')
    h('I.5 Functional requirements',2); b.bookmark('Actors', h('I.5.1 Use case diagrams',3))
    sec(srs,'3.1 Use case diagram and owners','Use cases and responsible members')
    b.para('Select a name for the review list, a use case for its specification or a shared task '
           'for the relevant section in this document.').paragraph_format.keep_with_next = True
    b.grid(team, 'Team responsibilities', widths=(2.4, 3.6, 3.4), linked=True)
    h('I.5.2 Use case descriptions',3); sec(srs,uc_title)
    b.para('Date Created is the date each use case first appeared in the project history.').paragraph_format.keep_with_next = True
    for name,fields in specs:
        b.use_case_table(name,fields)
    br = table_rows(srs.get('3.3 Business rules').lines)
    b.grid(br,'Business rules',widths=(1,5,2.5),bookmark='BusinessRules')
    for line in srs.get('3.3 Business rules').lines:
        if line and not line.startswith('|'): b.para(line)
    b.bookmark('Workflow', h('I.5.3 Activity diagrams',3))
    sec(business,'Business process',height_limit=166)
    b.bookmark('EntityModel', layout_section('I.6 Data Requirements',2,wide=True))
    cut = next(i for i,l in enumerate(entity.lines) if l.startswith('Figure ')) + 1
    b.markdown(analysis, entity.lines[:cut], tables=False)
    b.layout(False)
    b.markdown(analysis, entity.lines[cut:], tables=False)
    b.grid(table_rows(entity.lines),'Entity classes',widths=(2.2,3.0,3.4))
    b.bookmark('DataRequirements', h('Data dictionary',4))
    b.grid(table_rows(srs.get('3.6 Data requirements summary').lines), 'Data requirements by record group', widths=(2.8,5.8))
    dictionary(b,analysis,design)
    b.part = 'II'
    h('II. Analysis models',1); h('II.1 Interaction diagrams',2)
    sec(analysis,'1. Object structuring','Object structuring')
    b.bookmark('ControlHierarchy', h('Control class hierarchy',4)); sec(analysis,control.title)
    h('Algorithm specifications',4)
    sec(analysis,'Algorithm specifications', (
        'Arrow values, totals and countbacks', 'Scorecard reconciliation', 'Qualification ranking and cutoff ties',
        'Team and Mixed Team seeding', 'Set and cumulative match scoring', 'Shoot-off comparison', 'Final placings'))
    sec(analysis,'3. Dynamic model', tables=False)
    for i,uc in enumerate(dynamic):
        figs = figures_in(analysis,uc)
        b.layout(wide_image(figs[0]))
        b.bookmark('Interaction' + uc.title[3:5], h(uc.title,4))
        for line in uc.lines:
            if line in analysis.figures:
                fig = analysis.figures[line]
                if fig != figs[0]: b.layout(wide_image(fig))
                b.image(fig, 156 if i == 0 and fig == figs[0] else None)
            elif line and not FIG.fullmatch(line): b.para(analysis.refs(line))
    layout_section(states_title,2); sec(analysis,'4. State-dependent control')
    for section in states:
        h(section.title,4)
        b.markdown(analysis,section.lines,section.title+' transitions')
    b.part = 'III'; h('III. Design specification',1)
    b.bookmark('Integration', h('III.1 Integrated Communication Diagrams',2))
    sec(design,design.sections[0].title)
    sec(design,design_first[0],height_limit=172)
    h('III.2 System High-Level Design',2)
    b.bookmark('Decisions', h('Design decisions and transformations',4))
    sec(design,design_first[1], ('Design decisions and rationale', 'From analysis models to design artifacts'))
    b.bookmark('Evaluation', h('Design evaluation and improved architecture',4))
    sec(design,design_first[2], (
        'Quality attribute priorities', 'Evaluation scenarios and proposed improvements',
        'Security controls', 'Human error and protection',
        'Sensitivity points and tradeoffs', 'Comparison of architectural styles'))
    h('Concurrent tasks',5)
    sec(design,'Concurrent tasks', ('Task selection and responsibilities', 'Proposed configuration settings', 'Shared data and concurrency controls'))
    h('Architecture views',4); sec(design,'4. Architecture views','Architecture viewpoints'); h(logical.title,5); b.markdown(design, logical.lines, figures=False)
    b.para(f'Figures {package.label} and {component.label} show packages and components. Figures {class_f[0].label} to {class_f[-1].label} detail the classes.')
    h('Dynamic view',5)
    sec(design,'Dynamic view',figures=False)
    for fig in figures_in(design,design.get('Dynamic view')):
        b.layout(wide_image(fig))
        b.image(fig)
    b.bookmark('Deployment', layout_section('Deployment view',5))
    sec(design,'Deployment view')
    b.layout(False); b.bookmark('ModelGroups', h('PIM and PSM grouping',4))
    sec(design,'7. PIM and PSM grouping', (
        'Diagram classification by PIM and PSM', 'Mapping PIM elements to platform mechanisms',
        'REST API endpoints and response codes'))
    b.layout(False, fresh=True)
    b.bookmark('Components', h('III.3 Component and Package Diagram',2))
    b.para('The presentation package uses the service contracts. Only the application server accesses the database.')
    b.image(package)
    b.image(component)
    h(detail_title,2)
    for f in class_f:
        b.layout(wide_image(f) and f == class_f[0])
        b.image(f)
    b.layout(False); h('Detailed class specifications',4)
    sec(design,'5. Detailed class specifications','Class specification index')
    for s in design.children('5. Detailed class specifications'):
        title = h(s.title,min(5,s.level+1))
        if s.title == 'Validators and calculation policies':
            b.bookmark('Policies', title)
        b.markdown(design,s.lines,s.title)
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
    b.next_break = True
    h('III.6 Resolved and unresolved requirements',2)
    sec(design,'8. Resolved and unresolved requirements','Resolved and unresolved requirements')
    b.next_break = True
    h('III.7 References',2)
    b.linked_para(f'Git: [{REPOSITORY}]({REPOSITORY})')
    refs = {}
    for source in (business,srs,analysis,design,ui):
        for line in source.get('References').lines:
            if line.startswith('- '):
                targets = tuple(m[2] for m in LINK.finditer(line))
                if not targets:
                    raise ValueError(f'Missing reference URL: {line}')
                if all(url.endswith('.md') for url in targets):
                    for label, url in LINK.findall(line):
                        refs.setdefault((url,), f'[{label}]({url}).')
                else:
                    citation = line[2:].rstrip('.') + '.'
                    if len(citation) > len(refs.get(targets, '')):
                        refs[targets] = citation
    b.references(refs.values())
    interface_appendix(b, ui)
    for source in (business,srs,analysis,design,ui):
        for fig in source.figures.values():
            if not fig.label or fig.path not in b.emitted:
                raise ValueError(f'Unmapped figure: {fig.path}')
    for figure, target in [('external-boundary-classes', 'Boundaries'), ('database-schema', 'Schema')]:
        p, = (p for path, p in b.emitted.items() if path.stem == figure)
        b.bookmark(target, p)
    missing = set(b.doc.element.xpath('//w:hyperlink/@w:anchor')) - b.bookmarks
    if missing:
        raise ValueError(f'Missing RDS bookmarks: {sorted(missing)}')
    OUTPUT.parent.mkdir(parents=True,exist_ok=True)
    b.doc.save(OUTPUT)
    return OUTPUT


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
