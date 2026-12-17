"""One editable communication graph, with a keyed operation and guard index on the same sheet."""
from collections import defaultdict
from html import escape
from math import dist
from textwrap import wrap

from build_communication import WIRE, add_header, guard_key, participant, project, text
from build_sequences import SEQ
from diagram_lib import ACCENT, Page, plain


# The four clients share LookupUI. Login is a precondition, not an extra use case.
CLIENTS = {
    'ResultsManagerClient': ('ResultsManager', ('EventConfigUI', 'EntryListUI', 'ScorecardSetupUI',
                                                'RecoveryCheckUI', 'PublicationUI')),
    'ScorerClient': ('Scorer', ('ScoreEntryUI',)),
    'JudgeClient': ('Judge', ('VerificationUI', 'RankingUI', 'MatchResultUI', 'CorrectionUI')),
    'ViewerClient': ('Viewer', ('ScoreboardUI',)),
}
GROUPS = {
    'Setup': ('EventConfigCoordinator', 'EntryCoordinator', 'ScorecardSetupCoordinator'),
    'Publication': ('PublicationCoordinator', 'LookupCoordinator'),
    'Scoring and verification': ('ScorecardControl',),
    'Ranking and matches': ('RankingControl', 'MatchControl', 'CorrectionCoordinator'),
    'Live scores': ('LiveScoreCoordinator',),
}
HUBS = [name for group in GROUPS.values() for name in group]
KIND = {'m': 'request', 'r': 'reply', 'a': 'signal', 'c': 'create'}
W, H = 214, 46
ACTOR, VIEW, HUB, POLICY, RECORD = 40, 510, 1410, 2000, 2510


def prefix(uc):
    return f'UC{int(uc[3:])}'


def inventory():
    """Use the same projected operand stacks as the individual communication views."""
    roles, links, index = {}, defaultdict(list), {}
    for uc, (title, parts, rows) in SEQ.items():
        names = {key: name for key, name, _ in parts}
        for _, name, role in parts:
            if roles.setdefault(name, role) != role:
                raise ValueError(f'{uc}: inconsistent role for {name}')
        guards, pairs = project(rows)
        captions, legend = guard_key(guards)
        entries = {}
        for (a, b), exchanges in pairs.items():
            pair = tuple(sorted((names[a], names[b])))
            for src, kind, label, stack in exchanges:
                number, body = label.split(': ', 1)
                sender, receiver = names[src], names[b if src == a else a]
                links[pair].append((uc, number, sender))
                guard = (' ' + captions[stack[-1] - 1]) if stack else ''
                entries[int(number)] = f'{guard}  {sender} → {receiver}   ·   {KIND[kind]}   ·   {body}'
        index[uc] = title, entries, legend
    return roles, links, index


def line_keys(messages, left):
    groups = defaultdict(list)
    for uc, number, sender in messages:
        groups[uc, '→' if sender == left else '←'].append(number)
    lines = []
    for (uc, arrow), numbers in groups.items():
        # Repeat the prefix at a wrap so a wrapped key never resembles a different use case.
        for start in range(0, len(numbers), 6):
            lines.append(f'{arrow} {prefix(uc)}.' + ','.join(numbers[start:start + 6]))
    return lines


def dictionary(page, index):
    """One editable row per message; guard numbers are local to the enclosing use case."""
    width = 870
    for col, group in enumerate((list(index)[:3], list(index)[3:6], list(index)[6:])):
        x, y = RECORD + W + 78 + col * (width + 18), 110
        for uc in group:
            title, entries, legend = index[uc]
            text(page, f'<b>{uc}   /   {escape(title)}</b>', x, y, width, 31, 15,
                 'fillColor=#116958;fontColor=#ffffff;spacingLeft=8;')
            y += 32
            for n, body in sorted(entries.items()):
                key = f'{prefix(uc)}.{n}'
                lines = wrap(body.strip(), width=106, break_long_words=False, break_on_hyphens=False)
                value = f'<b>{key}</b> &nbsp; ' + '<br>'.join(map(escape, lines))
                h = 17 * len(lines) + 4
                fill = '#f0f6f4' if n % 2 else '#ffffff'
                page.vertex(value, x, y, width, h,
                            f'align=left;spacingLeft=7;strokeColor=none;fillColor={fill};fontSize=12;whiteSpace=nowrap;',
                            kind='text', meta={'text': plain(value), 'message': key})
                y += h
            for key, condition in legend.items():
                lines = wrap(condition, width=107, break_long_words=False, break_on_hyphens=False)
                h = 16 * len(lines) + 3
                text(page, f'<b>{key}</b>   ' + '<br>'.join(map(escape, lines)), x, y, width, h, 12,
                     'fillColor=#fff6de;spacingLeft=7;whiteSpace=nowrap;')
                y += h
            y += 16
        page.height = max(page.height, y + 16)
        page.width = x + width + 28


