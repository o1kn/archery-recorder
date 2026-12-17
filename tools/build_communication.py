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
        '11': 'signed submission → Submitted', '11.1': 'first submitted card of the match → Ready → Scoring'}),
    'UC-05': ('ScorecardControl · MatchControl', {
        '9.4': 're-entered value: card remains Submitted',
        '13': 'verify → Verified', '13.1': 'both match cards verified → Scoring → ReadyToFinalize',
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


def guard_captions(guards):
    """UML guard on each message: its own condition in brackets; a loop, or a message inside one,
    takes the iteration mark, as in *[each card]."""
    captions = []
    for op, condition, parent in guards:
        repeated = op == 'loop' or (parent and captions[parent - 1].startswith('*'))
        captions.append(('*' if repeated else '') + f'[{condition}]')
    return captions


def label_stack(exchanges, left, captions):
    """Lay out editable edge labels above/below their own horizontal link segment."""
    labels = []
    for src, kind, message, guard in exchanges:
        number, body = message.split(': ', 1)
        forward = src == left
        tests = f' {captions[guard[-1] - 1]}' if guard else ''
        mode = {'m': '', 'r': 'return ', 'a': '«signal» ', 'c': '«create» '}[kind]
        lines = wrap(f'{number}{tests}: {mode}{body}', width=43,
                     break_long_words=False, break_on_hyphens=False)
        label = '<br>'.join(map(escape, lines))
        label = label.replace(number, f'<b>{escape(number)}</b>', 1)
        labels.append((number, label, 17 * len(lines) + 3, forward))
    # Dense links use both sides. Keep the sequence order within each block.
    split = len(labels)
    if split >= 5:
        total = sum(h for _, _, h, _ in labels)
        above = 0
        for split, (_, _, h, _) in enumerate(labels, 1):
            above += h
            if above >= total / 2:
                break
    top = 5 + sum(h for _, _, h, _ in labels[:split])
    bottom = 5 + sum(h for _, _, h, _ in labels[split:])
    y, placed = -top, []
    for i, (number, value, h, forward) in enumerate(labels):
        if i == split:
            y = 5
        placed.append((number, value, y, h, forward))
        y += h
    return placed, top, bottom


def message_labels(p, placed, position, cx, sy, left, right):
    """Edge labels for one link plus a UML message arrow beside each message, pointing to its receiver."""
    labels = []
    for num, value, dy, h, forward in placed:
        labels.append((num, value, position, -LABEL_W / 2 + 14, dy, LABEL_W - 14, h))
        x0, y0 = cx - LABEL_W / 2 - 18, sy + dy + 10
        ends = ((x0, y0), (x0 + 26, y0)) if forward else ((x0 + 26, y0), (x0, y0))
        p.edge('', 'endArrow=classic;endFill=1;endSize=7;strokeColor=#30475a;', sp=ends[0], tp=ends[1],
               kind='line', meta={'message': num, 'sender': left if forward else right,
                                  'receiver': right if forward else left})
    return labels


def side_link(p, left, right, coords, placed):
    """Link between two objects of one column: out of their right sides, messages beside the vertical run."""
    upper, lower = sorted((left, right), key=lambda k: coords[k][1])
    (x, y1), (_, y2) = coords[upper], coords[lower]
    run = x + NODE_W + 40
    labels, y = [], (y1 + y2) / 2 - sum(h for *_, h, _ in placed) / 2
    for num, value, _, h, forward in placed:
        labels.append((num, value, 0, 30, y - (y1 + y2) / 2, LABEL_W, h))
        down = forward == (left == upper)
        y0, y1_ = (y + 2, y + 16) if down else (y + 16, y + 2)
        p.edge('', 'endArrow=classic;endFill=1;endSize=7;strokeColor=#30475a;',
               sp=(run + 12, y0), tp=(run + 12, y1_), kind='line',
               meta={'message': num, 'sender': left if forward else right, 'receiver': right if forward else left})
        y += h
    p.edge('', WIRE + 'edgeStyle=none;strokeColor=#69877d;exitX=1;exitY=0.5;exitPerimeter=0;'
           'entryX=1;entryY=0.5;entryPerimeter=0;', source=upper, target=lower,
           points=[(run, y1), (run, y2)], kind='link', meta={'edge_labels': labels})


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
    stacks, lanes, sides = {}, {}, []
    for (a, b), messages in links.items():
        left, right = sorted((a, b), key=rank.get)
        stacks[left, right] = label_stack(messages, left, captions)
        if rank[left] == rank[right]:
            sides.append((left, right))
        else:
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
    for a, b in sides:  # neighbours, so their link runs beside no other box
        if a in leaves and b in leaves:
            leaves.remove(a)
            leaves.insert(leaves.index(b), a)
    centers = band(leaves)
    mid = (centers[leaves[0]] + centers[leaves[-1]]) / 2
    y.update({k: v - mid for k, v in centers.items()})
    y.update({k: y[leaf] for k, leaf in parent.items()})
    dy = 110 - min(y[k] - bounds[k][0] for k in y)
    coords = {k: (32 + rank[k] * COLUMN, yy + dy) for k, yy in y.items()}
    bottom = max(coords[k][1] + bounds[k][1] for k in coords)
    return ctl, coords, bottom, lanes, stacks, sides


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


def communication(uc, title, parts, rows, span=None, heading=None):
    """One UML communication diagram: each object once, numbered messages with guards beside their links.
    With span=(first, last), only those messages and the objects they join."""
    guards, links = project(rows)
    captions = guard_captions(guards)
    if span:
        links = {pair: kept for pair, sent in links.items()
                 if (kept := [m for m in sent if span[0] <= int(m[2].split(':', 1)[0]) <= span[1]])}
        joined = {k for pair in links for k in pair}
        parts = [part for part in parts if part[0] in joined]
    info = 'Follow the message numbers in order; each arrow points to the receiver. [ ] is a guard and * an iteration.'
    for row in rows:
        if row[0] == 'note':
            info += ' ' + escape(row[2])
    ctl, coords, bottom, lanes, stacks, sides = communication_layout(uc, parts, links, captions)
    width = max(x for x, _ in coords.values()) + NODE_W + 32 + (LABEL_W + 80 if sides else 0)
    p = Page(heading or uc + ' communication', width, 1000)
    add_header(p, f'{uc}  {title}' + (f'  ·  {heading}' if heading else ''), 'DYNAMIC ANALYSIS   /   COMMUNICATION', info)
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
        labels = message_labels(p, stacks[left, right][0], position, (shelf_l[0] + shelf_r[0]) / 2, sy, left, right)
        p.edge('', WIRE + 'edgeStyle=none;strokeColor=#69877d;exitX=1;exitY=0.5;exitPerimeter=0;'
               'entryX=0;entryY=0.5;entryPerimeter=0;', source=left, target=right,
               points=([shelf_l] if before else []) + ([shelf_r] if after else []),
               kind='link', meta={'edge_labels': labels})
    for left, right in sides:
        side_link(p, left, right, coords, stacks[left, right][0])
    y = bottom + 36
    p.height = y
    if uc in STATE:
        owners, events = STATE[uc]
        numbers = {m[2].split(':', 1)[0] for sent in links.values() for m in sent}
        events = {n: effect for n, effect in events.items() if n in numbers}
        # Some scenarios observe/affect an entity without messaging its state
        # controller. Attach that note to the real participant, never a fake one.
        owner = {'UC-03': 'sctl', 'UC-08': 'rctl', 'UC-09': 'rt', 'UC-10': 'rt'}.get(uc, ctl)
        if events and owner in coords:
            cx = coords[owner][0] + NODE_W/2
            width = 670
            x = max(32, min(cx - width/2, p.width - width - 32))
            note, h = notes(p, f'Lifecycle conditions  |  {owners}',
                            (f'{n}: {effect}' for n, effect in events.items()), x, y, width)
            if uc not in ('UC-03', 'UC-08'):  # These notes apply to both state controllers.
                p.edge('', f'exitX=.5;exitY=1;exitPerimeter=0;entryX={(cx-x)/width};entryY=0;entryPerimeter=0;',
                       source=owner, target=note, kind='anchor')
            p.height = max(p.height, y + h)
    p.height += 24
    return p


# Service modules follow the components view; shared controls sit with the module that owns their lifecycle.
MODULES = (('Setup', ('UC-01', 'UC-02', 'UC-03')), ('Publication', ('UC-09', 'UC-10')),
           ('Scoring', ('UC-04', 'UC-05')), ('Ranking and matches', ('UC-06', 'UC-07', 'UC-08')),
           ('Live scores', ('UC-11',)))
OWNER = {'ScorecardControl': 'Scoring', 'MatchControl': 'Ranking and matches'}
SERVICE_ROLES = ('coordinator', 'state dependent control', 'business logic', 'algorithm')
# Module order and entry-point order chosen by tools/search_integrated_layout.py (shortest, least-bent wiring).
LAYOUT = (('Setup', 'Publication', 'Scoring', 'Ranking and matches', 'Live scores'),
          ('EntryCoordinator', 'EventConfigCoordinator', 'ScorecardSetupCoordinator', 'LookupCoordinator', 'PublicationCoordinator', 'ScorecardControl', 'MatchControl', 'RankingControl', 'CorrectionCoordinator', 'LiveScoreCoordinator', 'ResultsManager', 'Scorer', 'Judge', 'Viewer', 'EntryListUI', 'EventConfigUI', 'ScorecardSetupUI', 'LookupUI', 'PublicationUI', 'ScoreEntryUI', 'MatchResultUI', 'VerificationUI', 'RankingUI', 'CorrectionUI', 'ScoreboardUI', 'EntryValidator', 'RuleValidator', 'AssignmentValidator', 'FinalRankingCalculator', 'AuthorizationPolicy', 'ScoreCalculator', 'MatchScoringPolicy', 'ShootOffComparator', 'SeedCalculator', 'RankingCalculator', 'ImpactAnalyzer', 'LiveScoreboard', 'MemberAssociation', 'EntryFileReader', 'Athlete', 'Event', 'Tournament', 'Round', 'ResultExportWriter', 'Entry', 'Ranking', 'Match', 'Scorecard', 'Correction', 'End', 'RankingEntry', 'Arrow'))


def spans(numbers):
    """[6, 7, 8, 12] -> '6–8, 12'."""
    runs = []
    for n in numbers:
        if runs and n == runs[-1][1] + 1:
            runs[-1][1] = n
        else:
            runs.append([n, n])
    return ', '.join(str(a) if a == b else f'{a}–{b}' for a, b in runs)


def order_lanes(members, ends, column):
    """Order a gap's lanes left to right so their horizontal runs cross as few vertical runs as possible."""
    def shape(m):
        pair, c, first, second = m
        (a, _), (b, _) = ends[pair]
        same = column(a) == column(b)
        right = [first, second] if same else [second]
        left = [] if same else [first]
        return left, right, min(first, second), max(first, second)
    shapes = {id(m): shape(m) for m in members}

    def crossings(i, j):  # i is left of j
        li, ri, lo_i, hi_i = shapes[id(i)]
        lj, rj, lo_j, hi_j = shapes[id(j)]
        return (sum(lo_j < y < hi_j for y in ri) + sum(lo_i < y < hi_i for y in lj))

    order = sorted(members, key=lambda m: (m[3] >= m[2], m[2]))
    improved = True
    while improved:
        improved = False
        for k in range(len(order) - 1):
            a, b = order[k], order[k + 1]
            if crossings(b, a) < crossings(a, b):
                order[k], order[k + 1] = b, a
                improved = True
    return order


def integrated(module_order=None, entry_order=None):
    """One integrated communication diagram: each object once, every link labelled with its messages per use case.

    Objects sit in six columns: actors, client screens, coordinators and controls zigzagging over two
    columns, algorithms and business logic, data. Links are
    orthogonal: each vertical run has its own lane in the gap between columns, and a link that must pass
    another column crosses it through a gap between boxes, so no link runs through a box.
    """
    roles, ucs, links, client = {}, defaultdict(set), defaultdict(list), {}
    for uc, (_, parts, rows) in sorted(SEQ.items()):
        names = {k: name for k, name, _ in parts}
        roles.update((name, role) for _, name, role in parts)
        for k, name, _ in parts:
            ucs[name].add(uc)
        for (a, b), sent in project(rows)[1].items():
            pair = tuple(sorted((names[a], names[b])))
            for src, _, message, _ in sent:
                links[pair].append((uc, names[src], int(message.split(':', 1)[0])))
            for actor, ui in ((names[a], names[b]), (names[b], names[a])):
                if roles[actor] == 'actor' and roles[ui] == 'user interaction':
                    client.setdefault(ui, f'{actor}Client')

    def module(name):
        return OWNER.get(name) or next(m for m, scope in MODULES if min(ucs[name]) in scope)

    module_order = module_order or LAYOUT[0]
    entry_order = entry_order or LAYOUT[1]
    rank = lambda n: entry_order.index(n) if n in entry_order else 999
    CONTROL = ('coordinator', 'state dependent control')
    # Coordinators and controls zigzag between two columns, so links among them join neighbouring columns.
    sequence = [n for name in module_order for n in sorted(
        (n for n in roles if roles[n] in CONTROL and module(n) == name),
        key=lambda n: (rank(n), SERVICE_ROLES.index(roles[n]), n))]
    zig = {n: 2 + k % 2 for k, n in enumerate(sequence)}

    def column(n):
        role = roles[n]
        if role == 'actor':
            return 0
        if role == 'user interaction':
            return 1
        if role in CONTROL:
            return zig[n]
        if role in SERVICE_ROLES:
            return 4
        return 5

    # Sides: a link leaves the left object's right side and enters the right object's left side;
    # a link within one column uses the left sides and the gap to their left.
    ends = {}
    for pair in links:
        a, b = sorted(pair, key=lambda n: (column(n), n))
        sides = ('L', 'L') if column(a) == column(b) else ('R', 'L')
        ends[pair] = ((a, sides[0]), (b, sides[1]))
    ports = defaultdict(list)
    for pair, ((a, sa), (b, sb)) in ends.items():
        ports[a, sa].append(pair)
        ports[b, sb].append(pair)
    S = 15  # minimum distance between parallel wires
    height = {n: max(NODE_H, max(len(ports[n, 'L']), len(ports[n, 'R'])) * 19 + 19) for n in roles}
    center = lambda n: ys[n] + height[n] / 2

    def partners(n, cols):
        return [o for pair in links if n in pair for o in pair if o != n and o in ys and column(o) in cols]

    def aligned(n, cols, floor):
        """Top of n so its centre meets the average centre of its placed partners, never above floor."""
        found = [center(o) for o in partners(n, cols)]
        return max(floor, sum(found) / len(found) - height[n] / 2) if found else floor

    # Vertical layout: modules stacked. Each control starts halfway down the previous one in the other column,
    # so neighbours overlap (a straight link between them) and leave room for straight links from the screens.
    top, ys, frames_y = 150, {}, []
    for name in module_order:
        y, prev, last_end = top + 36, None, {2: 0, 3: 0}
        bottom = y
        for n in (m for m in sequence if module(m) == name):
            c = column(n)
            y = max(top + 36, last_end[c] + 20, (ys[prev] + height[prev] * .5) if prev else 0)
            ys[n] = y
            last_end[c], prev = y + height[n], n
            bottom = max(bottom, y + height[n])
        # Helpers: level with their first caller from the top, so that link runs straight.
        y = top + 36
        helpers = [n for n in roles if column(n) == 4 and module(n) == name]
        first = lambda n: min(ys[o] + height[o] / 2 for o in partners(n, (2, 3)))
        for n in sorted(helpers, key=lambda n: (rank(n), first(n))):
            ys[n] = max(y, first(n) - height[n] / 2)
            y = ys[n] + height[n] + 16
            bottom = max(bottom, y)
        frames_y.append((name, top, bottom + 16 - top))
        top = bottom + 36
    service_bottom = top

    # Clients follow the service modules their screens call.
    actors = sorted((n for n in roles if roles[n] == 'actor'),
                    key=lambda n: min(aligned(ui, (2, 3), 0) for ui, owner in client.items() if owner == f'{n}Client'))
    client_frames, y = [], 150
    for actor in actors:
        name = f'{actor}Client'
        members = sorted((ui for ui, owner in client.items() if owner == name), key=lambda ui: (rank(ui), aligned(ui, (2, 3), 0)))
        y0, y = y, y + 36
        for ui in members:
            ys[ui] = aligned(ui, (2, 3), y)
            y = ys[ui] + height[ui] + 16
        ys[actor] = 0
        ys[actor] = aligned(actor, (1,), 0)
        client_frames.append((name, y0, y - y0 + 4))
        y += 24
    store = [n for n in roles if column(n) == 5]
    y = 150
    for n in sorted(store, key=lambda n: (rank(n), aligned(n, (2, 3, 4), 0))):
        ys[n] = aligned(n, (2, 3, 4), y)
        y = ys[n] + height[n] + 12
    store_bottom = y

    # Horizontal wires: gap g lies between columns g-1 and g; a wire crossing column c also uses gaps c and c+1.
    boxes = defaultdict(list)
    for n in roles:
        boxes[column(n)].append((ys[n], ys[n] + height[n]))
    used = defaultdict(list)                       # ('gap', g) or ('col', c) -> y values of horizontal wires
    taken = defaultdict(list)                      # (box, side) -> port y values
    gap_of = lambda n, side: column(n) + (1 if side == 'R' else 0)

    def clear(key, y):
        return all(abs(y - v) >= S for v in used[key])

    def port_ok(n, side, y):
        return (ys[n] + 12 <= y <= ys[n] + height[n] - 12 and all(abs(y - v) >= S for v in taken[n, side])
                and clear(('gap', gap_of(n, side)), y))

    def col_free(c, y):
        return all(not (a - 7 < y < b + 7) for a, b in boxes[c]) and clear(('col', c), y)

    def claim(n, side, y):
        taken[n, side].append(y)
        used['gap', gap_of(n, side)].append(y)

    def scan(lo, hi, target, ok):
        for k in range(0, int(hi - lo) + 1, 3):
            for y in (target - k, target + k):
                if lo <= y <= hi and ok(y):
                    return y
        return None

    port_y, routes = {}, {}
    order = sorted(ends.items(), key=lambda kv: (column(kv[1][1][0]) - column(kv[1][0][0]), kv[0]))
    # 1. Straight wires wherever both boxes overlap and the columns between are open at that height.
    for pair, ((a, sa), (b, sb)) in order:
        if column(a) == column(b):
            continue
        lo, hi = max(ys[a], ys[b]) + 12, min(ys[a] + height[a], ys[b] + height[b]) - 12
        between = range(column(a) + 1, column(b))
        y = scan(lo, hi, (lo + hi) / 2, lambda y: port_ok(a, sa, y) and port_ok(b, sb, y) and
                 all(col_free(c, y) for c in between) and all(clear(('gap', c), y) for c in between))
        if y is not None:
            claim(a, sa, y); claim(b, sb, y)
            for c in between:
                used['col', c].append(y); used['gap', c].append(y)
            port_y[pair, a, sa] = port_y[pair, b, sb] = y
            routes[pair] = []

    # 2. Remaining wires: two bends through a lane, plus a crossing height for each column in between.
    def place(n, side, target):
        y = scan(ys[n] + 12, ys[n] + height[n] - 12, min(max(target, ys[n] + 12), ys[n] + height[n] - 12),
                 lambda y: port_ok(n, side, y))
        if y is None:  # a crowded side: keep ports apart on the box even if a wire in the gap shares the height
            y = scan(ys[n] + 8, ys[n] + height[n] - 8, center(n),
                     lambda y: all(abs(y - v) >= S for v in taken[n, side]) and
                     all(abs(y - v) >= 9 for v in used['gap', gap_of(n, side)]))
        if y is None:  # last resort: ports stay apart on the box
            y = scan(ys[n] + 6, ys[n] + height[n] - 6, center(n),
                     lambda y: all(abs(y - v) >= 8 for v in taken[n, side])) or center(n)
        claim(n, side, y)
        return y

    lanes = defaultdict(list)
    for pair, ((a, sa), (b, sb)) in order:
        if pair in routes:
            continue
        ca, cb = column(a), column(b)
        between = range(ca + 1, cb)
        open_at = lambda y: all(col_free(c, y) for c in between) and all(clear(('gap', c), y) for c in between)
        if between:
            # Two bends: run level through the columns between, at the height of one end.
            for n, side, other, osider, lane in ((a, sa, b, sb, cb), (b, sb, a, sa, ca + 1)):
                y = scan(ys[n] + 12, ys[n] + height[n] - 12, min(max(center(other), ys[n] + 12), ys[n] + height[n] - 12),
                         lambda y: port_ok(n, side, y) and open_at(y) and clear(('gap', lane), y))
                if y is not None:
                    claim(n, side, y)
                    used['gap', lane].append(y)
                    for c in between:
                        used['col', c].append(y); used['gap', c].append(y)
                    yo = place(other, osider, y)
                    port_y[pair, n, side], port_y[pair, other, osider] = y, yo
                    first, second = (y, yo) if n == a else (yo, y)
                    lanes[lane].append((pair, lane, first, second))
                    routes[pair] = [('lane', lane, first), ('lane', lane, second)]
                    break
            if pair in routes:
                continue
            # Four bends: one level run through every column between, at the free height nearest both ends.
            ya, yb = place(a, sa, center(b)), place(b, sb, center(a))
            y = scan(110, service_bottom + 400, (ya + yb) / 2,
                     lambda y: open_at(y) and clear(('gap', ca + 1), y) and clear(('gap', cb), y))
            if y is not None:
                for c in between:
                    used['col', c].append(y); used['gap', c].append(y)
                used['gap', cb].append(y)
                port_y[pair, a, sa], port_y[pair, b, sb] = ya, yb
                lanes[ca + 1].append((pair, ca + 1, ya, y))
                lanes[cb].append((pair, cb, y, yb))
                routes[pair] = [('lane', ca + 1, ya), ('lane', ca + 1, y), ('lane', cb, y), ('lane', cb, yb)]
                continue
        else:
            ya, yb = place(a, sa, center(b)), place(b, sb, center(a))
        port_y[pair, a, sa], port_y[pair, b, sb] = ya, yb
        if ca == cb:
            lanes[ca].append((pair, ca, ya, yb))
            routes[pair] = [('lane', ca, ya), ('lane', ca, yb)]
            continue
        steps, y = [], ya
        for c in range(ca + 1, cb):
            spans_ = sorted(boxes[c])
            lo_hi = [(110, spans_[0][0])] + [(u[1], v[0]) for u, v in zip(spans_, spans_[1:])] + [(spans_[-1][1], 9e9)]
            cross = min((scan(lo + 12, min(hi - 12, lo + 4000), (y + yb) / 2,
                              lambda y: col_free(c, y) and clear(('gap', c + 1), y) and clear(('gap', c), y))
                         for lo, hi in lo_hi), key=lambda v: abs(v - (y + yb) / 2) if v is not None else 9e9)
            if cross is None:
                cross = spans_[-1][1] + 20 + S * len(used['col', c])
            used['col', c].append(cross); used['gap', c].append(cross); used['gap', c + 1].append(cross)
            lanes[c].append((pair, c, y, cross))
            steps += [('lane', c, y), ('lane', c, cross)]
            y = cross
        if abs(y - yb) > 1:
            lanes[cb].append((pair, cb, y, yb))
            steps += [('lane', cb, y), ('lane', cb, yb)]
        routes[pair] = steps

    # Lanes: nest wires in each gap so that wires turning towards each other do not cross needlessly.
    def label_of(pair):
        by_uc = defaultdict(list)
        for uc, _, number in links[pair]:
            by_uc[uc].append(number)
        return ' · '.join(f'{uc}: {spans(sorted(set(n)))}' for uc, n in sorted(by_uc.items()))
    # Each label sits just before the box it enters, so a column's label zone fits its longest label.
    LANE, LABEL = 9, defaultdict(lambda: 40)
    for pair, (_, (b, _)) in ends.items():
        LABEL[column(b)] = max(LABEL[column(b)], len(label_of(pair)) * 5.2 + 24)
    x, col_x = 40, {}
    for c in range(6):
        if c:
            x += 16 + len(lanes[c]) * LANE + LABEL[c]
        col_x[c] = x
        x += NODE_W
    lane_x = {}
    for c, members in lanes.items():
        for k, (pair, col, _, _) in enumerate(reversed(order_lanes(members, ends, column))):
            lane_x[pair, col] = col_x[c] - LABEL[c] - 6 - k * LANE

    width = col_x[5] + NODE_W + 60
    height_total = max(service_bottom, store_bottom, client_frames[-1][1] + client_frames[-1][2]) + 60
    p = Page('Integrated communication', width, height_total)
    add_header(p, 'Integrated communication diagram', 'ANALYSIS TO ARCHITECTURE   /   ALL USE CASES',
               'Each object appears once. Each link lists the numbers of the messages it carries in each use case; '
               'the names are in that use case\'s communication diagram. Frames mark the subsystems Figure 2 keeps.')
    frame = ('verticalAlign=top;align=left;spacingLeft=8;spacingTop=2;fontSize=13;dashed=1;fillColor=none;'
             f'strokeColor=#74978a;{FONT}')
    svc_left, svc_right = col_x[2] - LABEL[2] + 4, col_x[4] + NODE_W + 16
    rows = [('«service» «subsystem»', 'ARSService', svc_left - 20, 110, svc_right - svc_left + 40, service_bottom - 110)]
    rows += [('«subsystem»', name, svc_left, y, svc_right - svc_left, h) for name, y, h in frames_y]
    rows += [('«client» «subsystem»', name, col_x[1] - 20, y, NODE_W + 40, h) for name, y, h in client_frames]
    rows.append(('«data store»', 'ARS database and files', col_x[5] - 20, 110, NODE_W + 40, store_bottom - 90))
    for stereo, name, fx, fy, fw, fh in rows:
        p.vertex(f'<small>{escape(stereo)}</small> <b>{escape(name)}</b>', fx, fy, fw, fh, frame,
                 kind='package', meta={'name': name, 'stereotype': stereo})
    keys = {n: participant(p, p.nid('o'), n, roles[n], col_x[column(n)], ys[n], NODE_W, height[n]) for n in roles}

    for pair, ((a, sa), (b, sb)) in sorted(ends.items()):
        ya, yb = port_y[pair, a, sa], port_y[pair, b, sb]
        points = []
        for step in routes[pair]:
            _, c, y = step
            points.append((lane_x[pair, c], y))
        style = (WIRE + 'edgeStyle=none;labelBackgroundColor=none;'
                 f'exitX={1 if sa == "R" else 0};exitY={(ya - ys[a]) / height[a]};exitPerimeter=0;'
                 f'entryX=0;entryY={(yb - ys[b]) / height[b]};entryPerimeter=0;')
        p.edge('', style, source=keys[a], target=keys[b], points=points, kind='link',
               meta={'usecases': sorted({uc for uc, _, _ in links[pair]})})
        label = label_of(pair)
        lw = LABEL[column(b)] - 12
        text(p, escape(label), col_x[column(b)] - lw - 6, yb - 14, lw, 13, 10,
             'align=right;verticalAlign=bottom;spacing=0;labelBackgroundColor=#ffffff;')
    return [p]


def communication_pages(uc, title, parts, rows):
    if uc != 'UC-04':
        return [communication(uc, title, parts, rows)]
    return [communication(uc, title, parts, rows, (int(first), int(last)), heading)
            for heading, first, last in phases(uc)]


def build():
    pages = [(ROOT / 'analysis' / 'communication' / f'{uc}-{SLUG[uc]}', communication_pages(uc, title, parts, rows))
             for uc, (title, parts, rows) in SEQ.items()]
    # design/integrated-communication.drawio is edited by hand; integrated() only backs its tests.
    return pages


