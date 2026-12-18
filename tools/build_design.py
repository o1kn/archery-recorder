"""COMET design views. Coordinates describe the printed layout, not execution order."""
import re
from html import escape
from pathlib import Path

from diagram_lib import ACCENT, FONT, INK, Page, klass
from domain_model import ENTITIES, RELATIONS

OUT = Path(__file__).resolve().parents[1] / 'diagrams' / 'design'
PALE = '#f3f8f5'
BLUE = '#edf4fa'
GOLD = '#fff4d9'


def plain(label):
    return label.replace('<br>', '\n').replace('<b>', '').replace('</b>', '')


def text(p, value, x, y, w, h, size=13, color=INK, bold=False, kind='text'):
    return p.vertex(value, x, y, w, h, 'text;html=1;whiteSpace=wrap;align=left;verticalAlign=middle;'
                    f'spacing=0;fontSize={size};fontColor={color};fontStyle={int(bold)};{FONT}',
                    kind=kind, meta={'text': plain(value)})


def sheet(name, title, subtitle, w, h, connection='dependency'):
    p = Page(name, w, h)
    p.design_connection = connection
    text(p, title, 24, 12, w-48, 36, 25, INK, True, 'title')
    text(p, subtitle, 24, 52, w-48, 30, 14)
    return p


def shape(kind):
    # UML 2 draws a component as a rectangle with its keyword; the jettied drawio shape is UML 1.
    return 'shape=rectangle;' if kind == 'component' else ''


def box(p, cid, tag, name, lines, x, y, w, h, fill=PALE, kind='component', parent='1'):
    label = (f'<span style="font-size:11px;color:{ACCENT}"><b>{tag}</b></span><br>'
             f'<span style="font-size:17px"><b>{name}</b></span>' + ('<hr>' + '<br>'.join(lines) if lines else ''))
    return p.vertex(label, x, y, w, h, f'{shape(kind)}rounded=0;html=1;whiteSpace=wrap;align=left;verticalAlign=middle;'
                    f'spacingLeft=12;spacingRight=12;fontSize=13;fillColor={fill};strokeColor={INK};{FONT}', cid=cid,
                    parent=parent, kind=kind, meta={'name': name, 'stereotype': tag.replace('«', '').replace('»', ''),
                                                    'body': plain('\n'.join(lines))})


def container(p, cid, tag, name, x, y, w, h, fill='#ffffff', kind='class', parent='1'):
    """A titled region; its parts are drawn after it, on top."""
    label = (f'<span style="font-size:11px;color:{ACCENT}"><b>{tag}</b></span><br>'
             f'<span style="font-size:17px"><b>{name}</b></span>')
    top = 10 if kind == 'node' else 6  # clear the depth band of a node
    return p.vertex(label, x, y, w, h, f'{shape(kind)}rounded=0;html=1;whiteSpace=wrap;align=left;verticalAlign=top;'
                    f'spacingLeft=12;spacingTop={top};fontSize=13;fillColor={fill};strokeColor={INK};{FONT}',
                    cid=cid, parent=parent, kind=kind,
                    meta={'name': name, 'stereotype': tag.replace('«', '').replace('»', '')})


def icon(p, owner, w):
    """The UML 2 component icon in the top right corner of a component."""
    p.vertex('', w - 28, 8, 16, 18, f'shape=component;jettyWidth=6;jettyHeight=3;fillColor=#ffffff;strokeColor={INK};',
             parent=owner, kind='shape')


PORTS = {'R': (1, .5), 'L': (0, .5), 'B': (.5, 1), 'T': (.5, 0)}


def link(p, src, dst, label='', ports=('R', 'L'), kind='call', points=None):
    a, b = (PORTS[v] if isinstance(v, str) else v for v in ports)
    style = {'call': 'endArrow=block;endFill=1;', 'signal': 'endArrow=open;endFill=0;dashed=1;',
             'use': 'endArrow=open;endFill=0;dashed=1;', 'assoc': 'endArrow=none;',
             'owns': 'startArrow=diamondThin;startFill=1;endArrow=none;',
             'realize': 'endArrow=block;endFill=0;dashed=1;', 'fk': 'endArrow=open;dashed=1;',
             'general': 'endArrow=block;endFill=0;'}[kind]
    semantic = {'general': 'generalization', 'use': 'dependency', 'assoc': 'association',
                'owns': 'composition', 'realize': 'realization', 'fk': 'fk'}.get(kind, p.design_connection)
    name = plain(label)
    meta = {'name': name}
    if semantic == 'dependency' and kind in ('call', 'signal'):
        mode = 'sync' if kind == 'call' else 'async'
        meta.update(interface=name, message_mode=mode, stereotype='call' if kind == 'call' else 'send')
        if not name.startswith(('sync ·', 'async ·', 'queue ·', 'durable queue ·', 'durable stream ·')):
            label = f'{mode} · {label}'
        meta['name'] = plain(label)
        style = 'endArrow=open;endFill=0;dashed=1;'
    elif semantic == 'dependency':
        meta['stereotype'] = 'use'
    elif semantic in ('association', 'composition'):
        mult = re.search(r'([0-9.*]+) : ([0-9.*]+)$', name)
        if mult:
            meta.update(src_mult=mult[1], dst_mult=mult[2], name=name[:mult.start()].strip(' \n·'))
    return p.edge(label, f'html=1;fontSize=11;strokeColor={INK};labelBackgroundColor=#ffffff;{FONT}{style}'
                  f'exitX={a[0]};exitY={a[1]};entryX={b[0]};entryY={b[1]};exitDx=0;exitDy=0;entryDx=0;entryDy=0;',
                  source=src, target=dst, points=points, kind=semantic, meta=meta)


def section(p, label, x, y, w):
    text(p, label, x, y, w, 20, 12, ACCENT, True)


CLIENTS = {
    'a1': ('ResultsManagerClient', ['LoginUI', 'EventConfigUI', 'EntryListUI', 'ScorecardSetupUI',
                                    'RecoveryCheckUI', 'PublicationUI', 'LookupUI']),
    'a2': ('ScorerClient', ['LoginUI', 'ScoreEntryUI']),
    'a3': ('JudgeClient', ['LoginUI', 'VerificationUI', 'RankingUI', 'MatchResultUI', 'CorrectionUI']),
    'a4': ('ViewerClient', ['LookupUI', 'ScoreboardUI']),
}
PROXIES = {'ISession': 'SessionProxy', 'ICommand': 'CommandProxy',
           'IRankingRead': 'RankingReadProxy', 'IScoreFeed': 'FeedSubscriber'}
CLIENT_PORTS = {
    'a1': ('ISession', 'ICommand', 'IRankingRead'),
    'a2': ('ISession', 'ICommand'),
    'a3': ('ISession', 'ICommand'),
    'a4': ('IRankingRead', 'IScoreFeed'),
}
REPOSITORIES = ['EventRepository', 'EntryRepository', 'MatchRepository', 'ScorecardRepository',
                'CorrectionRepository', 'RankingRepository', 'UserRepository', 'AuditRepository']
RECOVERY_OPS = ['reviewRecovery(recovery: RecoveryId): RecoveryCheck[*]',
                'confirmRecovery(recovery: RecoveryId, decisions: RecoveryDecision[*]): RecoveryReceipt']


def client_structure():
    p = sheet('Client structure', 'Client structure / views, state and service proxies',
              'The same web application supplies four role-specific clients. The server checks every request; a browser cannot grant itself permission.', 1740, 948)
    for i, (cid, (name, views)) in enumerate(CLIENTS.items()):
        state = ['session: SessionRef', 'openCard: CardRef [0..1]', 'expectedVersion: Integer [0..1]']
        if cid == 'a1':
            state += ['recovery: RecoveryId [0..1]', 'receipts: DeviceReceipt[*]']
        elif cid == 'a4':
            state = ['No sign-in or command state', 'selectedRound: RoundId [0..1]', 'lastRows: ScoreRow[*]', 'lastEvent: Integer [0..1]']
        else:
            state.append('lastReceipt: DeviceReceipt [0..1]')
        proxies = [f'{PROXIES[iface]} → {iface}' for iface in CLIENT_PORTS[cid]]
        x = 24 + i*428
        container(p, cid, '«user interaction» «client»', f'{cid.upper()} · {name}', x, 100, 408, 710, BLUE)
        # Parts leave a 98 px gutter on the right for the view-to-proxy call and its label.
        box(p, cid+'_views', '«view»', 'Screens', views, 20, 62, 290, 206, '#ffffff', 'class', cid)
        box(p, cid+'_state', '«client state»', 'ClientState', state, 20, 328, 290, 174, PALE, 'class', cid)
        box(p, cid+'_proxies', '«proxy»', 'ARSService proxies', proxies, 20, 562, 290, 128, GOLD, 'class', cid)
        link(p, cid+'_views', cid+'_state', 'reads and updates', ('B', 'T'), 'use')
        calls = 'sync ·<br>' + ' /<br>'.join(CLIENT_PORTS[cid])
        if cid == 'a4':
            link(p, cid+'_proxies', cid+'_state', 'async · IScoreFeed (SSE)<br>lastRows, lastEvent', ('T', 'B'), 'signal')
            calls += '<br>.subscribe'
        else:
            link(p, cid+'_proxies', cid+'_state', 'uses request context', ('T', 'B'), 'use')
        link(p, cid+'_views', cid+'_proxies', calls, ('R', 'R'), 'call', points=[(x+359, 265), (x+359, 726)])
    text(p, '<b>Operators:</b> LoginUI establishes a session before any operator command. A1 can also download published results. A4 uses Public Access for lookup and live scores, never downloads.', 24, 828, 1690, 40)
    text(p, '<b>Recovery:</b> after reconnect, A2/A3 may submit the last acknowledged card, revision, state and server time. A1 reviews differences in RecoveryCheckUI (IF-17); receipts never overwrite cards.', 24, 876, 1690, 42)
    return p


