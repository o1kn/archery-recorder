"""COMET communication views from the participants, messages and operands in SEQ."""
from collections import Counter
from html import escape
from math import dist
from pathlib import Path
from textwrap import wrap

from build_sequences import SEQ, SLUG, STEP, phases
from diagram_lib import ACCENT, FONT, INK, Page, plain

ROOT = Path(__file__).resolve().parents[1] / 'diagrams'
TEXT = f'text;html=1;whiteSpace=wrap;align=left;verticalAlign=middle;spacing=0;fontColor={INK};{FONT}'
BOX = f'rounded=0;html=1;whiteSpace=wrap;fontSize=13;fontColor={INK};strokeWidth=1;spacing=2;{FONT}'
WIRE = f'html=1;rounded=0;endArrow=none;startArrow=none;fontSize=12;fontStyle=1;fontColor={ACCENT};labelBackgroundColor=#ffffff;{FONT}'
PALETTE = {'actor': '#e9edf5', 'user interaction': '#e8f2ff', 'coordinator': '#dbf1e8',
           'state dependent control': '#dbf1e8', 'entity': '#fff4d8'}

# Join points use the sequence's message identifiers, not fresh interaction steps.
# A transition on an entity-only lifeline is a lifecycle consequence, not a new call.
STATE = {
    'UC-03': ('ScorecardControl · MatchControl', {
        '4.5': 'supplied pairing recorded → Paired',
        '7.1': 'Paired → Bye: advance the entry without scoring',
        '11.1': 'issued scorecard → NotEntered', '12.1': 'Paired match with two cards → Ready',
        '17.1': 'reassign: only the assigned Scorer changes; state and enterer unchanged',
        '27': 'release the round only after reconciling every affected card',
        '29': 'unresolved evidence keeps the round on hold; card state is not overwritten'}),
    'UC-04': ('ScorecardControl · MatchControl', {
        '7.3': 'save draft; returned card retains its return reason',
        '11': 'signed submission → Submitted; first submitted match card moves Ready → Scoring'}),
    'UC-05': ('ScorecardControl · MatchControl', {
        '9.4': 're-entered value: card remains Submitted',
        '13': 'verify → Verified; both match cards verified → ReadyToFinalize',
        '16': 'return → Returned', '19': 'hold → OnHold', '22': 'release → Submitted'}),
    'UC-06': ('RankingControl · ScorecardControl', {
        '4': 'Withdrawn or Disqualified: exclude even verified scores from ranking and seeding',
        '4.2': 'Unverified → Void with the reason; keep Verified cards as evidence',
        '11': 'compute → Provisional Qualification', '21': 'approve current inputs → Official',
        '18': 'unpublished Official: update cutoff places only', '18.1': 'derive /cutoffResolved',
        '22': 'stale inputs block approval'}),
    'UC-07': ('MatchControl · ScorecardControl', {
        '4': 'Bye is read-only',
        '6': 'Ready or Scoring → Finalized directly on confirmed match forfeit',
        '6.2': 'Unverified → Void for either side; keep the reason and all recorded values',
        '7': 'Finalized: winner and Forfeit outcome recorded with the card changes',
        '19': 'ReadyToFinalize → Finalized after score or shoot-off decision'}),
    'UC-08': ('RankingControl · MatchControl', {
        '6': 'preview only: informational flags; no state change',
        '11': 'affected Official Qualification → next Provisional; published Final retained until republished',
        '11.1': 'Finalized match: set review flag; outcome unchanged'}),
    'UC-09': ('Ranking publication', {
        '12': 'publish the Official Final snapshot with its placing basis',
        '12.1': 'freeze the snapshot on the existing Official cutoff-resolved Qualification version'}),
    'UC-10': ('Ranking publication', {
        '4': 'read only: Official versions with a publication time'}),
    'UC-11': ('LiveScoreCoordinator', {
        '6': 'Void removes a qualification card or the entire forfeited match',
        '6.1': 'withdrawal or disqualification also removes a row with a Verified score',
        '6.2': 'match result or forfeit also changes the live match row',
        '6.3': 'a verified-score correction triggers a fresh calculation',
        '9': 'send changed rows and removed row keys, including changes in provisional places'}),
}
STATE = {uc: (owner, dict(sorted(((STEP[uc][key], value) for key, value in events.items()),
                                 key=lambda item: int(item[0]))))
         for uc, (owner, events) in STATE.items()}


def text(p, value, x, y, w, h, size=13, style='', kind='text'):
    return p.vertex(value, x, y, w, h, TEXT + f'fontSize={size};' + style,
                    kind=kind, meta={'text': plain(value)})


