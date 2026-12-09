"""Actor participation in the ten modeled interactions."""
from pathlib import Path
from build_sequences import SEQ
from diagram_lib import Page

ROOT = Path(__file__).resolve().parents[1]


def build():
    actors = {}
    for uid, (_, participants, *_) in SEQ.items():
        aid, role, _ = participants[0]
        actors.setdefault((aid.upper(), role), []).append(uid)
    p = Page('Archery Recorder use cases', 1000, 670)
    p.vertex('Archery Recorder', 210, 32, 545, 600, cid='system', kind='boundary')
    for ((aid, role), ids), x, top, side in zip(sorted(actors.items()), [124,870,870],[85,85,270], ['left','right','right']):
        cx = 255 if side == 'left' else 526
        row_h = 102 if side == 'left' else 91
        caption = 'labelPosition=left;align=right;verticalLabelPosition=middle;verticalAlign=middle;spacingRight=8;' if side == 'left' else ''
        p.vertex(f'{aid} {role}',x,top+(len(ids)-1)*row_h/2-10,46,76,caption,cid=aid,kind='actor')
        for i, uid in enumerate(ids):
            name = f'{uid} {SEQ[uid][0]}'
            p.vertex(name,cx,top+i*row_h,208,62,cid=uid,kind='usecase',parent='system',meta={'name':name})
            p.edge('', 'exitX=1;exitY=0.33;' if side == 'left' else '', source=aid,target=uid,kind='association',
                   meta={'navigable': True})
    return [(ROOT/'diagrams/requirements/use-case',[p])]