def subsystem(evaluated=False):
    title = 'Improved architecture' if evaluated else 'Preliminary architecture'
    subtitle = ('Evaluation adds transaction guards, isolated Public reads and a recovery gate. Numbers are design targets, not measured capacity.'
                if evaluated else 'Multiple Client/Single Service: four role-specific clients share ARSService. Only Data access issues SQL.')
    p = sheet('Evaluated design' if evaluated else 'Subsystem structuring', title, subtitle, 1780, 1440 if evaluated else 1110)
    for i, (key, (name, views)) in enumerate(CLIENTS.items()):
        box(p, key, '«user interaction» «client»', key.upper()+' · '+name, [', '.join(views)],
            24 + i*438, 104, 416, 130, BLUE, 'class')
    container(p, 'svc', '«service» «subsystem»', 'ARSService', 24, 328, 1730, 574, '#fafcfb')
    box(p, 'access', '«component»', 'Access',
        ['SessionService authenticates operators. CommandGateway routes commands. AuthorizationPolicy checks role and assignment.',
         'A1 can retrieve and export published versions. A4 enters as Public before every lookup, cache hit or feed subscription; no download.'],
        24, 54, 1682, 112, BLUE, 'class', 'svc')
    for i, key in enumerate(CLIENTS):
        label = ' / '.join(CLIENT_PORTS[key])
        link(p, key, 'access', ('Public · ' if key == 'a4' else '')+label, ('B', ((184 + 438*i)/1682, 0)), 'use')
    modules = [
        ('setup', 'Setup', 'UC-01 to UC-03', 'Configure events, entries and cards. A1 reviews recovery discrepancies.', 'Setup coordinators', 'Event / Entry / Scorecard'),
        ('scoring', 'Scoring', 'UC-04, UC-05', 'ScorecardControl calls ScoreCalculator and checks the submitted revision.', 'ScorecardControl', 'ScorecardRepository'),
        ('live', 'Live scores', 'UC-11', 'Rebuild the round after cardChanged. No live-score table.', 'IScoreFeed', 'Read cards,<br>entries,<br>matches'),
        ('ranking', 'Ranking and matches', 'UC-06 to UC-08', 'Rank entries, decide matches and correct scores.', 'RankingControl · MatchControl ·<br>CorrectionCoordinator', 'Ranking / Match / Correction'),
        ('publication', 'Publication', 'UC-09, UC-10', 'Publish and retrieve frozen versions. Exports require A1.', 'PublicationCoordinator ·<br>IRankingRead', 'RankingRepository'),
    ]
    for i, (key, name, uc, purpose, contract, records) in enumerate(modules):
        x = 24 + 352*i
        at = .3 if key == 'live' else .5  # Live also receives cardChanged from Persistence at .7.
        port = (x+274*at-24)/1682
        box(p, key, '«subsystem»', name, [uc, purpose], x, 230, 274, 148, PALE, 'class', 'svc')
        link(p, 'access', key, contract, (((x+137-24)/1682, 1), 'T'), 'use')
        link(p, key, 'data', records, ((at, 1), (port, 0)), 'use')
        if key == 'live':
            link(p, 'data', key, 'async ·<br>cardChanged ·<br>NOTIFY after<br>commit', (((x+274*.7-24)/1682, 0), (.7, 1)), 'signal')
    link(p, 'publication', 'ranking', 'publish', ('L', 'R'), 'use')
    box(p, 'data', '«component»', 'Data access / Persistence',
        ['Eight repositories and UnitOfWork isolate SQL. Operators write through the transaction; live and lookup queries read committed records.'],
        24, 455, 1682, 94, GOLD, 'class', 'svc')
    box(p, 'db', '«data store»', 'ARS database',
        ['Fourteen domain entities, immutable published snapshots and a separate audit history.'],
        470, 968, 840, 110, GOLD, 'class')
    link(p, 'data', 'db', 'parameterized SQL', ('B', 'T'), 'call')
    if evaluated:
        notes = [
            ('DD-02 / 03 / 04 · Integrity', 'Compare the judge with the recorded enterer. Check the locked revision; reject Void edits. Audit and change commit together.'),
            ('DD-06 / 21 · Consistency', 'Lock event, match if applicable, then cards in number order. Recheck before closure or publication. Render the PDF before locking.'),
            ('DD-23 / 26 · Isolation', 'Each of two instances: 40 operator workers; 20 operator and 10 Public DB connections. Merge notifications per round over one second.'),
            ('DD-25 / 30 · Recovery', 'On the standby, ars-restore replays a daily base plus WAL. Freeze affected rounds until A1 audits differences in RecoveryCheckUI.'),
            ('DD-27 to 29 · Security', 'HTTPS 443, CSRF tokens, SameSite, CSP and output escaping. Five failures in 15 min lock the ID and source for 15 min.'),
        ]
        for i, (name, body) in enumerate(notes):
            box(p, f'note_{i}', '«design constraint»', name, [body], 24 + 350*i, 1152, 330, 224, GOLD, 'class')
        text(p, '<b>Changes after evaluation</b>', 24, 1100, 1690, 36, 16)
    return p


def classifier(p, name, tag, attrs, ops, x, y, w=295, h=142, fill=PALE, abstract=False, table=False, trace=''):
    title = f'<i>{name}</i>' if abstract else name
    value = (f'<div style="text-align:center;font-size:11px">«{tag}»<br><b style="font-size:15px">{title}</b></div><hr>'
             + '<br>'.join(escape(v) for v in attrs) + ('<hr>' if attrs and ops else '') + '<br>'.join(escape(v) for v in ops))
    p.vertex(value, x, y, w, h, 'rounded=0;html=1;whiteSpace=wrap;align=left;verticalAlign=middle;'
             f'spacingLeft=8;spacingRight=8;fontSize=12;fillColor={fill};strokeColor={INK};{FONT}', cid=name,
             kind='table' if table else 'interface' if tag == 'interface' else 'class',
             meta={'name': name} if table else
                  {'name': name, 'stereotype': tag, 'attrs': attrs, 'ops': ops, 'abstract': abstract})
    if trace:
        p.vertex(escape(trace), 8, h-24, w-16, 20,
                 f'align=right;fontSize=11;fontColor={ACCENT};{FONT}', parent=name, kind='text')