def participant(p, key, name, role, x, y, w, h=42):
    caption = escape(name if ':' in name else ':' + name)
    return p.vertex(f'<small>«{role}»</small><br><b><u>{caption}</u></b>', x, y, w, h,
                    BOX + f'fillColor={PALETTE.get(role, "#f0f5f2")};strokeColor=#74978a;', cid=key,
                    kind='object', meta={'name': name, 'stereotype': role, 'actor': role == 'actor'})


def project(rows):
    """Project each message exactly once; retain every enclosing guard and loop."""
    guards, stack, links = [], [], {}
    for kind, *args in rows:
        if kind == 'frag':
            op, condition = args
            guards.append((op, condition, stack[-1] if stack else None))
            stack.append(len(guards))
        elif kind == 'else':
            op, _, parent = guards[stack[-1] - 1]
            guards.append((op, args[0], parent))
            stack[-1] = len(guards)
        elif kind == 'end':
            if not stack:
                raise ValueError('Unexpected end of an interaction fragment')
            stack.pop()
        elif kind != 'note':
            src, dst, message = args
            key = (dst, src) if (dst, src) in links else (src, dst)
            links.setdefault(key, []).append((src, kind, message, tuple(stack)))
    if stack:
        raise ValueError('Unclosed interaction fragment')
    return guards, links


NODE_W, NODE_H = 200, 46
LABEL_W, COLUMN, FAN = 310, 586, 32


def guard_key(guards):
    """Keep only the local key on each message; the legend carries its parent.
    A loop guard takes the UML iteration mark, as in *[G2]."""
    captions = []
    for i, (op, _, parent) in enumerate(guards, 1):
        repeated = op == 'loop' or (parent and captions[parent - 1].startswith('*'))
        captions.append(('*' if repeated else '') + f'[G{i}]')
    legend = {key: (f'within {captions[parent - 1]}: ' if parent else '') +
              {'loop': 'repeat: ', 'break': 'stop if ', 'critical': 'together: '}.get(op, '') + condition
              for key, (op, condition, parent) in zip(captions, guards)}
    return captions, legend


def mode(kind, body, actor):
    """A reply to an actor is display text; a reply already worded as a return keeps its wording."""
    if kind == 'r' and (actor or body.startswith('return')):
        return ''
    return {'m': '', 'r': 'return ', 'a': '«signal» ', 'c': '«create» '}[kind]


def label_stack(exchanges, left, captions, actors=()):
    """Lay out editable edge labels above/below their own horizontal link segment."""
    labels = []
    arrows = {'m': '▶◀', 'a': '▷◁', 'r': '⇢⇠', 'c': '⇢⇠'}
    for src, kind, message, guard in exchanges:
        number, body = message.split(': ', 1)
        arrow = arrows[kind][src != left]
        tests = f' {captions[guard[-1] - 1]}' if guard else ''
        prefix = mode(kind, body, src != left and left in actors)  # actors always sit on the left
        lines = wrap(f'{arrow} {number}{tests}: {prefix}{body}', width=43,
                     break_long_words=False, break_on_hyphens=False)
        label = '<br>'.join(map(escape, lines))
        label = label.replace(arrow + ' ' + number, f'<b>{arrow} {escape(number)}</b>', 1)
        labels.append((number, label, 17 * len(lines) + 3))
    # Dense links use both sides. Keep the sequence order within each block.
    split = len(labels)
    if split >= 5:
        total = sum(h for _, _, h in labels)
        above = 0
        for split, (_, _, h) in enumerate(labels, 1):
            above += h
            if above >= total / 2:
                break
    top = 5 + sum(h for _, _, h in labels[:split])
    bottom = 5 + sum(h for _, _, h in labels[split:])
    y, placed = -top, []
    for i, (number, value, h) in enumerate(labels):
        if i == split:
            y = 5
        placed.append((number, value, y, h))
        y += h
    return placed, top, bottom


