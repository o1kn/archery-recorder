"""Static analysis (brief 7.a.1, 7.a.2): software system context diagram and entity class diagram.

The context diagram follows COMET's software system context class diagram: the system is one aggregate
«software system» class, every external class carries its COMET stereotype, and each association is named
from the external class's point of view [Gomaa, 7.8]. The entity diagram groups the «entity» classes into
subject-area packages; plain associations are named, whole-part compositions are not.
"""
from pathlib import Path
from domain_model import ENTITIES, RELATIONS, entity_box
from diagram_lib import Page, klass, ports

OUT = Path(__file__).resolve().parents[1] / 'diagrams/analysis'


def link(p, kind, src, dst, src_mult, dst_mult, name='', src_role='', dst_role='', points=None, style=''):
    """One association. Its name reads from src to dst; ends carry UML multiplicities and roles."""
    return p.edge(name, style, source=src, target=dst, points=points, kind=kind,
                  meta=dict(name=name, src_mult=src_mult, dst_mult=dst_mult, src_role=src_role, dst_role=dst_role))


def assoc(p, src, dst, src_mult, dst_mult, name='', **kw):
    return link(p, 'association', src, dst, src_mult, dst_mult, name, **kw)


def note(p, text, x, y, w, h):
    p.vertex(text, x, y, w, h, kind='note', meta={'text': text})


# ------------------------------------------------------------------ context diagram

def system_context():
    """Three authenticated roles are the only external classes; A1 carries the file exchange."""
    p = Page('Software system context diagram', 1000, 560)
    klass(p, 'sys', 'software system', 'ArcheryRecorder', [], 600, 250, w=300)

    # (id, name, y, association name read from the user to the system)
    users = [
        ('officer', 'ResultsOfficer', 60, 'Sets up events; uploads entry list; publishes and downloads results'),
        ('keeper', 'Scorekeeper', 250, 'Enters assigned scorecards'),
        ('judge', 'Judge', 440, 'Verifies cards; finalizes and amends results'),
    ]
    for cid, name, y, verb in users:
        klass(p, cid, 'external user', name, [], 40, y, w=230)
        assoc(p, cid, 'sys', '1..*', '1', verb)
    return p


# ------------------------------------------------------------------ entity class diagram

# Coordinates are local to each package detail. Extra lines leave room for wrapped attributes.
SUBJECTS = {
    'Competition setup': [('tour', 20, 65, 180, 0), ('ev', 335, 65, 240, 0), ('rs', 730, 65, 295, 0),
                          ('rd', 335, 310, 240, 0), ('ta', 730, 310, 230, 0)],
    'Participants and entries': [('en', 322, 55, 260, 0), ('ie', 40, 225, 170, 0), ('te', 552, 225, 155, 0),
                                 ('ath', 40, 415, 218, 0), ('del', 510, 415, 222, 0), ('lu', 836, 225, 230, 0)],
    'Ranking and publication': [('rt', 25, 60, 315, 1), ('rr', 25, 290, 280, 0),
                                ('ed', 472, 60, 265, 1), ('fp', 472, 290, 280, 1)],
    'Match play': [('mt', 355, 55, 270, 2), ('ms', 25, 55, 185, 0), ('set', 775, 55, 210, 0),
                   ('mr', 25, 300, 270, 0), ('so', 394, 326, 213, 0), ('soa', 755, 326, 240, 0)],
    'Scoring': [('sc', 30, 217, 310, 1), ('end', 45, 55, 205, 0), ('ar', 477, 55, 270, 0),
                ('call', 477, 202, 375, 1), ('pen', 477, 408, 375, 1), ('make', 477, 580, 375, 0)],
    'Adjudication': [('am', 32, 100, 266, 0), ('dc', 460, 100, 272, 1)],
    'Access and audit': [('us', 25, 65, 220, 0), ('ua', 378, 65, 230, 0), ('du', 760, 65, 195, 0),
                         ('au', 378, 260, 230, 0)],
}


def relation(p, src, dst, r, style='', points=None):
    edge = link(p, r.kind, src, dst, r.source_mult, r.target_mult, r.name,
                r.source_role, r.target_role, points, style)
    if r.target_role and not points:
        p.items[-1]['labels'] = [(r.source_mult, -.80), (r.target_mult, .52)]
    return edge


def heading(p, title, x, y, width):
    p.vertex(title, x, y, width, 30, 'align=left;fontSize=16;fontStyle=1;', kind='title')


