"""Diagram geometry and UML semantics shared by the draw.io generators."""
from html import unescape
import re

FONT = "fontFamily=Segoe UI;"
INK = "#253d38"
ACCENT = "#116958"
ASSOC = "endArrow=none;"
COMPOSE = "startArrow=diamondThin;startFill=1;"
GENERAL = "endArrow=block;endFill=0;"
DEPEND = "endArrow=open;dashed=1;"


def ports(ex, ey, nx, ny):
    return f'exitX={ex};exitY={ey};entryX={nx};entryY={ny};'


def plain(value):
    """Convert the generators' lightweight presentation markup to plain UML text."""
    value = re.sub(r'<(?:br\s*/?|hr\b[^>]*)>', '\n', str(value), flags=re.I)
    return unescape(re.sub(r'</?(?:div|span|i|b|u|font|p)(?:\s[^>]*)?>', '', value, flags=re.I)).replace('\xa0', ' ').strip()


class Page:
    def __init__(self, name, width=1200, height=900):
        self.name, self.width, self.height = name, width, height
        self.items = []
        self._n = 0

    def nid(self, prefix="c"):
        self._n += 1
        return f"{prefix}{self._n}"

    def vertex(self, value, x, y, w, h, style='', cid=None, parent="1", kind=None, meta=None):
        cid = cid or self.nid('v')
        if meta is None and kind in ('node','artifact'):
            header,_,body=plain(value).partition('\n')
            stereo,sep,name=header.removeprefix('«').partition('»')
            meta=dict(name=name.strip() if sep else header,stereotype=stereo if sep else '',body=body)
        elif meta is None and value:
            meta={'text' if kind in ('title','note','text') else 'name':plain(value)}
        self.items.append(dict(id=cid, kind=kind or 'shape', value=value, x=x, y=y, w=w, h=h,
                               parent=parent, style=style, meta=meta or {}))
        return cid

    def edge(self, value, style='', source=None, target=None, sp=None, tp=None, points=None, cid=None,
             labels=(), kind=None, meta=None):
        cid = cid or self.nid('e')
        if meta is None and value:
            meta={'name':plain(value)}
        self.items.append(dict(id=cid, kind=kind or 'line', value=value, source=source, target=target,
                               sp=sp, tp=tp, points=list(points or ()), labels=list(labels), style=style, meta=meta or {}))
        return cid


def sequence(title, participants, rows):
    """Lay out native lifelines, ordered messages and nested combined fragments."""
    spacing, head, top = 216, 180, 40
    index = {key: i for i, (key, _, _) in enumerate(participants)}
    center = lambda key: 32 + index[key] * spacing + head / 2
    p = Page(title, width=64 + len(index) * spacing)
    y, stack, frames, messages, notes = 130, [], [], [], []
    executions, previous = [], None
    created_at = {}
    for code, *args in rows:
        if code in ('m', 'a', 'r', 's', 'c'):
            src, dst, label = args if code != 's' else (args[0], args[0], args[1])
            messages.append((code, src, dst, label, y))
            if code=='c':
                created_at[dst] = y-24  # first message reaches the new participant's header
            if code=='r' and previous and previous[:3]==('m', dst, src):
                executions.append((src,previous[3],y))
            for fr in stack:
                fr['keys'].update((src, dst))
            y += 55 if src == dst else 43
        elif code == 'frag':
            stack.append(dict(operator=args[0], top=y-8, ops=[(args[1], y-8)], keys=set(), depth=len(stack)))
            y += 33
        elif code == 'else':
            stack[-1]['ops'].append((args[0], y-6))
            y += 33
        elif code == 'end':
            fr = stack.pop()
            fr['bottom'] = y-8
            frames.append(fr)
            y += 12
        elif code == 'note':
            notes.append((args[0], args[1], y))
            y += 65
        else:
            raise ValueError(f'{title}: unknown interaction row {code}')
        previous = (code,src,dst,messages[-1][4]) if code=='m' else None
    if stack:
        raise ValueError(f'{title}: unclosed combined fragment')
    p.height = y + 60
    for key, name, stereo in participants:
        start = created_at.get(key,top)
        p.vertex(name, center(key)-head/2, start, head, y+20-start, cid=f'll_{key}', kind='lifeline',
                 meta=dict(name=name, stereotype=stereo, actor=stereo == 'actor'))
    for fr in sorted(frames, key=lambda f: (f['top'], -f['bottom'])):
        keys = fr['keys'] or index.keys()
        left, right = min(map(center, keys))-head/2-12, max(map(center, keys))+head/2+12
        left += 6*fr['depth']; right -= 6*fr['depth']
        p.vertex(fr['operator'], left, fr['top'], right-left, fr['bottom']-fr['top'], kind='fragment',
                 meta=dict(operator=fr['operator'], operands=[guard for guard, _ in fr['ops']],
                           operand_y=[gy for _, gy in fr['ops']]))
    starts, finishes = {}, {}
    for key, begin, end in executions:
        # Do not infer returns across alternate operands or asynchronous signals.
        eid = p.vertex('', head/2-4, begin-created_at.get(key,top), 8, end-begin, parent=f'll_{key}', kind='activation')
        starts[key,begin] = finishes[key,end] = eid
    for code, src, dst, label, ey in messages:
        x = center(src)
        self_call = src == dst
        p.edge(label, source=f'll_{src}', target=f'll_{dst}', sp=(x, ey), tp=(center(dst), ey + 17*self_call),
               points=[(x+32, ey), (x+32, ey+17)] if self_call else (), kind='message',
               meta=dict(type={'m':'sync','a':'async','r':'reply','s':'self','c':'create'}[code],
                         number=label.partition(':')[0].strip(),src_execution=finishes.get((src,ey)),
                         dst_execution=starts.get((dst,ey))))
    for key, text, ey in notes:
        p.vertex(text, center(key)+12, ey-12, 310, 48, kind='note', meta={'text':plain(text)})
    return p


def state(p, sid, name, x, y, w=170, h=58, body=''):
    return p.vertex(name, x,y,w,h,cid=sid,kind='state',meta={'name':name,'body':plain(body)})


def initial(p, sid, x, y):
    return p.vertex('',x,y,22,22,cid=sid,kind='initial')


def final(p, sid, x, y):
    return p.vertex('',x,y,26,26,cid=sid,kind='final')


def trans(p, src, dst, label, points=None, style_extra=''):
    return p.edge(plain(label),style_extra,source=src,target=dst,points=points,kind='transition')


def klass(p, cid, stereo, name, attrs, x, y, w=210, ops=(), fill='#f3f8f5', abstract=False):
    members = []
    for attr in attrs:
        if attr.startswith('&nbsp;') and members:
            members[-1] += ' ' + plain(attr)
        else:
            members.append(plain(attr))
    h = 48 + 14*len(attrs) + (10+14*len(ops) if ops else 0)
    p.vertex(name, x,y,w,h,cid=cid,kind='interface' if stereo == 'interface' else 'class',
             meta=dict(name=name,stereotype=stereo,attrs=members,ops=list(map(plain,ops)),abstract=abstract))
    return h