def communication_layout(uc, parts, links, captions):
    roles = {k: role for k, _, role in parts}
    ctl = next(k for k, role in roles.items() if role in ('coordinator', 'state dependent control'))
    hub_rank = 2
    rank = {k: {'actor': 0, 'user interaction': 1}.get(role, hub_rank + 1) for k, role in roles.items()}
    rank[ctl] = hub_rank
    actors = [k for k in rank if rank[k] == 0]
    views = [k for k in rank if rank[k] == 1]
    near = {k: set() for k in rank}
    for a, b in links:
        near[a].add(b)
        near[b].add(a)
    leaves = [k for k in rank if rank[k] == hub_rank + 1 and ctl in near[k]]
    # An object reached only through a leaf (a state dependent control's own
    # entity) sits one column further right, stacked beside that leaf.
    parent = {}
    for leaf in leaves:
        for k in near[leaf]:
            if rank[k] == hub_rank + 1 and ctl not in near[k] and k not in parent:
                parent[k] = leaf
    # An entity called by the hub and by a leaf control appears once, one column
    # further right on its own row below that control: the hub's link crosses an
    # empty row and the control's link enters the entity from above.
    shared = {k: leaf for k in leaves if roles[k] == 'entity'
              for leaf in near[k] if leaf in leaves and roles[leaf] != 'entity'}
    for k in (*parent, *shared):
        rank[k] = hub_rank + 2
    # Each connection owns a clear horizontal shelf. Only the short sloping
    # stretches beside the object boxes fan in/out; no text is put on a bend.
    stacks, lanes = {}, {}
    for (a, b), messages in links.items():
        left, right = sorted((a, b), key=rank.get)
        stacks[left, right] = label_stack(messages, left, captions, actors)
        if shared.get(right) == left:
            # The control-to-shared-entity shelf is a slot in the control's stack.
            lanes[left, right] = right + '>'
            rank[right + '>'] = hub_rank + 2
        else:
            # Give each view (two in UC-03) and each actor (two in UC-10) its own shelf.
            lanes[left, right] = left if left in views or (left in actors and len(actors) > 1) else right
    bounds = {k: [12, 12] if k.endswith('>') else [NODE_H/2, NODE_H/2] for k in rank}
    for pair, lane in lanes.items():
        _, above, below = stacks[pair]
        bounds[lane] = [max(bounds[lane][0], above), max(bounds[lane][1], below)]
    def band(keys):
        centers, cursor = {}, 0
        for key in keys:
            top, bottom = bounds[key]
            centers[key] = cursor + top
            cursor += top + bottom + 24
        return centers
    # Stack each leaf's own objects beside it, the slot to a shared entity last.
    owner = {**parent, **{k + '>': leaf for k, leaf in shared.items()}}
    beside = {}
    for leaf in leaves:
        group = [k for k, o in owner.items() if o == leaf]
        if not group:
            continue
        centers = band(group)
        mid = (centers[group[0]] + centers[group[-1]]) / 2
        beside.update({k: v - mid for k, v in centers.items()})
        bounds[leaf] = [max(bounds[leaf][0], *(mid - v + bounds[k][0] for k, v in centers.items())),
                        max(bounds[leaf][1], *(v - mid + bounds[k][1] for k, v in centers.items()))]
    y = {ctl: 0}
    leaves = [k for k in leaves if k not in shared]
    # A note attached below a leaf needs an unobstructed route to the footer.
    footer_owner = {'UC-03': 'sctl', 'UC-09': 'rctl', 'UC-10': 'rt'}.get(uc)
    if footer_owner in leaves:
        leaves = [k for k in leaves if k != footer_owner] + [footer_owner]
    leaves = [row for k in leaves for row in (k, *(s for s, leaf in shared.items() if leaf == k))]
    for keys in (actors, views, leaves):
        centers = band(keys)
        mid = (centers[keys[0]] + centers[keys[-1]]) / 2
        y.update({k: v - mid for k, v in centers.items()})
    y.update({k: y[leaf] + beside[k] for k, leaf in owner.items()})
    dy = 110 - min(y[k] - bounds[k][0] for k in y)
    coords = {k: (32 + rank[k] * COLUMN, yy + dy) for k, yy in y.items()}
    bottom = max(coords[k][1] + bounds[k][1] for k in coords)
    return ctl, coords, bottom, lanes, stacks


def add_header(p, title, kicker, info):
    width = min(1310, p.width - 64)
    text(p, kicker, 32, 12, width, 20, 12, f'fontColor={ACCENT};fontStyle=1;')
    text(p, f'<b>{escape(title)}</b>', 32, 34, width, 34, 23, kind='title')
    text(p, info, 32, 70, width, 26, 13)


def notes(p, heading, lines, x, y, w):
    content = [escape(s) for line in lines for s in wrap(line, width=int((w - 36) / 7),
                                                         break_long_words=False, break_on_hyphens=False)]
    h = 38 + 18 * len(content)
    value = '<b>' + escape(heading) + '</b><br>' + '<br>'.join(content)
    cid = p.vertex(value, x, y, w, h, 'fontSize=13;spacingLeft=10;spacingTop=6;whiteSpace=nowrap;',
                   kind='note', meta={'text': plain(value)})
    return cid, h


