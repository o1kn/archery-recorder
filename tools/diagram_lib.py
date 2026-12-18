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


def wrap(text, width):
    """Break a message label into lines that fit one lifeline gap (about 5.5 px per character at 10 pt)."""
    limit, lines = max(12, int(width / 5.5)), []
    for word in text.split(' '):
        if lines and len(lines[-1]) + 1 + len(word) <= limit:
            lines[-1] += ' ' + word
        else:
            lines.append(word)
    return lines


def sequence(title, participants, rows):
    """Lay out native lifelines, ordered messages, execution occurrences and nested combined fragments."""
    spacing, head, top, bar, nest = 216, 180, 40, 8, 5
    nesting = depth = 0
    for code, *_ in rows:
        depth += (code == 'frag') - (code == 'end')
        nesting = max(nesting, depth)
    # Outer frames sit further out than inner ones; every frame clears the 180 px heads.
    margin = lambda level: head / 2 + 12 + 6 * (nesting - 1 - level)
    index = {key: i for i, (key, _, _) in enumerate(participants)}
    center = lambda key: 32 + 6 * nesting + index[key] * spacing + head / 2
    p = Page(title, width=64 + 12 * nesting + len(index) * spacing)
    y, stack, frames, messages, notes = 130, [], [], [], []
    created_at, acts, open_ = {}, [], {key: [] for key in index}

    def close(act, at):
        """End an execution and everything it started; a caller's bar covers its callees."""
        for child in [a for a in acts if a['parent'] is act and a['end'] is None]:
            close(child, at)
        act['end'] = at if at is not None else max(act['last'], act['begin'] + 16)
        open_[act['key']][:] = [a for a in open_[act['key']] if a is not act]
        if act['parent']:
            act['parent']['last'] = max(act['parent']['last'], act['end'])

    def acting(key, at):
        """A lifeline that acts again has had control back from calls it left without a reply."""
        mine = open_[key][-1]['begin'] if open_[key] else -1
        for act in [a for a in acts if a['caller'] == key and a['end'] is None and a['begin'] >= mine]:
            if act['end'] is None:
                close(act, None)
        for act in open_[key]:
            act['last'] = max(act['last'], at)

    for code, *args in rows:
        if code in ('m', 'a', 'r', 's', 'c'):
            src, dst, label = args if code != 's' else (args[0], args[0], args[1])
            gap = abs(index[src] - index[dst])
            available = spacing - 24 - (32 if src == dst else 0)
            if code == 'c' and gap == 1:
                available -= head / 2
            lines = wrap(label, available)
            y += 13 * (len(lines) - 1)
            messages.append((code, src, dst, '<br>'.join(lines), y))
            if code=='c':
                created_at[dst] = y-24  # first message reaches the new participant's header
            acting(src, y + 17 * (code == 's'))
            if code == 'r':
                callee = next((a for a in reversed(open_[src]) if a['caller'] == dst), None)
                if callee:
                    for act in [a for a in open_[src] if a['begin'] >= callee['begin']][::-1]:
                        close(act, y)
            if src != dst:
                for act in open_[dst]:
                    act['last'] = max(act['last'], y)
            if code == 'm':
                act = dict(key=dst, caller=src, parent=open_[src][-1] if open_[src] else None,
                           begin=y, last=y, end=None, depth=len(open_[dst]))
                acts.append(act)
                open_[dst].append(act)
            for fr in stack:
                fr['keys'].update((src, dst))
            y += 55 if src == dst else 43
        elif code == 'frag':
            guard = wrap(args[1], spacing - 32)
            stack.append(dict(operator=args[0], top=y-8, ops=[(guard, y-8)], keys=set(), depth=len(stack),
                              running=[a for key in index for a in open_[key]]))
            y += 33 + 13 * (len(guard) - 1)
        elif code == 'else':
            # Each operand starts from the executions that were running when the fragment began.
            fr = stack[-1]
            running = {id(a) for a in fr['running']}
            for act in [a for a in acts if a['end'] is None and id(a) not in running][::-1]:
                if act['end'] is None:
                    close(act, None)
            for act in fr['running']:
                if act['end'] is not None:
                    act['last'], act['end'] = act['end'], None
                    open_[act['key']].append(act)
            for key in index:
                open_[key].sort(key=lambda a: a['begin'])
            guard = wrap(args[0], spacing - 32)
            fr['ops'].append((guard, y-6))
            y += 33 + 13 * (len(guard) - 1)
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
    if stack:
        raise ValueError(f'{title}: unclosed combined fragment')
    for act in [a for a in acts if a['end'] is None][::-1]:
        if act['end'] is None:
            close(act, None)
    p.height = y + 60
    for key, name, stereo in participants:
        start = created_at.get(key,top)
        p.vertex(name, center(key)-head/2, start, head, y+20-start, cid=f'll_{key}', kind='lifeline',
                 meta=dict(name=name, stereotype=stereo, actor=stereo == 'actor'))
    for fr in sorted(frames, key=lambda f: (f['top'], -f['bottom'])):
        keys = fr['keys'] or index.keys()
        left = min(map(center, keys)) - margin(fr['depth'])
        right = max(map(center, keys)) + margin(fr['depth'])
        p.vertex(fr['operator'], left, fr['top'], right-left, fr['bottom']-fr['top'], kind='fragment',
                 meta=dict(operator=fr['operator'], guard_x=min(map(center, keys)) + 14,
                           operands=['\n'.join(guard) for guard, _ in fr['ops']],
                           operand_y=[gy for _, gy in fr['ops']]))
    for act in acts:
        act['id'] = p.vertex('', head/2 - bar/2 + nest*act['depth'], act['begin']-created_at.get(act['key'],top),
                             bar, act['end']-act['begin'], parent=f'll_{act["key"]}', kind='activation')

    def execution(key, at, starting):
        """Innermost execution of a lifeline at a time; a new call attaches to the bar it starts."""
        live = [a for a in acts if a['key'] == key and a['begin'] <= at <= a['end']]
        if starting:
            live = [a for a in live if a['begin'] == at] or live
        return max(live, key=lambda a: (a['depth'], a['begin']), default=None)

    for code, src, dst, label, ey in messages:
        x = center(src)
        self_call = src == dst
        meta = dict(type={'m':'sync','a':'async','r':'reply','s':'self','c':'create'}[code],
                    number=label.partition(':')[0].strip())
        # Centre labels in a gap, not on the intermediate lifeline of an even span.
        span = index[dst] - index[src]
        if abs(span) > 1:
            meta['label_dx'] = (1 if span > 0 else -1) * (
                (head / 4 if code == 'c' else 0) - (spacing / 2 if span % 2 == 0 else 0))
        out = execution(src, ey, False)
        into = None if code == 'c' else execution(dst, ey + 17*self_call, code == 'm')
        if code == 'm' and into is out:
            into = None  # a call never re-enters the bar it leaves
        for end, act, at in (('exit', out, ey), ('entry', into, ey + 17*self_call)):
            if act:
                meta[('src' if end == 'exit' else 'dst') + '_execution'] = act['id']
                meta[end + '_fraction'] = round((at - act['begin']) / (act['end'] - act['begin']), 4)
        p.edge(label, source=f'll_{src}', target=f'll_{dst}', sp=(x, ey), tp=(center(dst), ey + 17*self_call),
               points=[(x+32, ey), (x+32, ey+17)] if self_call else (), kind='message', meta=meta)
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