def entities():
    p = sheet('1 · Entity design', 'Design classes  /  Domain and audit',
              'Fourteen domain classes and one design-only audit record. Selected associations are shown; the analysis class diagram gives the complete graph.', 1832, 1450)
    rows = [
        [('Tournament', 'covers(date: Date): Boolean'), ('Event', ['revise(details: EventDetails, rounds: RoundSpec[*]): void', 'open(): void']),
         ('Round', ['isMatchPlay(): Boolean', 'readAffectedRounds(recovery: RecoveryId): RoundId[*]', 'releaseRecoveryHold(): void']),
         ('Match', 'finalize(winner: EntryId, outcome: Outcome): void')],
        [('MemberAssociation', 'identifies(code: String): Boolean'), ('Athlete', 'matches(number: String): Boolean'),
         ('Entry', ['replaceMember(outgoing: AthleteId, replacement: AthleteId, noticeTime: DateTime): void', 'setStatus(status: EntryStatus, reason: Text): void']),
         ('Scorecard', ['setScorer(scorer: UserId): void', 'verify(judge: UserId): void', 'markVoid(reason: Text): void',
                        'readRecoveryState(): RecoveryCheck'])],
        [('User', 'hasRole(role: Role): Boolean'), ('Correction', 'apply(arrow: ArrowNo): void'), ('Arrow', 'scoredValue(): Integer'), ('End', 'sumArrows(): Integer')],
        [('AuditEntry', 'changes(): ChangeSet'), ('Ranking', 'makeOfficial(): void'), ('RankingEntry', 'isRanked(): Boolean')],
    ]
    positions = {}
    audit_attrs = ['actor: UserId', 'recordedAt: DateTime', 'action: Text', 'targetRef: Text', 'oldValue, newValue: Text [0..1]']
    members = {name: (audit_attrs if name == 'AuditEntry' else ENTITIES[name].attributes, op if isinstance(op, list) else [op])
               for row in rows for name, op in row}
    # Rendered at 12 px: about 62 characters fit a 355 px box, lines are 14.7 px apart, the
    # title block and padding take 64 px and the attribute/operation rule 13 px.
    def height(name):
        lines = sum((len(v) + 61)//62 for section in members[name] for v in section)
        return round(77 + 14.7*lines)

    heights = [max(height(n) for n, _ in row) for row in rows]
    ys = [104]
    for h, gap in zip(heights, (86, 112, 74)):
        ys.append(ys[-1] + h + gap)
    for r, row in enumerate(rows):
        for c, (name, op) in enumerate(row):
            positions[name] = (c, r)
            audit = name == 'AuditEntry'
            classifier(p, name, 'design record' if audit else 'entity', *members[name],
                       24 + 466*c, ys[r], 355, heights[r], GOLD if audit else PALE)
    directions = {(1, 0): ('▶', ('R', 'L')), (-1, 0): ('◀', ('L', 'R')),
                  (0, 1): ('▼', ('B', 'T')), (0, -1): ('▲', ('T', 'B'))}
    for rel in RELATIONS:
        if rel.source == rel.target == 'Ranking':
            loop_y = ys[3] + heights[3] + 40
            link(p, 'Ranking', 'Ranking', f'{rel.name} ▶ · {rel.source_mult} : {rel.target_mult}',
                 ((.18, 1), (.82, 1)), 'assoc', [(553.9, loop_y), (781.1, loop_y)])
            p.items[-1]['labels'] = [('', -.88), ('', .88)]
            continue
        if rel.name == 'enters':
            lane_y = (ys[1] + heights[1] + ys[2]) / 2
            link(p, rel.source, rel.target, f'enters ▶ · {rel.source_mult} : {rel.target_mult}',
                 ('T', (.22, 1)), 'assoc', [(201.5, lane_y), (1500.1, lane_y)])
            p.items[-1]['labels'] = [('', -.97), ('', .97)]
            continue
        sx, sy = positions[rel.source]
        tx, ty = positions[rel.target]
        direction = directions.get((tx-sx, ty-sy))
        if direction:  # Longer connectors belong on the full analysis diagram.
            marker, sides = direction
            label = f'{rel.name} {marker} · {rel.source_mult} : {rel.target_mult}'
            link(p, rel.source, rel.target, label, sides, 'owns' if rel.kind == 'composition' else 'assoc')
            if rel.kind == 'composition':  # Keep the whole-end multiplicity clear of the diamond.
                p.items[-1]['labels'] = [('', -.55)]
    return p


def controls():
    p = sheet('2 · Control and algorithm design', 'Design classes  /  Controllers and policies',
              'Seven coordinators and three state-dependent controls. A dashed arrow is a dependency. A hollow triangle marks specialization.', 2130, 1810)
    xs = [24, 504, 1130, 1640]
    for x, title in zip(xs, ['USE-CASE COORDINATORS', 'COLLABORATORS', 'STATE-DEPENDENT CONTROLS', 'POLICIES / ALGORITHMS']): section(p, title, x, 101, 420)
    rows = [
        ('EventConfigCoordinator', 'UC-01', ['saveEvent(details: EventDetails, rounds: RoundSpec[*]): EventId', 'reviseEvent(event: EventId, details: EventDetails, rounds: RoundSpec[*]): EventId', 'openEvent(event: EventId): EventStatus'], 'RuleValidator', 'business logic', ['validate(event: EventDetails, rounds: RoundSpec[*], existing: EventId [0..1]): Issues', 'checkOpen(event: EventDetails): Issues']),
        ('EntryCoordinator', 'UC-02', ['checkEntries(rows: Row[*]): EntryCheck', 'saveEntries(rows: ConfirmedRow[*]): EntryId[*]', 'substitute(team, outgoing, replacement, noticeTime): Receipt'], 'EntryValidator', 'business logic', ['validate(rows: Row[*], event: EventId, existing: AthleteView[*]): EntryCheck', 'checkSubstitution(team, outgoing, replacement, noticeTime, deadline, cards): Issues']),
        ('ScorecardSetupCoordinator', 'UC-03', ['loadRound(round: RoundId): RoundSheet', 'recordPairings(round: RoundId, pairings: Pairing[*]): MatchId[*]', 'recordBye(match: MatchId, entry: EntryId, byeNotice: Text): void', 'createCards(round: RoundId, assignments: Assignment[*]): CardId[*]', 'reassignScorer(card: CardId, scorer: UserId, expectedVersion: Integer): CardRef', *RECOVERY_OPS], 'AssignmentValidator', 'business logic', ['check(round: RoundId, proposed: Assignment[*], issued: Placement[*]): Issues', 'checkPairings(round: RoundId, pairings: Pairing[*]): Issues', 'checkBye(match: MatchId, entry: EntryId, byeNotice: Text): Issues']),
        ('CorrectionCoordinator', 'UC-08',         ['preview(change: ArrowChange): Impact', 'apply(change: ArrowChange, impact: Impact): Receipt'], 'ImpactAnalyzer', 'algorithm', ['analyze(change: ArrowChange): Impact', 'recheck(impact: Impact): Boolean']),
        ('PublicationCoordinator', 'UC-09', ['preview(event: EventId, kind: RankingKind): Preview', 'publish(approved: Preview): RankingRef'], 'FinalRankingCalculator', 'algorithm', ['compile(qualification: RankingRef, matches: MatchId[*]): RankingRow[*]']),
        ('LookupCoordinator', 'UC-10', ['find(criteria: LookupCriteria): RankingRef[*]', 'detail(version: RankingRef): RankingView', 'export(version: RankingRef, format: Format): FileRef'], 'IRankingRepository', 'interface', ['findPublished(criteria: LookupCriteria): RankingRef[*]', 'readPublished(version: RankingRef): RankingView']),
        ('LiveScoreCoordinator', 'UC-11', ['subscribe(event: EventId, round: RoundId): ScoreFeed', 'cardChanged(card: CardId, revision: Integer): void', 'unsubscribe(feed: ScoreFeed)'], 'LiveScoreboard', 'algorithm', ['build(cards: CardRef[*]): ScoreRow[*]'])]
    actor = {'UC-08': 'A3', 'UC-10': 'A1, A4', 'UC-11': 'A4'}
    for i, (n, uc, ops, peer, tag, other_ops) in enumerate(rows):
        y = 145 + 207*i + (56 if i >= 3 else 0)
        h = 215 if uc == 'UC-03' else 155
        classifier(p, n, 'coordinator', [], ops, xs[0], y, 400, h,
                   trace=actor.get(uc, 'A1')+' · '+uc)
        classifier(p, peer, tag, [], other_ops, xs[1], y, 405, h, BLUE)
        link(p, n, peer, kind='use')
    link(p, 'ScorecardSetupCoordinator', 'ScorecardControl', 'issue · reassign', ports=((.88, 0), (0, .801)), kind='use',
         points=[(376, 533), (958, 533), (958, 415)])
    match_h = 333
    link(p, 'ScorecardSetupCoordinator', 'MatchControl', 'recordPairing ·<br>recordBye · markReady', ports=((.96, 1), (0, .5)), kind='use',
         points=[(408, 798), (978, 798), (978, 914 + .5*match_h)])
    link(p, 'PublicationCoordinator', 'RankingControl', 'publish', ports=((.69, 0), (.5, 1)), kind='use',
         points=[(300, 1003), (943, 1003), (943, 848), (1335, 848)])
    def c(name, tag, col, y, h, attrs, ops, abstract=False, trace=''):
        classifier(p, name, tag, attrs, ops, xs[col], y, 410, h, PALE if col == 2 else BLUE, abstract, trace=trace)
    c('ScorecardControl', 'state dependent control', 2, 145, 337, ['state: ScorecardState'],
      ['saveDraft(card: CardId, values: CardValues, expectedVersion: Integer): CardRef', 'submit(card: CardId, values: CardValues, expectedVersion: Integer): CardRef',
       'verify(card: CardId, expectedVersion: Integer): CardRef', 'returnCard(card: CardId, reason: Text, expectedVersion: Integer): CardRef',
       'hold(card: CardId, reason: Text, expectedVersion: Integer): CardRef', 'release(card: CardId, expectedVersion: Integer): CardRef',
       'enterDecidedValue(card, arrow, value, expectedVersion): CardRef',
       'issue(entry: EntryId, round: RoundId, match: MatchId [0..1], scorer: UserId, placement: Placement): CardId',
       'reassign(card: CardId, scorer: UserId, expectedVersion: Integer): CardRef',
       'voidCard(card: CardId, reason: Text): CardRef'], trace='A1 · UC-03   |   A2 · UC-04   |   A3 · UC-05, UC-06, UC-07')
    c('AuthorizationPolicy', 'business logic', 3, 145, 86, [], ['mayVerify(user: UserId, card: CardRef): Boolean'])
    c('ScoreCalculator', 'algorithm', 3, 250, 110, [], ['calculate(values: CardValues): Totals', 'reconcile(card: CardRef, paper: PaperFigures): Totals'])
    ranking_h = 240
    c('RankingControl', 'state dependent control', 2, 545, ranking_h, ['state: RankingState'],
      ['recordStatus(entry: EntryId, status: EntryStatus, reason: Text): void',
       'compute(event: EventId, entries: EntryId[*]): RankingRef', 'finalize(ranking: RankingRef, inputs: SourceVersions): RankingRef',
       'recordCutoff(ranking: RankingRef, sides: ShootOffSide[2..*]): ShootOffOrder', 'nextVersion(ranking: RankingRef): RankingRef',
       'publish(approved: Preview, sources: SourceVersions, file: FileRef): RankingRef'], trace='A1 · UC-09   |   A3 · UC-06, UC-08')
    c('RankingCalculator', 'algorithm', 3, 520, 112, [], ['rank(cards: CardRef[*], entries: EntryId[*], round: RoundId): RankingRow[*]'])
    c('SeedCalculator', 'algorithm', 3, 650, 102, [], ['seed(entries: EntryId[*], cards: CardRef[*]): Seed[*]'])
    c('ShootOffComparator', 'algorithm', 3, 770, 115, [], ['compare(sides: ShootOffSide[2..*]): ShootOffOrder'], trace='F-13 · UC-06, UC-07')
    c('MatchControl', 'state dependent control', 2, 914, match_h, ['state: MatchState'],
       ['open(id: MatchId): MatchView', 'recordTieEnds(id: MatchId, sides: ShootOffSide[2]): Outcome',
       'recordForfeit(id: MatchId, winner: EntryId): Outcome', 'finalize(id: MatchId): Outcome',
       'readOutcomes(matches: MatchId[*]): Outcome[*]', 'flagForReview(id: MatchId): void',
       'recordPairing(round: RoundId, matchNo: String, entries: EntryId[1..2]): MatchId', 'recordBye(id: MatchId, entry: EntryId, byeNotice: Text): Outcome',
       'markReady(id: MatchId, cards: CardId[2]): void', 'lockForProgress(card: CardId): MatchState',
       'cardSubmitted(card: CardId): void', 'cardVerified(card: CardId): void'],
      trace='A1 · UC-03   |   A2 · UC-04   |   A3 · UC-05, UC-07, UC-08')
    decide = ['decide(a: CardRef, b: CardRef): Outcome']
    c('MatchScoringPolicy', 'abstract algorithm', 3, 950, 130, [], decide, True)
    classifier(p, 'SetSystemPolicy', 'algorithm', [], decide, 1545, 1175, 255, 100, BLUE)
    classifier(p, 'CumulativeScorePolicy', 'algorithm', [], decide, 1830, 1175, 270, 100, BLUE)
    link(p, 'RankingControl', 'ScorecardControl', 'voidCard', ports=('T', 'B'), kind='use')
    link(p, 'MatchControl', 'ScorecardControl', 'voidCard', ports=((0, .15), (0, .91)), kind='use',
         points=[(1001, 914 + .15*match_h), (1001, 452)])
    # Nested inside the voidCard route so the two dependencies never cross.
    link(p, 'ScorecardControl', 'MatchControl', 'cardSubmitted ·<br>cardVerified', ports=((0, .964), (0, .07)), kind='use',
         points=[(1080, 470), (1080, 914 + .07*match_h)])
    for src, dst, exit_y in [('ScorecardControl', 'AuthorizationPolicy', .128), ('ScorecardControl', 'ScoreCalculator', .475),
                             ('RankingControl', 'RankingCalculator', 31/ranking_h), ('RankingControl', 'SeedCalculator', 156/ranking_h)]:
        link(p, src, dst, ports=((1, exit_y), 'L'), kind='use')
    link(p, 'RankingControl', 'ShootOffComparator', 'F-09 cutoff tie<br>→ F-13', ports=((1, .94), (0, .27)), kind='use')
    link(p, 'MatchControl', 'ShootOffComparator', 'F-13 match tie', ports=((1, .12), (0, .73)), kind='use')
    link(p, 'MatchControl', 'MatchScoringPolicy', 'F-11 / F-12', ports=((1, 101/match_h), 'L'), kind='use')
    text(p, '<b>Types:</b> operations take identifiers (EventId, EntryId, MatchId, CardId, RoundId), versioned references (CardRef, RankingRef) or value objects; none passes or returns a domain entity.', 24, 1585, 1940, 36)
    for sub, target in [('SetSystemPolicy', .25), ('CumulativeScorePolicy', .78)]:
        link(p, sub, 'MatchScoringPolicy', ports=('T', (target, 1)), kind='general')
    text(p, '<b>Verification:</b> an independent Judge reconciles signed records (F-05, F-06). <b>Closure:</b> only UC-06 and UC-07 call voidCard on outstanding cards. Void is terminal; Verified evidence stays on file.', 24, 1625, 1940, 36)
    text(p, '<b>Cutoff:</b> on unpublished Official Qualification only. F-13 orders sides by score, then closest arrows. Repeat remaining ties; absence at announcement forfeits. Qualification scores do not change.', 24, 1665, 1940, 36)
    text(p, '<b>Correction:</b> start the next Provisional Qualification when affected. Show affected-match flags in UC-08/09 previews only; outcomes stand. Report affected published Final as outdated; recompile at republication.', 24, 1705, 1940, 36)
    text(p, '<b>Publication:</b> require cutoff-resolved Official Qualification. Final additionally requires all contested matches Finalized and all byes recorded. Compile Final in memory; save it as Official only when publishing.', 24, 1745, 1940, 36)
    return p


def boundaries():
    p = sheet('3 · Boundaries and contracts', 'Design classes  /  Boundaries and interfaces',
              'Operators sign in to change records. Viewers use the Public read route. RecoveryCheckUI is an A1 UC-03 alternative after ars-restore.', 1770, 1520)
    for x, label in [(24, 'ACTOR-FACING BOUNDARY CLASSES'), (937, 'PROVIDED INTERFACES AND ADAPTERS')]: section(p, label, x, 100, 750)
    uis = [
        ('EventConfigUI', 'A1 · UC-01', 'save(details: EventDetails): EventId', 'ICommand'),
        ('EntryListUI', 'A1 · UC-02', 'import(file: FileRef): EntryCheck', 'ICommand'),
        ('ScorecardSetupUI', 'A1 · UC-03', ['create(plan: AssignmentPlan): CardId[*]', 'reassignScorer(card, scorer, expectedVersion): CardRef'], 'ICommand'),
        ('RecoveryCheckUI', 'A1 · UC-03 alternative', RECOVERY_OPS, 'ICommand'),
        ('PublicationUI', 'A1 · UC-09', 'approve(preview: Preview): RankingRef', 'ICommand'),
        ('LookupUI', 'A1, A4 · UC-10', 'detail(version: RankingRef): RankingView', 'IRankingRead'),
        ('ScoreboardUI', 'A4 · UC-11', ['subscribe(event: EventId, round: RoundId): ScoreFeed', 'push(changed: ScoreRow[*], removed: RowKey[*]): void'], 'IScoreFeed'),
        ('ScoreEntryUI', 'A2 · UC-04', 'submit(card: CardId, values: CardValues, expectedVersion: Integer): CardRef', 'ICommand'),
        ('VerificationUI', 'A3 · UC-05', 'verify(card: CardId, expectedVersion: Integer): CardRef', 'ICommand'),
        ('RankingUI', 'A3 · UC-06', ['recordStatus(entry: EntryId, status: EntryStatus, reason: Text): void', 'finalize(ranking: RankingRef): RankingRef'], 'ICommand'),
        ('MatchResultUI', 'A3 · UC-07', ['recordForfeit(id: MatchId, winner: EntryId): Outcome', 'finalize(id: MatchId): Outcome'], 'ICommand'),
        ('CorrectionUI', 'A3 · UC-08', ['preview(change: ArrowChange): Impact', 'apply(change: ArrowChange, impact: Impact): Receipt'], 'ICommand'),
        ('LoginUI', 'A1, A2, A3', 'login(credentials: Credentials): SessionRef', 'ISession')]
    for i, (n, actor, op, port) in enumerate(uis):
        classifier(p, n, 'user interaction', ['requires: '+port], op if isinstance(op, list) else [op],
                   24+429*(i%2), 145+158*(i//2), 397, 147, trace=actor)
    contracts = [
        ('ICommand', 'CommandGateway', ['submit(c: Command): Receipt'], 'application service'),
        ('IRankingRead', 'LookupCoordinator', ['find(criteria: LookupCriteria): RankingRef[*]', 'detail(version: RankingRef): RankingView', 'export(version: RankingRef, format: Format): FileRef'], 'coordinator'),
        ('ISession', 'SessionService', ['login(credentials: Credentials): SessionRef'], 'application service'),
        ('IScoreFeed', 'LiveScoreCoordinator', ['subscribe(event: EventId, round: RoundId): ScoreFeed', 'unsubscribe(feed: ScoreFeed)'], 'coordinator'),
        ('IEntryFile', 'EntryFileReader', ['readRows(file: FileRef): Row[*]'], 'file boundary'),
        ('IExport', 'ResultExportWriter', ['write(snapshot: RankingView, format: Format): FileRef'], 'file boundary'),
        ('IAccess', 'Access', ['authorize(request: Request): AccessDecision'], 'service boundary'),
        ('IUnitOfWork', 'UnitOfWork', ['begin(): void', 'commit(): void', 'rollback(): void'], 'transaction'),
        ('IRankingRepository', 'RankingRepository', ['findPublished(criteria: LookupCriteria): RankingRef[*]', 'readPublished(version: RankingRef): RankingView'], 'repository')]
    for i, (iface, impl, ops, role) in enumerate(contracts):
        y = 145 + i*121
        classifier(p, iface, 'interface', [], ops, 937, y, 344, 109, BLUE)
        classifier(p, impl, role, [], ops, 1397, y, 345, 109)
        link(p, impl, iface, '«realize»', ('L', 'R'), kind='realize')
    text(p, 'ScoreEntryUI uses the paper code and expected revision. Worklists omit Void cards. Authorized operators can read the reason but cannot reopen or reassign the card.', 24, 1250, 1700, 45)
    text(p, 'RecoveryCheckUI (IF-17) is an A1 UC-03 alternative after ars-restore. It compares card, revision, state and server time with voluntarily submitted device receipts; missing or uncertain receipts are flagged, never overwritten automatically. Confirmed decisions and flags are audited; affected rounds stay frozen pending clearance.', 24, 1310, 1700, 60)
    text(p, 'LookupCoordinator lets A1 view and download published versions and A4 view them. Downloads use the published version, never the current scorecards.', 24, 1380, 1700, 45)
    text(p, 'ScoreboardUI requires no sign-in. IScoreFeed replaces all rows on opening or reconnecting, then sends changed rows and removed row keys (DD-23).', 24, 1440, 1700, 45)
    return p


def tasks():
    p = sheet('Concurrent tasks', 'Concurrent tasks / isolated workers, reads and recovery',
              'Bold boxes run independently. Passive objects run in the calling task. Pool sizes are proposed settings per instance, not throughput measurements.', 1780, 1750)

    def task(cid, name, body, x, y, w, h, parent='1', tag='«task»', fill=PALE):
        box(p, cid, tag, name, body, x, y, w, h, fill, 'class', parent)
        p.items[-1]['style'] += 'strokeWidth=2.5;'

    for i, (key, name, activity) in enumerate([
        ('a1', 'ResultsManagerSession', 'Setup, recover, publish and look up.'),
        ('a2', 'ScorerSession', 'Reopen after a lost reply; retry only if the same revision is still editable.'),
        ('a3', 'JudgeSession', 'Verify, rank, decide and correct.'),
        ('a4', 'ViewerSession', 'Apply numbered changes and removals.'),
    ]):
        task(key, name, [activity, 'One task per open board.' if i == 3 else 'One task per signed-in operator.'],
             24+438*i, 100, 416, 132, tag='«browser task» · '+key.upper(), fill=BLUE)
        x = 208 + 438*i
        link(p, key, 'web', 'HTTPS · Public lookup / SSE' if i == 3 else 'HTTPS · command / reply',
             ('B', (x/1730, 0)), 'assoc')
    task('web', 'Nginx / reverse proxy',
         ['Allow HTTPS 443 only. Rate-limit new Public requests and cap open SSE streams at 2,000 across the web tier.',
          'Route commands, reads and stream subscriptions to either healthy instance. A cached publication still requires Public Access.'],
         24, 306, 1730, 136, tag='«web tier»', fill=GOLD)
    for i in range(2):
        key, x = f'app{i+1}', 24 + 880*i
        container(p, key, '«application node»', f'ars-server · instance {i+1}', x, 526, 850, 678, '#fafcfb')
        command, public = key+'_operator', key+'_public'
        passive, feed = key+'_passive', key+'_feed'
        op_pool, public_pool = key+'_operator_pool', key+'_public_pool'
        task(command, 'RequestHandler × 40',
             ['Operator workers. Check Access, role and assignment before calling a control.'],
             20, 60, 344, 138, key, '«demand driven»')
        task(public, 'Public request handler',
             ['Access first. LookupCoordinator reads published snapshots; LiveScoreCoordinator registers boards.'],
             486, 60, 320, 138, key, '«demand driven»', BLUE)
        box(p, passive, '«passive objects»', 'ARSService command objects',
            ['Coordinators, controls, policies, file adapters, repositories and UnitOfWork.',
             'One transaction per write, including the audit record.'],
            20, 286, 344, 164, '#ffffff', 'class', key)
        task(feed, 'ScoreFeedPublisher',
             ['Merge per round for 1 s. Read once and send changed rows and removed keys.',
              'Refresh on a gap or reconnect.'],
             486, 286, 320, 164, key, '«event driven»', BLUE)
        for pool, label, body, offset, width in [
            (op_pool, 'Operator pool × 20', 'Reserved for operator requests.', 20, 344),
            (public_pool, 'Public pool × 10', 'Published lookup and live reads only.', 486, 320),
        ]:
            box(p, pool, '«resource monitor»', label, [body], offset, 540, width, 106, GOLD, 'class', key)
        for offset, handler, obj, pool, route, call in [
            (192, command, passive, op_pool, 'operator', 'call and wait'),
            (646, public, feed, public_pool, 'Public · lookup / SSE', 'register feed'),
        ]:
            fraction = (x+offset-24)/1730
            link(p, 'web', handler, route, ((fraction, 1), 'T'), 'call')
            link(p, handler, obj, call, ('B', 'T'), 'call')
            link(p, obj, pool, 'borrow connection', ('B', 'T'), 'use')
            link(p, pool, 'primary', 'parameterized SQL' if handler == command else 'read committed rows',
                 ('B', (fraction, 0)), 'call')
        # Notifications go to both listeners, including the instance that did not write the card.
        link(p, 'primary', feed, 'NOTIFY', (((x+425-24)/1730, 0), 'L'), 'signal',
             points=[(x+425, 894)])
        # Right-hand gutter between the Public column and the node border.
        link(p, public, public_pool, '', ((1, .5), (1, .5)), 'use',
             points=[(x+828, 655), (x+828, 1119)])
        # Up the free lane between the two handler columns into the web tier.
        send_y = 526 + 286 + .2*164
        link(p, feed, 'web', 'async ·<br>changed rows /<br>removed keys', ((0, .2), ((x+440-24)/1730, 1)), 'signal',
             points=[(x+440, send_y)])
    task('primary', 'PostgreSQL primary / ARS database',
         ['One backend per pooled connection. max_connections = 80 total; the four application pools reserve at most 60.',
          'Lock event, match and cards as applicable. Commit releases cardChanged notifications to both publishers. No live-score table.'],
         24, 1282, 1730, 144, tag='«database tier»', fill=GOLD)
    task('backup', 'PostgreSQL archiver / off-host backup store',
         ['Keep a daily base backup and copy completed WAL segments off the primary. Monitor lag against the five-minute RPO.'],
         24, 1532, 730, 150, tag='«event driven»', fill=GOLD)
    task('standby', 'Hot standby / ars-restore',
         ['Restore the base and replay WAL for PITR, or promote the current standby. Test a write before repointing both instances.',
          'A1 checks restored cards in RecoveryCheckUI before affected rounds resume.'],
         1004, 1532, 750, 150, tag='«recovery task»', fill=GOLD)
    link(p, 'primary', 'backup', 'daily base + completed WAL', ((365/1730, 1), 'T'), 'assoc')
    link(p, 'primary', 'standby', 'asynchronous WAL stream', ((1355/1730, 1), 'T'), 'assoc')
    link(p, 'backup', 'standby', 'PITR · base + archived WAL', ('R', 'L'), 'assoc')
    text(p, 'S7, S11 and S15 measure write latency, live lag and pool isolation. An SSE stream does not hold a database connection while idle.', 24, 1698, 1710, 36)
    return p


def packages(class_pages):
    entity_page, control_page, boundary_page = class_pages

    def names(page, *stereotypes):
        return {it['meta']['name'] for it in page.items if it['kind'] in ('class', 'interface')
                and (not stereotypes or it['meta']['stereotype'] in stereotypes)}

    presentation = names(boundary_page, 'user interaction') | set(PROXIES.values()) | {'ClientState'}
    access = names(boundary_page, 'application service', 'service boundary') | {'AuthorizationPolicy', 'IAccess'} | set(PROXIES)
    files = names(boundary_page, 'file boundary') | {'IEntryFile', 'IExport'}
    persistence = set(REPOSITORIES) | {'UnitOfWork', 'IUnitOfWork', 'IRankingRepository'}
    application = (names(control_page) | {'ScoreFeedPublisher'}) - persistence - access
    p = sheet('Packages', 'Logical packages and dependencies',
              'Arrows point to imported names. The service uses domain classes in memory; only Persistence maps them to SQL.', 1730, 1150)

    def folder(key, title, members, x, y, w, h, columns, color):
        members = sorted(members)
        p.vertex(title, x, y, w, h, f'tabWidth={min(w-20, 268)};tabHeight=28;'
                 f'fontSize=15;spacingLeft=8;spacingTop=-4;fillColor={color};', cid=key,
                 kind='package', meta={'name': title, 'members': members})
        rows = (len(members) + columns - 1) // columns
        col_width = (w - 18) / columns
        for col in range(columns):
            lines = members[col*rows:(col+1)*rows]
            if lines:
                p.vertex('<br>'.join(lines), 9 + col_width*col, 46, col_width-6, h-52,
                         f'fontSize=15;align=left;verticalAlign=top;spacing=0;{FONT}', parent=key, kind='text')

    folder('browser', 'Presentation', presentation, 24, 102, 736, 212, 3, BLUE)
    folder('access', 'Access and client contracts', access, 945, 102, 758, 212, 3, BLUE)
    folder('app', 'Application control and policy', application, 24, 424, 1679, 238, 4, PALE)
    folder('domain', 'Domain entities', names(entity_page, 'entity'), 24, 792, 446, 242, 2, PALE)
    folder('store', 'Data access / Persistence', persistence, 575, 792, 460, 242, 2, GOLD)
    folder('audit', 'Shared audit', names(entity_page, 'design record'), 1140, 792, 210, 242, 1, GOLD)
    folder('files', 'File adapters', files, 1410, 792, 293, 242, 1, BLUE)
    for src, dst, ports in [
        ('browser', 'access', ('R', 'L')), ('access', 'app', ('B', (.774, 0))),
        ('app', 'domain', ((.133, 1), 'T')), ('app', 'store', ((.465, 1), 'T')),
        ('app', 'audit', ((.727, 1), 'T')), ('app', 'files', ((.913, 1), 'T')),
        ('store', 'domain', ('L', 'R')), ('store', 'audit', ('R', 'L')),
    ]:
        link(p, src, dst, ports=ports, kind='use')
    text(p, 'RecoveryCheckUI belongs to ResultsManagerClient. Public requests stop at Access unless they are published lookups or live reads. AuditEntry is not a fifteenth domain entity.', 24, 1068, 1670, 48)
    return p


def components():
    p = sheet('Components', 'Software components, contracts and data access',
              'A client socket requires the interface supplied by its adjoining ball. Every service port delegates to Access. Only Persistence issues SQL.', 2080, 1530)

    def component(key, name, lines, x, y, w, h, parent='svc', fill=PALE):
        box(p, key, '«component»', name, lines, x, y, w, h, fill, 'component', parent)
        icon(p, key, w)

    container(p, 'svc', '«executable»', 'ARSService', 24, 352, 2016, 882, '#fafcfb', 'component')
    icon(p, 'svc', 2016)
    component('access', 'Access',
              ['SessionService → ISession · CommandGateway → ICommand · AuthorizationPolicy checks role and assignment.',
               'A1 also has IRankingRead with export rights. Public A4: authorize before lookup, cache or feed; no download.'],
              26, 60, 1964, 126, fill=BLUE)
    for i, (key, (name, views)) in enumerate(CLIENTS.items()):
        x = 24 + 510*i
        component(key, f'{key.upper()} · {name}', [', '.join(views)], x, 102, 486, 124, '1', BLUE)
        interfaces = CLIENT_PORTS[key]
        for j, iface in enumerate(interfaces):
            offset = 84 + 145*j if len(interfaces) == 3 else 106 + 206*j
            px, py = x + offset, 286
            port = p.vertex('', px-30, -6, 12, 12, 'strokeWidth=1.4;', cid=f'{key}_{iface}', parent='svc', kind='port')
            p.edge('', f'exitX={offset/486};exitY=1;endArrow=halfCircle;endFill=0;endSize=12;',
                   source=key, tp=(px, py), kind='connector')
            p.edge('', 'exitX=.5;exitY=0;endArrow=oval;endFill=0;endSize=14;',
                   source=port, tp=(px, py), kind='connector')
            text(p, iface, px+12, py-12, 114, 24, 13, ACCENT, True)
            p.edge('', f'exitX=.5;exitY=1;entryX={(px-50)/1964};entryY=0;endArrow=open;',
                   source=port, target='access', kind='connector')

    modules = [
        ('setup', 'Setup', 'Setup coordinators', 'Event / Entry / Scorecard / Match',
         ['UC-01 to UC-03', 'EventConfigCoordinator', 'EntryCoordinator', 'ScorecardSetupCoordinator', 'RuleValidator · EntryValidator',
          'AssignmentValidator', 'IEntryFile → EntryFileReader', 'Recovery check: review / confirm']),
        ('score', 'Scoring', 'ScorecardControl', 'ScorecardRepository',
         ['UC-04, UC-05', 'ScorecardControl → ScoreCalculator', 'Submit, verify and close cards.',
          'Check the locked revision before writing.']),
        ('live', 'Live scores', 'IScoreFeed', 'Read cards, entries<br>and matches',
         ['UC-11', 'LiveScoreCoordinator', 'LiveScoreboard · ScoreFeedPublisher',
          'NOTIFY reaches both publishers at commit. Rebuild after a gap or reconnect. No live-score table.']),
        ('rank', 'Ranking and matches', 'RankingControl · MatchControl ·<br>CorrectionCoordinator', 'Ranking / Match / Correction',
         ['UC-06 to UC-08', 'RankingControl · MatchControl', 'CorrectionCoordinator · ImpactAnalyzer',
          'RankingCalculator · SeedCalculator', 'ShootOffComparator', 'MatchScoringPolicy', 'SetSystemPolicy · CumulativeScorePolicy',
          'Queue cardChanged through repositories.']),
        ('pub', 'Publication', 'PublicationCoordinator ·<br>IRankingRead', 'RankingRepository',
         ['UC-09, UC-10', 'PublicationCoordinator', 'LookupCoordinator', 'FinalRankingCalculator',
          'IRankingRepository: published only', 'IExport → ResultExportWriter']),
    ]
    for i, (key, name, contract, repository, lines) in enumerate(modules):
        x = 26 + 412*i
        at = .3 if key == 'live' else .5  # Live also receives cardChanged from Persistence at .7.
        component(key, name, lines, x, 274, 316, 288)
        link(p, 'access', key, contract, (((x+158-26)/1964, 1), 'T'), 'use')
        link(p, key, 'data', repository, ((at, 1), ((x+316*at-26)/1964, 0)), 'use')
        if key == 'live':
            link(p, 'data', key, 'async ·<br>cardChanged ·<br>NOTIFY after commit', (((x+316*.7-26)/1964, 0), (.7, 1)), 'signal')
    link(p, 'pub', 'rank', 'publish', ('L', 'R'), 'use')
    component('data', 'Data access / Persistence',
              [' · '.join(REPOSITORIES[:4]), ' · '.join(REPOSITORIES[4:]),
               'UnitOfWork: lock event → match → cards, check revisions, append AuditEntry and commit or roll back together.',
               'Controls and CorrectionCoordinator queue cardChanged through their repository; PostgreSQL delivers NOTIFY only after commit.'],
              26, 652, 1964, 186, fill=GOLD)
    box(p, 'entities', '«class cluster»', 'Domain entities',
        ['Tournament · Event · Round · MemberAssociation · Athlete · Entry · Match',
         'Scorecard · End · Arrow · Correction · Ranking · RankingEntry · User',
         'AuditEntry is a separate design record.'],
        24, 1320, 952, 156, PALE, 'class')
    box(p, 'db', '«database»', 'ARS database',
        ['PostgreSQL 16 · competition records, revision checks, frozen snapshots and audit rows.',
         'A live rebuild reads committed card values, entry statuses and match outcomes.'],
        1088, 1320, 952, 156, GOLD, 'class')
    p.items[-1]['style'] = 'shape=cylinder3;boundedLbl=1;backgroundOutline=1;size=14;' + p.items[-1]['style']
    link(p, 'data', 'entities', 'maps rows to domain objects', ((450/1964, 1), 'T'), 'use')
    link(p, 'data', 'db', 'UnitOfWork · parameterized SQL', ((1514/1964, 1), 'T'), 'call')
    return p


def deployment():
    p = sheet('Deployment', 'Four-tier deployment / artifacts and recovery',
              'Only the web server accepts browser traffic. The two application servers run the same service. The primary, hot standby and backup store are separate hosts.',
              2260, 1520, 'communication_path')

    def device(cid, name, x, y, w, h, fill=BLUE):
        container(p, cid, '«device»', name, x, y, w, h, fill, 'node')

    def runtime(cid, name, parent, w, h):
        container(p, cid, '«executionEnvironment»', name, 18, 64, w, h, '#ffffff', 'node', parent)

    def artifact(cid, name, parent, x, y, w, h, lines):
        box(p, cid, '«artifact»', name, lines, x, y, w, h, GOLD, 'artifact', parent)

    def path(src, dst, label, start, end, points=None):
        # draw.io rotates the cube's local ports with direction=south.
        link(p, src, dst, label, [(y, 1-x) for x, y in (start, end)], 'assoc', points)

    for label, x, w in [('1 · CLIENT / BROWSER', 24, 350), ('2 · WEB / DMZ', 520, 372),
                        ('3 · APPLICATION / BUSINESS', 1080, 420), ('4 · DATABASE / RESTRICTED NETWORK', 1680, 520)]:
        section(p, label, x, 98, w)

    for i, (key, name) in enumerate([('a1', 'Results office computer'), ('a2', 'Scorer tablet'),
                                     ('a3', 'Judge device'), ('a4', 'Venue screen / viewer device')]):
        y = 152 + i*319
        device(key, f'{key.upper()} · {name}', 24, y, 350, 256)
        runtime(key+'_browser', 'Web browser', key, 310, 168)
        box(p, key+'_view', '«view»', CLIENTS[key][0],
            ['Public lookup and SSE only.' if key == 'a4' else 'Operator session over HTTPS.'],
            16, 62, 276, 88, BLUE, 'class', key+'_browser')
        path(key, 'web', 'HTTPS 443 · SSE' if key == 'a4' else 'HTTPS 443', PORTS['R'], (0, (128+319*i)/1213))

    device('web', 'Web server / reverse proxy', 520, 152, 372, 1213, GOLD)
    runtime('nginx', 'Nginx', 'web', 332, 1124)
    artifact('web_artifact', 'ars-web-client', 'nginx', 18, 74, 294, 176,
             ['HTML, CSS and JavaScript for all four clients. Browsers interpret the files; no installed ARS artifact.'])
    box(p, 'web_security', '«firewall»', 'Public edge',
        ['HTTPS 443 only · HSTS and CSP', 'Rate-limit Public requests.', 'Cap open SSE streams at 2,000.', 'No client can reach the internal network directly.'],
        18, 300, 294, 200, PALE, 'class', 'nginx')
    box(p, 'web_routes', '«reverse proxy»', 'Operator and Public routes',
        ['Route /api and text/event-stream to either healthy ars-server.', 'Require Access before serving even a cached published snapshot.', 'Public: no downloads.'],
        18, 550, 294, 218, PALE, 'class', 'nginx')
    box(p, 'web_sse', '«transport»', 'Live boards',
        ['Forward numbered events to ViewerSession. Reconnect through Access for a fresh full round if a stream breaks.'],
        18, 822, 294, 190, PALE, 'class', 'nginx')

    for i, key in enumerate(('app1', 'app2')):
        y = 152 + i*642
        device(key, f'Application server {i+1}', 1080, y, 420, 571, PALE)
        runtime(key+'_runtime', 'Application runtime', key, 380, 484)
        artifact(key+'_artifact', 'ars-server', key+'_runtime', 18, 64, 342, 198,
                 ['ARSService · Access, controls, policies, repositories and UnitOfWork.',
                  'EntryFileReader · ResultExportWriter', '40 operator workers; SQL pools: 20 operator and 10 Public.'])
        box(p, key+'_session', '«shared sessions»', 'SessionService',
            ['Stateless instances validate the same session. Lock ID and source for 15 min after five failures in 15 min.',
             'CSRF token, SameSite and escaped output. Repositories bind SQL parameters.'],
            18, 286, 342, 172, BLUE, 'class', key+'_runtime')
        path('web', key, '/api · SSE', (1, (y+285.5-152)/1213), PORTS['L'])

    device('primary', 'Database server · primary', 1680, 152, 454, 445, GOLD)
    runtime('postgres', 'PostgreSQL 16', 'primary', 414, 358)
    artifact('database', 'ARS database', 'postgres', 18, 60, 374, 126,
             ['Domain and audit tables, frozen publications, WAL and commit notifications.', 'max_connections = 80 total.'])
    box(p, 'db_firewall', '«firewall»', 'Database allowlist',
        ['TCP 5432: application servers and designated replication / recovery hosts only.'],
        18, 206, 374, 124, BLUE, 'class', 'postgres')
    device('standby', 'Standby server', 1680, 710, 454, 388, GOLD)
    runtime('standby_pg', 'PostgreSQL 16 · hot standby', 'standby', 414, 300)
    artifact('standby_db', 'ARS database replica', 'standby_pg', 18, 58, 374, 90, ['Read-only until promotion.'])
    artifact('restore', 'ars-restore', 'standby_pg', 18, 166, 374, 114,
             ['Replay base + WAL to recovery_target_time for PITR. Promote, test a write and repoint both instances.'])
    device('backup', 'Backup store · separate host', 1680, 1200, 454, 220, GOLD)
    artifact('base_backup', 'Base backups', 'backup', 16, 68, 200, 128, ['Daily, before competition.'])
    artifact('wal_archive', 'WAL archive', 'backup', 228, 68, 206, 128, ['Completed segments.', 'archive_timeout = 4 min.'])
    path('app1', 'primary', 'SQL · 5432', (1, 164/571), (0, 164/445))
    path('app2', 'primary', 'SQL · 5432', (1, 164/571), (0, 360/445), [(1578, 958), (1578, 512)])
    path('primary', 'standby', 'asynchronous WAL stream', PORTS['B'], PORTS['T'])
    path('primary', 'backup', 'base + WAL', PORTS['R'], PORTS['R'], [(2192, 374), (2192, 1310)])
    path('backup', 'standby', 'restore base + replay archived WAL', PORTS['T'], PORTS['B'])
    text(p, '<b>Recovery targets:</b> RPO ≤ 5 min, RTO ≤ 30 min. After restore, A1 checks device receipts in RecoveryCheckUI. Affected rounds remain frozen until cleared; no automatic overwrite.', 24, 1440, 2200, 50)
    return p


SCHEMA_TABLES = [
    (0, 0, 'tournament', ['id uuid PK', 'name text · venue text', 'start_date date · end_date date'],
     ['CHECK (start_date <= end_date)']),
    (0, 1, 'event', ['id uuid PK', 'tournament_id uuid FK → tournament.id', 'division division · gender event_gender', 'age_class age_class · type event_type · status event_status', 'substitution_deadline timestamptz?'],
     ['UQ (tournament_id, division, gender, age_class, type)', 'age_class: Open | U21 | U18 | U15 | 50+.', 'Open Team or Mixed Team event needs substitution_deadline.']),
    (0, 2, 'round', ['id uuid PK', 'event_id uuid FK → event.id', 'kind round_kind · stage text?', 'distance_m smallint · end_count smallint · arrows_per_end smallint'],
     ['Positive distance, end count and arrows per end.']),
    (0, 3, 'match', ['id uuid PK', 'round_id uuid FK → round.id', 'match_no text · status match_status · outcome match_outcome?', 'entry_a uuid FK → entry.id', 'entry_b uuid? FK → entry.id', 'winner_id uuid? FK → entry.id', 'review_required boolean · bye_notice text?'],
     ['UQ (round_id, match_no); distinct contestants.', 'Winner must be a contestant. A bye has one entry, a bye_notice and no cards.', 'review_required informs UC-08/09 previews only; it does not block publication.']),
    (1, 0, 'member_association', ['code text PK', 'name text'], []),
    (1, 1, 'athlete', ['id uuid PK', 'association_code text FK → member_association.code', 'athlete_no text · name text · gender athlete_gender'],
     ['UQ (association_code, athlete_no)']),
    (1, 2, 'entry', ['id uuid PK', 'event_id uuid FK → event.id', 'entry_no text · status entry_status · status_note text?'],
     ['UQ (event_id, entry_no)', 'Withdrawn or Disqualified requires a nonblank status_note.']),
    (1, 3, 'entry_member', ['entry_id uuid FK → entry.id', 'athlete_id uuid FK → athlete.id', 'notice_received_at timestamptz?'],
     ['PK (entry_id, athlete_id)', 'One athlete for Individual, three for Team, two for Mixed Team.', 'UC-02 checks one age class per athlete per tournament across entries and substitutions.', 'Audit the written notice time and both members on substitution.']),
    (2, 0, 'user', ['id uuid PK', 'name text · role user_role'], ['Role: ResultsManager, Scorer or Judge.']),
    (2, 1, 'scorecard', ['card_no text PK', 'round_id uuid FK → round.id', 'entry_id uuid FK → entry.id · match_id uuid? FK → match.id',
                          'assigned_to uuid FK → user.id · entered_by uuid? FK → user.id', 'verified_by uuid? FK → user.id', 'target_butt integer · position position_code · detail detail_code',
                          'card_pair card_pair · status card_status · revision integer', 'written_total smallint? · written_10s smallint?', 'written_xs smallint? · written_9s smallint?',
                          'athlete_signed boolean · scorer_signed boolean', 'paper_evidence jsonb? · void_reason text?'],
     ['UQ NULLS NOT DISTINCT (round_id, entry_id, match_id)', 'UQ (round_id, target_butt, detail, position)', 'A/B only in AB; C/D only in CD.',
      'Verifier must differ from the recorded enterer.', 'Void requires a nonblank void_reason; otherwise NULL.']),
    (2, 2, 'end', ['id uuid PK', 'card_no text? FK → scorecard.card_no', 'ranking_entry_id uuid? FK → ranking_entry.id', 'end_no smallint · kind end_kind'],
     ['Exactly one owner: a card, or the tied ranking row for a cutoff shoot-off.', 'UQ (card_no, kind, end_no); UQ (ranking_entry_id, end_no).', 'Totals and set points are derived.']),
    (2, 3, 'arrow', ['id uuid PK', 'end_id uuid FK → end.id', 'seq smallint · value arrow_value?', 'forfeited boolean · closest_rank smallint?', 'judge_initials text?'],
     ['UQ (end_id, seq); NULL is unentered, not M.', 'Require judge initials for a forfeited arrow; retain its original value.']),
    (2, 4, 'correction', ['id uuid PK', 'arrow_id uuid FK → arrow.id', 'approved_by uuid FK → user.id', 'reason text · old_value arrow_value · new_value arrow_value', 'corrected_at timestamptz'],
     ['One changed verified arrow per record; approved by a judge.']),
    (3, 0, 'ranking', ['id uuid PK', 'event_id uuid FK → event.id', 'kind ranking_kind · status ranking_status · version integer',
                         'source_ranking_id uuid? FK → ranking.id', 'published_at timestamptz? · snapshot jsonb? · pdf bytea?'],
     ['UQ (event_id, kind, version); version > 0.', 'Published implies Official and immutable snapshot and PDF.', 'Final is created Official and published together; its source is the Qualification version of the same event. Qualification has no source ranking.', 'Qualification cutoffResolved is derived, not stored.']),
    (3, 1, 'ranking_entry', ['id uuid PK', 'ranking_id uuid FK → ranking.id · entry_id uuid FK → entry.id',
                              'rank integer? · total integer? · tens smallint?', 'xs smallint? · nines smallint? · status row_status?'],
     ['UQ (ranking_id, entry_id); tied ranks permitted.', 'A status-only row has no rank, total, counts or counted cards.']),
    (3, 2, 'ranking_entry_card', ['ranking_entry_id uuid FK → ranking_entry.id', 'card_no text FK → scorecard.card_no', 'card_revision integer'],
     ['PK (ranking_entry_id, card_no)', 'Only eligible Verified card revisions can contribute.']),
    (3, 3, 'audit_entry', ['id bigint PK', 'actor_id uuid FK → user.id', 'action text · target_ref text', 'old_value jsonb? · new_value jsonb?', 'recorded_at timestamptz'],
     ['Design only: append atomically with the domain change (BR-00).']),
]


def schema():
    p = sheet('Database schema', 'PostgreSQL 16  /  Domain and audit tables',
              'PK = primary key. FK → referenced column. UQ = unique. ? = nullable. Lines show selected foreign keys; all references are named in the tables. '
              'Colour groups: competition, participants, scorecards and corrections, rankings and audit.', 2090, 1740)
    for c, r, name, rows, keys in SCHEMA_TABLES:
        classifier(p, name, 'PostgreSQL table', rows, keys, 24 + 492*c, [104, 410, 766, 1072, 1378][r],
                   465, 316 if r == 1 else 266, BLUE if c%2 else PALE, table=True)
    for child, parent in [('event','tournament'), ('round','event'), ('match','round'), ('athlete','member_association'),
                          ('entry_member','entry'), ('scorecard','user'), ('end','scorecard'), ('arrow','end'),
                          ('correction','arrow'), ('ranking_entry','ranking'), ('ranking_entry_card','ranking_entry')]:
        link(p, child, parent, 'FK', ('T', 'B'), 'fk')
    link(p, 'ranking', 'ranking', 'FK', ((1, .25), (1, .75)), 'fk', [(2030, 171), (2030, 304)])
    text(p, 'Lock order where applicable: event, match, then cards by number. Recheck before writing. Commit automatic closure, its cause and audit together. Read PDF and CSV from the frozen ranking snapshot.', 24, 1662, 1920, 40)
    return p


def entity_component_map():
    p = sheet('Entity ownership', 'Entity ownership by component',
              'Packages group the domain entities by the component responsible for them. Dashed arrows show read-only access, not ownership.', 2640, 1580)
    groups = [
        ('Setup', 24, 110, 972, 630, {
            'Tournament': (40, 236, 230), 'Event': (380, 222, 230), 'Round': (720, 229, 220),
            'MemberAssociation': (40, 630, 230), 'Athlete': (40, 450, 230), 'Entry': (380, 450, 230)}),
        ('Ranking and matches', 1110, 110, 1010, 630, {
            'Match': (1150, 330, 320), 'Ranking': (1560, 175, 230),
            'RankingEntry': (1550, 420, 250), 'Correction': (1870, 420, 210)}),
        ('Scoring', 1110, 800, 830, 530, {
            'Scorecard': (1150, 840, 370), 'End': (1700, 998, 220), 'Arrow': (1700, 1180, 220)}),
        ('Access', 1110, 1390, 450, 160, {'User': (1180, 1440, 300)}),
    ]
    bounds, packages = {}, {}
    for title, x, y, w, h, members in groups:
        tab = 200 if title == 'Ranking and matches' else 100
        package = p.vertex(title, x, y, w, h, f'tabWidth={tab};tabHeight=28;fontSize=15;spacingLeft=8;spacingTop=-4;'
                           'fillColor=#fafcfb;', kind='package', meta={'name': title, 'members': sorted(members)})
        for name, (left, top, width) in members.items():
            height = klass(p, name, 'entity', name, ENTITIES[name].attributes, left, top, w=width)
            p.items[-1]['parent'] = package
            bounds[name] = left, top, width, height
        packages[title] = package

    # Absolute endpoints keep the segments orthogonal, even between boxes of different heights.
    routes = {
        'includes': ('▶', (270, 288), (380, 288)),
        'consists of': ('▶', (610, 288), (720, 288)),
        'accepts': ('▼', (495, 354), (495, 450)),
        'registers': ('▲', (155, 630), (155, 540)),
        'is formed by': ('◀', (380, 495), (270, 495)),
        'schedules': ('▶', (940, 340), (1150, 340)),
        'is contested by': ('◀', (1150, 380), (1030, 380), (1030, 470), (610, 470)),
        'is won by': ('◀', (1150, 410), (1070, 410), (1070, 500), (610, 500)),
        'records': ('◀', (1220, 840), (1220, 610), (495, 610), (495, 540)),
        'is shot in': ('▲', (1495, 840), (1495, 240), (940, 240)),
        'scores': ('▲', (1350, 840), (1350, 448)),
        'counts': ('▼', (1590, 552), (1590, 950), (1520, 950)),
        'records cutoff shoot-off': ('▼', (1740, 552), (1740, 998)),
        'corrects': ('▼', (1980, 524), (1980, 1239), (1920, 1239)),
        'approves': ('▲', (1480, 1478), (2050, 1478), (2050, 524)),
        'is assigned': ('▲', (1240, 1440), (1240, 1140)),
        'enters': ('▲', (1340, 1440), (1340, 1140)),
        'verifies': ('▲', (1440, 1440), (1440, 1140)),
        'ranks': ('◀', (1560, 190), (420, 190), (420, 222)),
        'uses qualification source': ('▶', (1615, 175), (1615, 145), (1740, 145), (1740, 175)),
        'lists': ('▼', (1675, 293), (1675, 420)),
        'places': ('◀', (1550, 529), (610, 529)),
        ('Scorecard', 'End'): ('▶', (1520, 1050), (1700, 1050)),
        ('End', 'Arrow'): ('▼', (1810, 1102), (1810, 1180)),
    }

    def port(name, point):
        x, y, w, h = bounds[name]
        return ((point[0]-x)/w, (point[1]-y)/h)

    for rel in RELATIONS:
        key = (rel.source, rel.target) if rel.name == 'contains' else rel.name
        marker, *points = routes[key]
        label = f'{rel.name} {marker} · {rel.source_mult} : {rel.target_mult}'
        ports = (port(rel.source, points[0]), port(rel.target, points[-1]))
        link(p, rel.source, rel.target, label, ports, 'owns' if rel.kind == 'composition' else 'assoc', points[1:-1])
        length = sum(abs(x-a)+abs(y-b) for (x, y), (a, b) in zip(points, points[1:]))
        # Keep multiplicities near the ends, beyond the whole's composition diamond.
        p.items[-1]['labels'] = [('', -1 + (50 if rel.kind == 'composition' else 34)/length), ('', 1-34/length)]
    p.edge('{xor}', 'dashed=1;endArrow=none;labelBackgroundColor=#ffffff;', sp=(1660, 1050), tp=(1740, 945),
           points=[(1660, 945)], kind='line')

    for name, x, y, body in [
        ('Live scores', 40, 870, 'LiveScoreCoordinator rebuilds eligible rows from entries, cards and match outcomes.'),
        ('Publication', 2260, 235, 'PublicationCoordinator reads eligible sources and delegates publication to RankingControl.'),
        ('Lookup', 2260, 465, 'LookupCoordinator in Publication reads frozen snapshots only.'),
    ]:
        box(p, name, '«component»', name, [body], x, y, 350, 130, BLUE)
        icon(p, name, 350)
    link(p, 'Publication', packages['Ranking and matches'], 'read only', ('L', (1, 190/630)), 'use')
    link(p, 'Lookup', packages['Ranking and matches'], 'read only', ('L', (1, 420/630)), 'use')
    link(p, 'Live scores', packages['Setup'], 'read only', ('T', (191/972, 1)), 'use')
    link(p, 'Live scores', packages['Scoring'], 'read only', ((1, 90/130), (0, 160/530)), 'use')
    link(p, 'Live scores', packages['Ranking and matches'], 'read only', ((1, 30/130), (0, 590/630)), 'use',
         points=[(1050, 900), (1050, 700)])
    p.vertex('<b>Persistence</b><br>Eight repositories, UnitOfWork and AuditEntry are persistence mechanisms, '
             'not additional domain entities.', 40, 1100, 840, 110, 'fontSize=15;spacingTop=14;', kind='note')
    return p


def build():
    class_pages = [entities(), controls(), boundaries()]
    return [(OUT / 'client-structure', [client_structure()]),
            (OUT / 'entity-component-map', [entity_component_map()]),
            (OUT / 'preliminary-architecture', [subsystem()]),
            (OUT / 'improved-architecture', [subsystem(evaluated=True)]),
            (OUT / 'task-architecture', [tasks()]),
            (OUT / 'design-classes', class_pages),
            (OUT / 'packages', [packages(class_pages)]),
            (OUT / 'components', [components()]),
            (OUT / 'deployment', [deployment()]),
            (OUT / 'database-schema', [schema()])]
