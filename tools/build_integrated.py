"""One editable communication graph; each link lists the message names it carries, Gomaa-style."""
from collections import defaultdict
from html import escape
from math import dist
from textwrap import wrap

from build_communication import WIRE, add_header, participant, project
from build_sequences import SEQ
from diagram_lib import ACCENT, Page


# The four clients share LookupUI. Login is a precondition, not an extra use case.
CLIENTS = {
    'ResultsManagerClient': ('ResultsManager', ('EventConfigUI', 'EntryListUI', 'ScorecardSetupUI',
                                                'RecoveryCheckUI', 'PublicationUI')),
    'ScorerClient': ('Scorer', ('ScoreEntryUI',)),
    'JudgeClient': ('Judge', ('VerificationUI', 'RankingUI', 'MatchResultUI', 'CorrectionUI')),
    'ViewerClient': ('Viewer', ('ScoreboardUI',)),
}
CLIENT_OF = {view: client for client, (_, views) in CLIENTS.items() for view in views}
GROUPS = {
    'Setup': ('EventConfigCoordinator', 'EntryCoordinator', 'ScorecardSetupCoordinator'),
    'Publication': ('PublicationCoordinator', 'LookupCoordinator'),
    'Scoring and verification': ('ScorecardControl',),
    'Ranking and matches': ('RankingControl', 'MatchControl', 'CorrectionCoordinator'),
    'Live scores': ('LiveScoreCoordinator',),
}
HUBS = [name for group in GROUPS.values() for name in group]
W, H = 214, 46
# Each column gap holds one label column; the hub-to-hub lanes run left of the hub labels.
ACTOR, VIEW, LANE, LABEL, HUB, POLICY, RECORD = 40, 640, 905, 1060, 1420, 2030, 2520
WRAP = 40
# Filled heads are synchronous requests, open heads asynchronous signals.
GLYPH = {(False, True): '▶', (False, False): '◀', (True, True): '▷', (True, False): '◁'}
DOWN = {(False, True): '▼', (False, False): '▲', (True, True): '▽', (True, False): '△'}


def inventory():
    """Use the same projected messages as the individual communication views."""
    roles, links = {}, defaultdict(list)
    for uc, (_, parts, rows) in SEQ.items():
        names = {key: name for key, name, _ in parts}
        for _, name, role in parts:
            if roles.setdefault(name, role) != role:
                raise ValueError(f'{uc}: inconsistent role for {name}')
        for (a, b), exchanges in project(rows)[1].items():
            pair = tuple(sorted((names[a], names[b])))
            for src, kind, label, _ in exchanges:
                number, body = label.split(': ', 1)
                links[pair].append((uc, number, names[src], kind, body))
    return roles, links


def line_names(messages, first, vertical=False):
    """Merge each direction's message names across use cases; replies are omitted.
    An actor's input is a sentence, so each one starts its own line."""
    groups = defaultdict(dict)
    for _, _, sender, kind, body in messages:
        if kind != 'r':
            groups[kind == 'a', sender == first][body] = None
    lines = []
    for (signal, forward), names in sorted(groups.items(), key=lambda g: (not g[0][1], g[0][0])):
        glyph = (DOWN if vertical else GLYPH)[signal, forward]
        blocks = list(names) if any(' ' in name for name in names) else [', '.join(names)]
        for block in blocks:
            for i, line in enumerate(wrap(block, width=WRAP, break_long_words=False, break_on_hyphens=False)):
                lines.append(f'{glyph} {line}' if i == 0 else line)
    return lines