def entity_classes():
    """One horizontal connector per relationship. Repeated class names denote the same classifier."""
    p = Page('Entity relationship overview', 1440, 1000)
    columns = [('Competition setup', 'Participants and entries', 'Access and audit'),
               ('Match play', 'Adjudication'), ('Ranking and publication', 'Scoring')]
    heading(p, 'Entity relationships', 18, 6, 1400)
    p.vertex('Read each link from left to right. Repeated names refer to the same class. '
             'A filled diamond marks ownership; a hollow triangle points to the parent class.',
             18, 38, 1390, 24, 'align=left;fontSize=12;', kind='text')

    def name_box(cid, key, x, y, h):
        e = ENTITIES[key]
        p.vertex(e.name, x, y, 128, h, 'fontSize=12;', cid=cid, kind='class',
                 meta={'name': e.name, 'attrs': (), 'abstract': e.abstract})

    for col, subjects in enumerate(columns):
        x, y = 18 + col * 480, 78
        for subject in subjects:
            heading(p, subject, x, y, 455)
            y += 37
            for src, *_ in SUBJECTS[subject]:
                edges = [(dst, rel) for (key, dst), rel in RELATIONS.items() if key == src]
                if not edges and any(dst == src for _, dst in RELATIONS):
                    continue  # This classifier already appears as a target.
                step = 43
                h = step * max(1, len(edges)) - 9
                name_box(src, src, x, y, h)
                for i, (dst, r) in enumerate(edges):
                    target = f'{src}.{dst}'
                    name_box(target, dst, x+316, y+step*i, step-9)
                    relation(p, src, target, r, ports(1, (step*i+(step-9)/2)/h, 0, .5))
                y += h + 9
            y += 15
    return p


def package_details(subject):
    p = Page(subject, 1100, 750)
    heading(p, subject, 18, 7, 1000)
    for key, x, y, w, extra in SUBJECTS[subject]:
        entity_box(p, key, x, y, w, extra_lines=extra)

    # Ports and bends only where a direct centre-to-centre line obscures the diagram.
    routes = {
        ('ie', 'en'): (ports(.72, 0, .18, 1), None),
        ('te', 'en'): (ports(.43, 0, .81, 1), None),
        ('lu', 'ath'): (ports(.5, 1, .62, 1), [(951, 610), (175, 610)]),
        ('ed', 'ed'): (ports(1, .2, 1, .82), [(855, 85), (855, 157)]),
        ('mr', 'mt'): (ports(.75, 0, .15, 1), None),
        ('sc', 'call'): (ports(1, .19, 0, .43), None),
        ('sc', 'pen'): (ports(1, .70, 0, .38), None),
        ('sc', 'make'): (ports(.90, 1, 0, .5), [(309, 632)]),
    }
    members = {key for key, *_ in SUBJECTS[subject]}
    keys = set(members)
    if subject == 'Adjudication':
        # Show both exclusive targets without repeating their member compartments.
        for key, x, y in [('sc', 55, 370), ('en', 443, 370), ('ms', 746, 370)]:
            klass(p, key, 'entity', ENTITIES[key].name, (), x, y, w=186)
            keys.add(key)
        note(p, '{xor} An amendment corrects a scorecard or revises a decision. A decision targets either an entry '
             '(qualification status, eligibility or entry DSQ) or a match side (forfeit, no-show or match DSQ).',
             32, 483, 818, 61)
    elif subject == 'Match play':
        note(p, 'A match owns its shoot-off. The judge can record arrows before a MatchResult exists. '
             'A numbered shoot-off forfeit does not require arrows.', 25, 530, 930, 52)
    elif subject == 'Ranking and publication':
        note(p, 'RankingRow also records the athletes counted for a team seed (0..3). These need not match a confirmed lineup. '
             'An edition snapshots at most one FinalPlacing per entry.', 25, 480, 810, 56)
    elif subject == 'Access and audit':
        note(p, 'Every business write adds an AuditEntry in the same transaction (BR-00).', 710, 287, 246, 72)
    for (src, dst), r in RELATIONS.items():
        if src in keys and dst in keys and (src in members or dst in members):
            style, points = routes.get((src, dst), ('', None))
            relation(p, src, dst, r, style, points)
    return p


def ownership_detail():
    p = Page('Scorecard ownership detail', 760, 300)
    for key, x, y in [('sc', 45, 105), ('ta', 505, 40), ('ms', 505, 170)]:
        klass(p, key, 'entity', ENTITIES[key].name, (), x, y, w=195)
    for key, port in [('ta', .25), ('ms', .75)]:
        r = RELATIONS['sc', key]
        assoc(p, 'sc', key, r.source_mult, r.target_mult, r.name,
              style=ports(1, port, 0, .5))
    note(p, '{xor} Each Scorecard belongs to exactly one TargetAssignment (qualification) '
         'or one MatchSide (match play), never both.', 45, 232, 655, 50)
    return p


def build():
    return [(OUT / 'context', [system_context()]),
            (OUT / 'entity-classes', [entity_classes(), ownership_detail(), *(package_details(k) for k in SUBJECTS)])]


if __name__ == '__main__':
    import sys
    import drawio_writer
    out = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None
    for stem, pages in build():
        target = out / stem.name if out else stem
        src = drawio_writer.write_drawio(target.with_suffix('.drawio'), pages)
        for i in range(len(pages)):
            suffix = f'-p{i+1}' if len(pages) > 1 else ''
            drawio_writer.export_png(src, i, target.with_name(target.name + suffix + '.png'))
        print(src)