def communication(uc, title, parts, rows, span=None):
    guards, links = project(rows)
    captions, legend = guard_key(guards)
    info = '▶ synchronous call, ▷ signal, ⇢ reply or «create». The guard key includes enclosing conditions.'
    if span:
        first, last = span
        links = {pair: selected for pair, exchanges in links.items()
                 if (selected := [e for e in exchanges if first <= int(e[2].split(':', 1)[0]) <= last])}
        active = {key for pair in links for key in pair}
        parts = [part for part in parts if part[0] in active]
        used = {i for group in links.values() for *_, stack in group for i in stack}
        legend = {captions[i - 1]: legend[captions[i - 1]] for i in sorted(used)}
        info = f'Messages {first}–{last}. ' + info
    ctl, coords, bottom, lanes, stacks = communication_layout(uc, parts, links, captions)
    p = Page(title if span else uc + ' communication', max(x for x, _ in coords.values()) + NODE_W + 32, 1000)
    loops = [caption for caption in legend if caption.startswith('*')]
    if loops:
        info += f' An asterisk, as in {loops[0]}, marks a repeated message.'
    for row in rows:
        if row[0] == 'note':
            info += ' ' + escape(row[2])
    add_header(p, f'{uc}  {title}', 'DYNAMIC ANALYSIS   /   COMMUNICATION', info)
    for k, name, role in parts:
        x, y = coords[k]
        participant(p, k, name, role, x, y - NODE_H / 2, NODE_W, NODE_H)
    outgoing = Counter(left for left, _ in lanes)
    incoming = Counter(right for (_, right), lane in lanes.items() if not lane.endswith('>'))
    for (left, right), lane in lanes.items():
        lx, ly = coords[left]
        rx, ry = coords[right]
        sy = coords[lane][1]
        start = (lx + NODE_W, ly)
        shelf_l = (start[0] + (FAN if ly != sy or outgoing[left] > 1 else 0), sy)
        if lane.endswith('>'):  # a shared entity is entered from above
            shelf_r, end, entry = (rx + NODE_W / 2, sy), (rx + NODE_W / 2, ry - NODE_H / 2), 'entryX=0.5;entryY=0;'
        else:
            shelf_r, end, entry = (rx - (FAN if ry != sy or incoming[right] > 1 else 0), sy), (rx, ry), 'entryX=0;entryY=0.5;'
        before, shelf, after = dist(start, shelf_l), dist(shelf_l, shelf_r), dist(shelf_r, end)
        position = 2 * (before + shelf / 2) / (before + shelf + after) - 1
        labels = [(num, value, position, -LABEL_W / 2, y, LABEL_W, h)
                  for num, value, y, h in stacks[left, right][0]]
        p.edge('', WIRE + 'edgeStyle=none;strokeColor=#69877d;exitX=1;exitY=0.5;exitPerimeter=0;'
               f'{entry}entryPerimeter=0;', source=left, target=right,
               points=([shelf_l] if before else []) + ([shelf_r] if after else []),
               kind='link', meta={'edge_labels': labels})
    y = bottom + 36
    p.height = y
    if legend:
        _, h = notes(p, 'Guard key', (f'{key}  {condition}' for key, condition in legend.items()), 32, y, 680)
        p.height = max(p.height, y + h)
    owners, events = STATE.get(uc, ('', {}))
    if span:
        events = {n: effect for n, effect in events.items() if first <= int(n) <= last}
    if events:
        # Some scenarios observe/affect an entity without messaging its state
        # controller. Attach that note to the real participant, never a fake one.
        owner = {'UC-03': 'sctl', 'UC-08': 'rctl', 'UC-09': 'rt', 'UC-10': 'rt'}.get(uc, ctl)
        cx = coords[owner][0] + NODE_W/2
        width = 670
        x = min(cx - width/2, p.width - width - 32)
        note, h = notes(p, f'Lifecycle conditions  |  {owners}',
                        (f'{n}: {effect}' for n, effect in events.items()), x, y, width)
        if uc not in ('UC-03', 'UC-08'):  # These notes apply to both state controllers.
            p.edge('', f'exitX=.5;exitY=1;exitPerimeter=0;entryX={(cx-x)/width};entryY=0;entryPerimeter=0;',
                   source=owner, target=note, kind='anchor')
        p.height = max(p.height, y + h)
    p.height += 24
    return p



def integrated():
    """One editable graph and its message key, in the same diagram."""
    from build_integrated import integrated_page
    return [integrated_page()]


def communication_pages(uc, title, parts, rows):
    if uc != 'UC-04':
        return [communication(uc, title, parts, rows)]
    return [communication(uc, heading, parts, rows, (first, last))
            for heading, first, last in phases(uc)]


def build():
    pages = [(ROOT / 'analysis' / 'communication' / f'{uc}-{SLUG[uc]}', communication_pages(uc, title, parts, rows))
             for uc, (title, parts, rows) in SEQ.items()]
    pages.append((ROOT / 'design' / 'integrated-communication', integrated()))
    return pages