def integrated_page():
    roles, links = inventory()
    page = Page('Integrated communication · UC-01 to UC-11', RECORD + W + 40, 100)
    add_header(page, 'Integrated communication · UC-01 to UC-11',
               'INTERACTION MODEL   /   CLIENT AND SERVICE BOUNDARIES',
               'Each participant appears once; each link names its messages from all use cases. '
               '▶ ▼ synchronous, ▷ ▽ asynchronous, toward the receiver. Replies are omitted.')
    near = defaultdict(list)
    for a, b in links:
        near[a].append(b)
        near[b].append(a)
    centers, shelves, exits = {}, {}, {}

    def frame(name, stereotype, x, y, w, h, fill='none'):
        page.vertex(f'<b>{escape(name)}</b>   <small>«{stereotype}»</small>', x, y, w, h,
                    f'dashed=1;strokeColor={ACCENT};fillColor={fill};verticalAlign=top;align=left;'
                    'spacingLeft=7;spacingTop=3;fontSize=12;', kind='package',
                    meta={'name': name, 'stereotype': stereotype})

    def messages(a, b):
        return links[tuple(sorted((a, b)))]

    def stack(a, b):
        return 16 * len(line_names(messages(a, b), a))

    # A labelled horizontal shelf is reserved for each link. The vertical control
    # lanes run between the view frames and the label column.
    def allocate(cursor, a, b, minimum, need=0, floor=0):
        # A hub-to-hub label rides on the first hub's shelf only.
        height = max(minimum, need + 18, 0 if (b, a) in shelves else stack(a, b) + 18)
        shelves[a, b] = max(cursor + height / 2, floor)
        return shelves[a, b] + height / 2

    def actor_stacks(view):
        actors = [actor for actor in near[view] if roles[actor] == 'actor']
        return {actor: stack(actor, view) for actor in actors}

    cursor = 184
    bounds = {}
    last_view = None
    policies, data = defaultdict(list), defaultdict(list)
    for section, hubs in GROUPS.items():
        top = cursor - 26
        for hub in hubs:
            later = {n for h in HUBS[HUBS.index(hub) + 1:] for n in near[h]}

            # A policy shared by two consecutive hubs sits between their shelves,
            # so no other link passes behind its box.
            def order(n):
                shared = roles[n] in ('business logic', 'algorithm') and (n in policies) - (n in later)
                return n in HUBS, n == 'RecoveryCheckUI', -shared, n

            left = right = cursor
            for other in sorted(near[hub], key=order):
                if roles[other] == 'user interaction':
                    heights = actor_stacks(other)
                    # The two actors of the shared view stack their labels above and below its shelf.
                    need = sum(heights.values()) + 6 * (len(heights) - 1)
                    client = CLIENT_OF.get(other, other)
                    floor = 0
                    if last_view and last_view[0] != client:
                        floor = last_view[1] + 110  # 90 px of frame around two views and a gap
                    left = allocate(left, other, hub, 92, need, floor)
                    centers[other] = VIEW, shelves[other, hub]
                    last_view = client, shelves[other, hub]
                elif other in HUBS:
                    left = allocate(left, hub, other, 37)
                else:
                    policy = roles[other] in ('business logic', 'algorithm')
                    right = allocate(right, hub, other, 70 if policy else 40)
                    (policies if policy else data)[other].append(shelves[hub, other])
            cursor = max(left, right, cursor + 80)
            centers[hub] = HUB, (shelves[next((view, hub) for view in near[hub]
                                                 if roles[view] == 'user interaction')] + cursor) / 2 - 18
            cursor += 24
        bounds[section] = top, cursor - top - 4
        cursor += 42
    page.height = cursor + 16
    frame('ARSService', 'service subsystem', LANE - 20, 110, RECORD + W + 34 - LANE, cursor - 105, '#fbfdfc')
    for section, (top, height) in bounds.items():
        frame(section, 'control and policy group', HUB - 18, top, POLICY + W - HUB + 36, height)
    for client, (actor, views) in CLIENTS.items():
        ys = [centers[view][1] for view in views]
        centers[actor] = ACTOR, (min(ys) + max(ys)) / 2
        frame(client, 'client', VIEW - 17, min(ys) - 52, W + 34, max(ys) - min(ys) + 90)
    frame('A1 + A4', 'shared view', VIEW - 17, centers['LookupUI'][1] - 52, W + 34, 94)
    for name, ys in policies.items():
        centers[name] = POLICY, sum(ys) / len(ys)
    files = [n for n in data if roles[n].endswith('file boundary')]
    entities = sorted((n for n in data if roles[n] == 'entity'), key=lambda n: sum(data[n]) / len(data[n]))
    frame('File exchange', 'I/O', RECORD - 14, 158, W + 28, 218)
    frame('Domain records', 'entities', RECORD - 14, 400, W + 28, cursor - 418)
    for i, name in enumerate(files):
        centers[name] = RECORD, 225 + i * 95
    for i, name in enumerate(entities):
        centers[name] = RECORD, 465 + i * (cursor - 550) / (len(entities) - 1)
    for name, role in roles.items():
        x, y = centers[name]
        participant(page, 'o.' + name, name, role, x, y - H / 2, W, H)
        for side in (False, True):
            peers = [n for n in near[name] if (centers[n][0] > x) == side]
            peers.sort(key=lambda n: shelves.get((name, n), shelves.get((n, name), centers[n][1])))
            for i, peer in enumerate(peers, 1):
                exits[name, peer] = i / (len(peers) + 1)

    def wire(a, b, points, label_segment, start_right=True, end_right=False, vertical=False):
        source, target = centers[a], centers[b]
        start, end = exits[a, b], exits[b, a]
        path = [(source[0] + W * start_right, source[1] + H * (start - .5)), *points,
                (target[0] + W * end_right, target[1] + H * (end - .5))]
        spans = [dist(s, t) for s, t in zip(path, path[1:])]
        before = sum(spans[:label_segment]) + spans[label_segment] / 2
        position = 2 * before / sum(spans) - 1
        group = messages(a, b)
        lines = line_names(group, a, vertical)
        height = 16 * len(lines)
        width = 12 + 7 * max(map(len, lines))
        style = (f'edgeStyle=none;strokeColor=#69877d;exitX={int(start_right)};exitY={start};exitPerimeter=0;'
                 f'entryX={int(end_right)};entryY={end};entryPerimeter=0;')
        label = '<br>'.join(map(escape, lines))
        page.edge('', WIRE + style, source='o.' + a, target='o.' + b, points=points, kind='link',
                  meta={'messages': [f'UC{int(uc[3:])}.{n}' for uc, n, *_ in group],
                        'usecases': sorted({uc for uc, *_ in group}),
                        'edge_labels': [('names', label, position, -width / 2, -height / 2, width, height)]})

    lane = LANE
    for a, b in links:
        if centers[a][0] > centers[b][0] or (centers[a][0] == centers[b][0] and centers[a][1] > centers[b][1]):
            a, b = b, a
        if roles[a] == 'actor':
            x, y = centers[b]
            shift = 0
            heights = actor_stacks(b)
            if len(heights) > 1:
                # Shared view: the first actor's line and labels above its shelf, the other's below.
                shift = -(heights[a] / 2 + 3) if a == min(heights) else heights[a] / 2 + 3
            wire(a, b, [(ACTOR + W + 26, y + shift), (x - 26, y + shift)], 1)
        elif roles[a] == 'user interaction':
            y = shelves[a, b]
            wire(a, b, [(VIEW + W + 22, y), (LABEL, y), (HUB - 38, y)], 2)
        elif b in HUBS:
            ya, yb = shelves[a, b], shelves[b, a]
            wire(a, b, [(HUB - 38, ya), (LABEL, ya), (lane, ya), (lane, yb), (HUB - 38, yb)],
                 1, start_right=False, end_right=False, vertical=True)
            lane += 11
        else:
            y = shelves[a, b]
            way = [(HUB + W + 38, y), (POLICY - 36, y)]
            if b in data:
                way.extend([(POLICY + W + 28, y), (RECORD - 24, centers[b][1] + H * (exits[b, a] - .5))])
            wire(a, b, way, 1)
    return page
