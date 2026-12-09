"""Actor participation in the eleven modeled interactions."""
from pathlib import Path
from build_sequences import SEQ
from diagram_lib import Page

ROOT = Path(__file__).resolve().parents[1]


def build():
    actors = {}
    for uid, (_, participants, *_) in SEQ.items():
        aid, role, _ = participants[0]
        actors.setdefault((aid.upper(), role), []).append(uid)
    p = Page('Archery Recorder use cases', 1000, 730)
    p.vertex('Archery Recorder', 210, 32, 545, 665, cid='system', kind='boundary')
    # A4 also views published versions (UC-10); its use case continues the left column under A1's.
    layout = {'A1': (124, 85, 'left'), 'A2': (870, 85, 'right'), 'A3': (870, 270, 'right'), 'A4': (124, 595, 'left')}
    for (aid, role), ids in sorted(actors.items()):
        x, top, side = layout[aid]
        cx = 255 if side == 'left' else 526
        row_h = 102 if side == 'left' else 91
        caption = 'labelPosition=left;align=right;verticalLabelPosition=middle;verticalAlign=middle;spacingRight=8;' if side == 'left' else ''
        actor_y = top - 61 if aid == 'A4' else top+(len(ids)-1)*row_h/2-10
        p.vertex(f'{aid} {role}',x,actor_y,46,76,caption,cid=aid,kind='actor')
        for i, uid in enumerate(ids):
            name = f'{uid} {SEQ[uid][0]}'
            p.vertex(name,cx,top+i*row_h,208,62,cid=uid,kind='usecase',parent='system',meta={'name':name})
            p.edge('', 'exitX=1;exitY=0.33;' if side == 'left' else '', source=aid,target=uid,kind='association',
                   meta={'navigable': True})
    p.edge('', 'exitX=1;exitY=0.33;', source='A4', target='UC-10', kind='association', meta={'navigable': True})
    return [(ROOT/'diagrams/requirements/use-case',[p])]