def integrated_page():
    roles, links, index = inventory()
    page = Page('Integrated communication · UC-01 to UC-11', 2800, 100)
    add_header(page, 'Integrated communication · UC-01 to UC-11',
               'INTERACTION MODEL   /   CLIENT AND SERVICE BOUNDARIES',
               'Each participant appears once. UC4.20 means UC-04 message 20. Commas repeat the prefix. '
               'Follow the arrows; every operation, reply and guard is indexed on the right.')
    text(page, '<b>Message index</b>   /   A guard key belongs to its use case. * marks iteration. '
         'A nested guard inherits the condition printed after “within”.', RECORD + W + 78, 42, 2000, 36, 17)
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

    # A labelled horizontal shelf is reserved for each link. The diagonal fans and
    # vertical control lanes run in the clear spaces *between* the label columns.
    def allocate(cursor, a, b, minimum):
        height = max(minimum, 16 * len(line_keys(messages(a, b), a)) + 18)
        shelves[a, b] = cursor + height / 2
        return cursor + height

    cursor = 184
    bounds = {}
    policies, data = defaultdict(list), defaultdict(list)
    for section, hubs in GROUPS.items():
        top = cursor - 26
        for hub in hubs:
            left = right = cursor
            for other in sorted(near[hub], key=lambda n: (n in HUBS, n == 'RecoveryCheckUI', n)):
                if roles[other] == 'user interaction':
                    left = allocate(left, other, hub, 104 if other == 'LookupUI' else 92)
                    centers[other] = VIEW, shelves[other, hub]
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
    frame('ARSService', 'service subsystem', 1010, 110, RECORD + W - 978, cursor - 105, '#fbfdfc')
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

    def wire(a, b, points, label_segment, left, start_right=True, end_right=False):
        source, target = centers[a], centers[b]
        start, end = exits[a, b], exits[b, a]
        path = [(source[0] + W * start_right, source[1] + H * (start - .5)), *points,
                (target[0] + W * end_right, target[1] + H * (end - .5))]
        spans = [dist(s, t) for s, t in zip(path, path[1:])]
        before = sum(spans[:label_segment]) + spans[label_segment] / 2
        position = 2 * before / sum(spans) - 1
        group = messages(a, b)
        lines = line_keys(group, left)
        height = 16 * len(lines)
        width = 12 + 7 * max(map(len, lines))
        style = (f'edgeStyle=none;strokeColor=#69877d;exitX={int(start_right)};exitY={start};exitPerimeter=0;'
                 f'entryX={int(end_right)};entryY={end};entryPerimeter=0;')
        page.edge('', WIRE + style, source='o.' + a, target='o.' + b, points=points, kind='link',
                  meta={'messages': [f'{prefix(uc)}.{n}' for uc, n, _ in group],
                        'usecases': sorted({uc for uc, _, _ in group}),
                        'edge_labels': [('keys', '<br>'.join(lines), position, -width / 2, -height / 2, width, height)]})

    lane = 1040
    for a, b in links:
        if centers[a][0] > centers[b][0]:
            a, b = b, a
        if roles[a] == 'actor':
            x, y = centers[b]
            if b == 'LookupUI':
                y += 21 if a == 'Viewer' else -21
            way = [(ACTOR + W + 26, y), (x - 26, y)]
            wire(a, b, way, 1, a)
        elif roles[a] == 'user interaction':
            y = shelves[a, b]
            wire(a, b, [(VIEW + W + 22, y), (992, y), (HUB - 38, y)], 1, a)
        elif b in HUBS:
            ya, yb = shelves[a, b], shelves[b, a]
            wire(a, b, [(HUB - 38, ya), (1176, ya), (lane, ya), (lane, yb), (HUB - 38, yb)],
                 1, a, start_right=False, end_right=False)
            lane += 11
        else:
            y = shelves[a, b]
            way = [(HUB + W + 38, y), (POLICY - 36, y)]
            if b in data:
                way.extend([(POLICY + W + 28, y), (RECORD - 24, centers[b][1] + H * (exits[b, a] - .5))])
            wire(a, b, way, 1, a)
    dictionary(page, index)
    return page
