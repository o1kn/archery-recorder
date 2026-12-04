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
        '14': '/ create card → Not entered', '4c.1': '[team match without confirmed lineup] → Awaiting lineup',
        '14.1': '[two-sided pairing, required lineups and both cards] → Ready',
        '6b.3': '[official bye recorded] advance present side; no cards'}),
    'UC-04': ('ScorecardControl · MatchControl', {
        '5a.2': 'saveDraft: Not entered or Draft → Draft; Returned → Returned with reason retained',
        '8a.4': 'saveDraft retains signature flags and any return reason',
        '10.3': 'valid signed submission → Submitted; first submission moves a Ready match to Scoring'}),
    'UC-05': ('ScorecardControl · MatchControl', {
        '13': '[assigned independent judge, complete evidence] → Verified; both verified → match Ready to finalize',
        '4a.3': 'return(reason) → Returned',
        '4b.4': 'rescoreArrow(value, reason) → Submitted',
        '4c.3': 'hold(reason) → On hold', '4c.8': 'release → Submitted'}),
    'UC-06': ('RankingControl', {
        '9.1': 'after seeding, append DNS, DNF, DSQ and short teams without total, rank or seed',
        '10': 'compute [every required entry has a verified card or an official disposition] → Computed from Open or Needs recompute',
        '2a.1': 'missing entry evidence blocks computation; state unchanged',
        '14': 'certify → Scores official', '15': '[boundary unresolved] → Tie pending',
        '8a.4': 'record adjudicated boundary result and update positions',
        '18': '[no pending boundary shoot-off] → Finalized'}),
    'UC-07': ('MatchControl', {
        '6': 'evaluate [tied at match end] → Shoot-off pending',
        '3a.2': 'decisionRecorded [numbered shoot-off forfeit] → Ready to finalize',
        '3a.6': 'shootOffRecorded [decided under BR-18] → Ready to finalize; unresolved tie stays pending',
        '3b.0': 'decisionRecorded [decision number given] → Ready to finalize',
        '3b.2': 'decisionRecorded [decision number given] → Ready to finalize',
        '10': 'finalize [winner determined] / save official result → Finalized',
        '11': 'medal match: assign a placing only to each eligible side; DSQ has a disposition, not a placing'}),
    'UC-08': ('ScorecardControl · RankingControl · MatchControl · EditionControl', {
        'D9': 'invalidate affected active rankings → NeedsRecompute; previous table is history',
        'D10': 'amendmentApproved → Under amendment (published editions in scope)',
        '14': 'amend(values, report no.) [approved in UC-08] → Verified / new card version; mark affected results',
        '15': 'score correction → NeedsRecompute; previous table is history',
        '16': 'amendmentApproved → Under amendment (published editions in scope)',
        '10.1': 'preview only: identify affected finalized matches; no state changes',
        '16a': 'Finalized, internal: amendmentApproved / mark affected editions; keep the match result'}),
    'UC-09': ('EditionControl', {
        '2': 'Unissued: publishRequest → eligibility check',
        '4.3': '[qualification finalized, contested matches finalized, byes recorded] → Preview',
        '2a.1': 'otherwise list blockers; stay Unissued', '5b.1': 'cancel → final (no publication)',
        '9': 'issue approved snapshot → Published',
        '5a.1': 'previous current edition of the same scope → Superseded'}),
    'UC-10': ('EditionControl (state filter only)', {
        '3': 'read only: Published, Under amendment or Superseded; no state transition'}),
    'UC-11': ('Lineup eligibility', {
        '16': 'confirmed lineup satisfies one side only; UC-03 checks both sides and creates cards'}),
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
        else:
            src, dst, message = args
            key = (dst, src) if (dst, src) in links else (src, dst)
            links.setdefault(key, []).append((src, kind, message, tuple(stack)))
    return guards, links


NODE_W, NODE_H = 200, 46
LABEL_W, COLUMN, FAN = 310, 586, 32


def guard_key(guards):
    """Keep only the local key on each message; the legend carries its parent."""
    captions = [f'G{i}' for i in range(1, len(guards) + 1)]
    legend = {key: (f'within [G{parent}]: ' if parent else '') +
              ('repeat: ' if op == 'loop' else '') + condition
              for key, (op, condition, parent) in zip(captions, guards)}
    return captions, legend


