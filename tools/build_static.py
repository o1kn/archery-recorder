"""Static analysis (brief 7.a.1 and 7.a.2): system context and entity classes."""
from pathlib import Path
from domain_model import ENTITIES, RELATIONS
from diagram_lib import Page, klass, ports

OUT = Path(__file__).resolve().parents[1] / 'diagrams/analysis'


def link(p, kind, src, dst, src_mult, dst_mult, name='', src_role='', dst_role='', points=None, style=''):
    """One association. Its name reads from src to dst; ends carry UML multiplicities and roles."""
    return p.edge(name, style, source=src, target=dst, points=points, kind=kind,
                  meta=dict(name=name, src_mult=src_mult, dst_mult=dst_mult, src_role=src_role, dst_role=dst_role))


def system_context():
    p = Page('Software system context diagram', 1000, 760)
    klass(p, 'sys', 'software system', 'ArcheryRecorder', [], 600, 330, w=300)
    users = [
        ('ResultsManager', 60, 'Configures events; uploads entries; publishes and downloads results'),
        ('Scorer', 250, 'Enters assigned scorecards'),
        ('Judge', 440, 'Verifies cards; finalizes qualification rankings and matches; approves corrections'),
        ('Viewer', 630, 'Follows live scores, also on a venue screen; views published results'),
    ]
    for name, y, verb in users:
        klass(p, name, 'external user', name, [], 40, y, w=230)
        link(p, 'association', name, 'sys', '1..*', '1', verb)
    return p


def entity_classes():
    p = Page('Entity class diagram', 1600, 1391)
    boxes = {
        'Tournament': (468, 24, 230), 'Event': (468, 215, 230), 'Round': (925, 208, 220),
        'Ranking': (40, 215, 230), 'RankingEntry': (40, 434, 250), 'Entry': (468, 450, 230),
        'Match': (875, 450, 320), 'Scorecard': (850, 705, 370), 'Athlete': (468, 705, 230),
        'MemberAssociation': (468, 905, 230), 'User': (1360, 793, 210),
        'End': (925, 1084, 220), 'Arrow': (925, 1249, 220), 'Correction': (1360, 1249, 210),
    }
    centres = {}
    for name, (x, y, width) in boxes.items():
        h = klass(p, name, 'entity', name, ENTITIES[name].attributes, x, y, w=width)
        centres[name] = x + width / 2, y + h / 2

    routes = {
        'uses qualification source': (ports(.24, 0, .78, 0), [(95, 145), (219, 145)]),
        'is contested by': (ports(0, .24, 1, .24), ()),
        'is won by': (ports(0, .77, 1, .77), ()),
        'verifies': (ports(0, .80, 1, .58), ()),
        'is assigned': (ports(0, .20, 1, .40), ()),
        'enters': (ports(0, .50, 1, .49), ()),
        'records': (ports(.18, 0, .86, 1), [(916.6, 595), (665.8, 595)]),
        'is shot in': (ports(1, .16, 1, .5), [(1280, 753), (1280, 267)]),
        # Below MemberAssociation and left of the {xor} constraint, so it crosses no other link.
        'counts': (ports(.5, 1, 14 / 370, 1), [(165, 1045), (864, 1045)]),
        'records cutoff shoot-off': (ports(.1, 1, 0, .5), [(65, 1136)]),
    }
    for r in RELATIONS:
        sx, sy = centres[r.source]
        tx, ty = centres[r.target]
        dx, dy = tx - sx, ty - sy
        # Read horizontally for a mainly horizontal link; read down as forward on a vertical link.
        forward = r.source == r.target or (dx if abs(dx) >= abs(dy) else dy) > 0
        label = f'{r.name} ▶' if forward else f'◀ {r.name}'
        style, points = routes.get(r.name, ('', ()))
        link(p, r.kind, r.source, r.target, r.source_mult, r.target_mult, label, style=style, points=points)
    # An end belongs to one scorecard or to one ranking row, never both.
    p.edge('{xor}', 'dashed=1;endArrow=none;labelBackgroundColor=#ffffff;', sp=(1035, 1029), tp=(880, 1136),
           points=[(880, 1029)], kind='line')
    return p


def build():
    return [(OUT / 'context', [system_context()]), (OUT / 'entity-classes', [entity_classes()])]


if __name__ == '__main__':
    import sys
    import drawio_writer
    out = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None
    for stem, pages in build():
        target = out / stem.name if out else stem
        src = drawio_writer.write_drawio(target.with_suffix('.drawio'), pages)
        drawio_writer.export_png(src, 0, target.with_suffix('.png'))
        print(src)
