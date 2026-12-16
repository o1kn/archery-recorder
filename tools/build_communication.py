"""COMET communication views from the participants, messages and operands in SEQ."""
from collections import Counter, defaultdict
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
        '17.1': 'reassign: only the assigned Scorer changes; state and enterer unchanged'}),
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
        '6': 'Ready or Scoring → ReadyToFinalize on confirmed match forfeit',
        '6.2': 'Unverified → Void for either side; keep the reason and all recorded values',
        '7': 'ReadyToFinalize → Finalized with the confirmed winner and the card changes',
        '19': 'ReadyToFinalize → Finalized after score or shoot-off decision'}),
    'UC-08': ('RankingControl · MatchControl', {
        '6': 'preview only: informational flags; no state change',
        '11': 'affected Official Qualification → next Provisional; published Final retained until republished',
        '11.1': 'Finalized match: set review flag; outcome unchanged'}),
    'UC-09': ('Ranking publication', {
        '12': 'publish the Official Final snapshot with its placing basis',
        '12.1': 'freeze the snapshot on the existing Official cutoff-resolved Qualification version'}),
    'UC-10': ('Ranking publication', {
        '3': 'read only: Official versions with a publication time'}),
    'UC-11': ('LiveScoreCoordinator', {
        '6': 'Void removes a qualification card or the entire forfeited match',
        '6.1': 'withdrawal or disqualification also removes a row with a Verified score',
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
            stack.pop()
        elif kind != 'note':
            src, dst, message = args
            key = (dst, src) if (dst, src) in links else (src, dst)
            links.setdefault(key, []).append((src, kind, message, tuple(stack)))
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


def label_stack(exchanges, left, captions):
    """Lay out editable edge labels above/below their own horizontal link segment."""
    labels = []
    for src, kind, message, guard in exchanges:
        number, body = message.split(': ', 1)
        arrow = '→' if src == left else '←'
        tests = f' {captions[guard[-1] - 1]}' if guard else ''
        mode = {'m': '', 'r': 'return ', 'a': '«signal» ', 'c': '«create» '}[kind]
        lines = wrap(f'{arrow} {number}{tests}: {mode}{body}', width=43,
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
    actor = parts[0][0]
    ctl = next(k for k, _, role in parts if role in ('coordinator', 'state dependent control'))
    hub_rank = 2
    rank = {k: hub_rank + 1 for k, _, _ in parts}
    rank.update({actor: 0, 'ui': 1, ctl: hub_rank})
    # An object reached only through a leaf (a state dependent control's own
    # entity) sits one column further right, level with that leaf.
    near = {k: set() for k in rank}
    for a, b in links:
        near[a].add(b)
        near[b].add(a)
    parent = {}
    for leaf in [k for k in rank if rank[k] == hub_rank + 1 and ctl in near[k]]:
        for k in near[leaf]:
            if rank[k] == hub_rank + 1 and ctl not in near[k] and k not in parent:
                parent[k] = leaf
    for k, leaf in parent.items():
        rank[k] = hub_rank + 2
    # Each connection owns a clear horizontal shelf. Only the short sloping
    # stretches beside the object boxes fan in/out; no text is put on a bend.
    stacks, lanes = {}, {}
    for (a, b), messages in links.items():
        left, right = sorted((a, b), key=rank.get)
        stacks[left, right] = label_stack(messages, left, captions)
        lanes[left, right] = right
    bounds = {k: [NODE_H/2, NODE_H/2] for k in rank}
    for pair, lane in lanes.items():
        _, above, below = stacks[pair]
        bounds[lane] = [max(bounds[lane][0], above), max(bounds[lane][1], below)]
    for k, leaf in parent.items():
        bounds[leaf] = [max(bounds[leaf][0], bounds[k][0]), max(bounds[leaf][1], bounds[k][1])]
    def band(keys):
        centers, cursor = {}, 0
        for key in keys:
            top, bottom = bounds[key]
            centers[key] = cursor + top
            cursor += top + bottom + 24
        return centers
    y = {actor: 0, 'ui': 0, ctl: 0}
    leaves = [k for k in rank if rank[k] == hub_rank + 1]
    # A note attached below a leaf needs an unobstructed route to the footer.
    footer_owner = {'UC-03': 'sctl', 'UC-09': 'rt', 'UC-10': 'rt'}.get(uc)
    if footer_owner in leaves:
        leaves = [k for k in leaves if k != footer_owner] + [footer_owner]
    centers = band(leaves)
    mid = (centers[leaves[0]] + centers[leaves[-1]]) / 2
    y.update({k: v - mid for k, v in centers.items()})
    y.update({k: y[leaf] for k, leaf in parent.items()})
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


def communication(uc, title, parts, rows):
    guards, links = project(rows)
    captions, legend = guard_key(guards)
    info = 'Follow the numbered arrows to their receivers. The guard key includes enclosing conditions.'
    # The result control reads Scorecard directly, but only ScorecardControl may void it.
    # Repeat the entity on that branch to avoid a same-column link through the two labels.
    if ('ctl', 'sc') in links and ('sctl', 'sc') in links:
        parts = [*parts, ('sc.sctl', 'Scorecard', 'entity')]
        links['sctl', 'sc.sctl'] = links.pop(('sctl', 'sc'))
        info += ' Both Scorecard boxes refer to the same participant.'
    ctl, coords, bottom, lanes, stacks = communication_layout(uc, parts, links, captions)
    p = Page(uc + ' communication', max(x for x, _ in coords.values()) + NODE_W + 32, 1000)
    loops = [caption for caption in captions if caption.startswith('*')]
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
    incoming = Counter(right for _, right in lanes)
    for (left, right), lane in lanes.items():
        lx, ly = coords[left]
        rx, ry = coords[right]
        sy = coords[lane][1]
        start, end = (lx + NODE_W, ly), (rx, ry)
        shelf_l = (start[0] + (FAN if ly != sy or outgoing[left] > 1 else 0), sy)
        shelf_r = (rx - (FAN if ry != sy or incoming[right] > 1 else 0), sy)
        before, shelf, after = dist(start, shelf_l), dist(shelf_l, shelf_r), dist(shelf_r, end)
        position = 2 * (before + shelf / 2) / (before + shelf + after) - 1
        labels = [(num, value, position, -LABEL_W / 2, y, LABEL_W, h)
                  for num, value, y, h in stacks[left, right][0]]
        p.edge('', WIRE + 'edgeStyle=none;strokeColor=#69877d;exitX=1;exitY=0.5;exitPerimeter=0;'
               'entryX=0;entryY=0.5;entryPerimeter=0;', source=left, target=right,
               points=([shelf_l] if before else []) + ([shelf_r] if after else []),
               kind='link', meta={'edge_labels': labels})
    y = bottom + 36
    p.height = y
    if legend:
        _, h = notes(p, 'Guard key', (f'{key}  {condition}' for key, condition in legend.items()), 32, y, 680)
        p.height = max(p.height, y + h)
    if uc in STATE:
        owners, events = STATE[uc]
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



def subsystem(role):
    if role == 'actor':
        return 'External actor'
    if role == 'user interaction':
        return 'Browser view'
    if role in ('input file boundary', 'output file boundary'):
        return 'File exchange'
    return 'Data store' if role == 'entity' else 'Application service'


def integrated():
    groups = (
        ('Event setup and registration', ('UC-01', 'UC-02')),
        ('Scorecard preparation and review', ('UC-03', 'UC-04', 'UC-05')),
        ('Qualification and match results', ('UC-06', 'UC-07')),
        ('Correction and publication', ('UC-08', 'UC-09', 'UC-10')),
        ('Live display', ('UC-11',)),
    )
    inventory = {}
    roles = {}
    subsystem_links = defaultdict(set)
    for uc, (_, parts, rows) in SEQ.items():
        names = {k: name for k, name, _ in parts}
        roles.update((names[k], role) for k, _, role in parts)
        pairs = {tuple(sorted((names[a], names[b]))) for a, b in project(rows)[1]}
        inventory[uc] = pairs
        for a, b in pairs:
            subsystem_links[tuple(sorted((subsystem(roles[a]), subsystem(roles[b]))))].add(uc)

    p = Page('Subsystem links', 1000, 150 + len(subsystem_links) * 64)
    add_header(p, 'Integrated communication: subsystem links', 'PRELIMINARY ARCHITECTURE   /   OVERVIEW',
               'Each link lists the use cases that use it. Service-to-service links run inside the application.')
    for i, ((a, b), ucs) in enumerate(sorted(subsystem_links.items())):
        y = 110 + i * 64
        for j, (name, x) in enumerate(((a, 32), (b, 768))):
            p.vertex(f'<b>{name}</b>', x, y, 200, 48, BOX + 'fillColor=#e8f2ee;',
                     cid=f's{i}.{j}', kind='object', meta={'name': name})
        labels = [('ucs', ', '.join(sorted(ucs)), 0, -260, -22, 520, 20)]
        p.edge('', WIRE + 'exitX=1;exitY=.5;entryX=0;entryY=.5;', source=f's{i}.0', target=f's{i}.1',
               kind='link', meta={'usecases': sorted(ucs), 'edge_labels': labels})
    pages = [p]
    for title, ucs in groups:
        page = Page(title, 32 + 454 * len(ucs), 400)
        add_header(page, title, 'INTEGRATED COMMUNICATION   /   PARTICIPANT LINKS',
                   'Each column shows all links for one use case. Repeated names denote the same participant.')
        for col, uc in enumerate(ucs):
            x, y = 30 + col * 454, 114
            text(page, f'<b>{uc} · {SEQ[uc][0]}</b>', x, y, 420, 36, 16)
            y += 44
            # Each local fan shares one hub. Remove drawn pairs before starting the next fan.
            remaining = set(inventory[uc])
            while remaining:
                degree = Counter(name for pair in remaining for name in pair)
                hub = min(degree, key=lambda n: (roles[n] != 'actor', -degree[n], n))
                neighbors = sorted(b if a == hub else a for a, b in remaining if hub in (a, b))
                h, pitch = 44, 53
                center = y + (len(neighbors) - 1) * pitch / 2
                src = participant(page, page.nid(), hub, roles[hub], x, center, 178, h)
                for k, peer in enumerate(neighbors):
                    dst = participant(page, page.nid(), peer, roles[peer], x + 246, y + k * pitch, 178, h)
                    page.edge('', WIRE + 'edgeStyle=none;exitX=1;exitY=.5;entryX=0;entryY=.5;',
                              source=src, target=dst, kind='link', meta={'usecases': [uc]})
                    remaining.remove(tuple(sorted((hub, peer))))
                y += len(neighbors) * pitch + 20
            page.height = max(page.height, y + 12)
        pages.append(page)
    return pages


def communication_pages(uc, title, parts, rows):
    if uc != 'UC-04':
        return [communication(uc, title, parts, rows)]
    guards, links = project(rows)
    captions, legend = guard_key(guards)
    actors = {key: (name, role) for key, name, role in parts}
    pages = []
    for heading, first, last in phases(uc):
        p = Page(heading, 810, 100)
        text(p, f'<b>{uc} · {heading}</b>', 24, 12, 760, 36, 23, kind='title')
        text(p, f'Follow messages {first}–{last} in order. Repeated boxes identify the same participant.',
             24, 50, 760, 38)
        used, ids, y = set(), set(), 95
        for (left, right), exchanges in links.items():
            group = []
            for exchange in exchanges:
                _, _, msg, stack = exchange
                number = msg.split(':', 1)[0]
                if first <= int(number) <= last:
                    group.append(exchange)
                    used.update(stack)
                    ids.add(number)
            if not group:
                continue
            placed, top, bottom = label_stack(group, left, captions)
            center = y + max(25, top)
            pair = []
            for key, x in [(left, 24), (right, 612)]:
                pair.append(participant(p, f'{key}.{left}.{right}', *actors[key], x, center-23, 174, 46))
            labels = [(num, value, 0, -LABEL_W/2, dy, LABEL_W, h) for num, value, dy, h in placed]
            p.edge('', WIRE + 'edgeStyle=none;exitX=1;exitY=.5;entryX=0;entryY=.5;',
                   source=pair[0], target=pair[1], kind='link', meta={'edge_labels': labels})
            y = center + max(25, bottom) + 24
        _, h = notes(p, 'Guard key', (f'{captions[i - 1]}  {legend[captions[i - 1]]}' for i in sorted(used)), 24, y, 762)
        y += h + 15
        owner, events = STATE[uc]
        effects = [f'{n}: {effect}' for n, effect in events.items() if n in ids]
        if effects:
            _, h = notes(p, f'Lifecycle conditions | {owner}', effects, 24, y, 762)
            y += h + 15
        p.height = y
        pages.append(p)
    return pages


def build():
    pages = [(ROOT / 'analysis' / 'communication' / f'{uc}-{SLUG[uc]}', communication_pages(uc, title, parts, rows))
             for uc, (title, parts, rows) in SEQ.items()]
    pages.append((ROOT / 'design' / 'integrated-communication', integrated()))
    return pages