def label_stack(exchanges, left, captions):
    """Lay out editable edge labels above/below their own horizontal link segment."""
    labels = []
    for src, kind, message, guard in exchanges:
        number, body = message.split(': ', 1)
        arrow = '→' if src == left else '←'
        tests = f' [{captions[guard[-1] - 1]}]' if guard else ''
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
    rank.update({'UC-02': {'file': 2},
                 'UC-08': {'imp': 4}, 'UC-11': {'rs': 4, 'mt': 4}}.get(uc, {}))
    # Each connection owns a clear horizontal shelf. Only the short sloping
    # stretches beside the object boxes fan in/out; no text is put on a bend.
    stacks, lanes = {}, {}
    for (a, b), messages in links.items():
        left, right = sorted((a, b), key=rank.get)
        stacks[left, right] = label_stack(messages, left, captions)
        lane = right
        if right in ('ctl', 'imp') and left in ('calc', 'rctl', 'ed'):
            lane = left
        lanes[left, right] = lane
    bounds = {k: [NODE_H/2, NODE_H/2] for k in rank}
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
    y = {actor: 0, 'ui': 0, ctl: 0}
    if uc == 'UC-02':
        y['file'] = -bounds[ctl][0] - 26 - bounds['file'][1]
    leaves = [k for k in rank if rank[k] == hub_rank + 1]
    # A note attached below a leaf needs an unobstructed route to the footer.
    footer_owner = {'UC-03': 'sc', 'UC-10': 'ed', 'UC-11': 'lu'}.get(uc)
    if footer_owner:
        leaves = [k for k in leaves if k != footer_owner] + [footer_owner]
    if uc == 'UC-08':
        leaves = [k for k in leaves if k not in ('rctl', 'ed')] + ['ed', 'imp', 'rctl']
    centers = band(leaves)
    mid = (centers[leaves[0]] + centers[leaves[-1]]) / 2
    y.update({k: v - mid for k, v in centers.items()})
    if uc == 'UC-11':
        centers = band(('rs', 'mt'))
        mid = sum(centers.values()) / 2
        y.update({k: v - mid + y['val'] for k, v in centers.items()})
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
    ctl, coords, bottom, lanes, stacks = communication_layout(uc, parts, links, captions)
    p = Page(uc + ' communication', max(x for x, _ in coords.values()) + NODE_W + 32, 1000)
    add_header(p, f'{uc}  {title}', 'DYNAMIC ANALYSIS   /   COMMUNICATION',
               'Read by sequence number. Arrows point to receivers. The guard key includes enclosing conditions.')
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
        _, h = notes(p, 'Guard key', (f'[{key}]  {condition}' for key, condition in legend.items()), 32, y, 680)
        p.height = max(p.height, y + h)
    if uc in STATE:
        owners, events = STATE[uc]
        # Some scenarios observe/affect an entity without messaging its state
        # controller. Attach that note to the real participant, never a fake one.
        owner = {'UC-03': 'sc', 'UC-08': 'rctl', 'UC-10': 'ed', 'UC-11': 'lu'}.get(uc, ctl)
        cx = coords[owner][0] + NODE_W/2
        width = 670
        x = min(cx - width/2, p.width - width - 32)
        note, h = notes(p, f'Lifecycle conditions  |  {owners}',
                        (f'{n}: {effect}' for n, effect in events.items()), x, y, width)
        if uc != 'UC-08':  # UC-08 lists effects on four participants, keyed to their messages.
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
        ('Event setup and registration', ('UC-01', 'UC-02', 'UC-11')),
        ('Scorecard preparation and review', ('UC-03', 'UC-04', 'UC-05')),
        ('Qualification and match results', ('UC-06', 'UC-07')),
        ('Amendment and publication', ('UC-08', 'UC-09', 'UC-10')),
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
        _, h = notes(p, 'Guard key', (f'[G{i}]  {legend[f"G{i}"]}' for i in sorted(used)), 24, y, 762)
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


