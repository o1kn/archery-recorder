"""COMET design views. Coordinates describe the printed layout, not execution order."""
import re
from html import escape
from pathlib import Path

from diagram_lib import ACCENT, FONT, INK, Page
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


def box(p, cid, tag, name, lines, x, y, w, h, fill=PALE, kind='component'):
    label = (f'<span style="font-size:11px;color:{ACCENT}"><b>{tag}</b></span><br>'
             f'<span style="font-size:17px"><b>{name}</b></span><hr>' + '<br>'.join(lines))
    return p.vertex(label, x, y, w, h, 'rounded=0;html=1;whiteSpace=wrap;align=left;verticalAlign=middle;'
                    f'spacingLeft=12;spacingRight=12;fontSize=13;fillColor={fill};strokeColor={INK};{FONT}', cid=cid,
                    kind=kind, meta={'name': name, 'stereotype': tag.replace('«', '').replace('»', ''),
                                     'body': plain('\n'.join(lines))})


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


def subsystem():
    p = sheet('Subsystem structuring', 'Preliminary architecture',
              'The eleven interactions share browser views, server controls and persistent records.', 1440, 582)
    box(p, 'views', '«presentation»', 'Browser views', ['A1: setup, entries and publication', 'A2: assigned score entry', 'A3: verification and correction', 'A4: live scoreboard and lookup'], 24, 132, 320, 142)
    box(p, 'app', '«application»', 'Request handling', ['Authenticate and check the role.', 'Scope Scorer writes to assigned cards.'], 535, 132, 320, 142)
    box(p, 'uc', '«application»', 'Use-case controls', ['Setup, scoring, verification and ranking', 'Correction, publication and lookup'], 1050, 132, 360, 142)
    box(p, 'docs', '«file boundaries»', 'Entry and result files', ['EntryFileReader reads supplied entries.', 'ResultExportWriter produces PDF and CSV.'], 24, 390, 320, 142)
    box(p, 'store', '«persistence»', 'Domain records', ['Scorecards, corrections and audit history', 'Official and published ranking versions'], 535, 390, 320, 142)
    box(p, 'policy', '«domain logic»', 'Calculation policies', ['Validate entries, rounds and assignments.', 'Calculate scores, seeds and final rankings.'], 1050, 390, 360, 142)
    link(p, 'views', 'app', 'command / query')
    link(p, 'app', 'uc', 'dispatch')
    link(p, 'uc', 'policy', 'evaluate', ('B', 'T'))
    link(p, 'uc', 'store', 'read / write', ((.25, 1), 'T'), points=[(1140, 346), (695, 346)])
    link(p, 'uc', 'docs', 'import / export', ((.1, 1), 'T'), points=[(1086, 310), (184, 310)])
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
              'Fourteen domain classes and one design-only audit record. Selected associations are shown; the analysis class diagram gives the complete graph.', 1760, 1370)
    rows = [
        [('Tournament', 'covers(date: Date): Boolean'), ('Event', ['revise(details: EventDetails, rounds: RoundSpec[*]): void', 'open(): void']), ('Round', 'isMatchPlay(): Boolean'), ('Match', 'finalize(winner: EntryId, outcome: Outcome): void')],
        [('MemberAssociation', 'identifies(code: String): Boolean'), ('Athlete', 'matches(number: String): Boolean'), ('Entry', 'replaceMember(outgoing: AthleteId, replacement: AthleteId, noticeTime: DateTime): void'), ('Scorecard', 'verify(judge: UserId): void')],
        [('User', 'hasRole(role: Role): Boolean'), ('Correction', 'apply(arrow: ArrowNo): void'), ('Arrow', 'scoredValue(): Integer'), ('End', 'sumArrows(): Integer')],
        [('AuditEntry', 'changes(): ChangeSet'), ('Ranking', 'makeOfficial(): void'), ('RankingEntry', 'isRanked(): Boolean')],
    ]
    positions = {}
    for r, row in enumerate(rows):
        for c, (name, op) in enumerate(row):
            positions[name] = (c, r)
            audit = name == 'AuditEntry'
            attrs = ['actor: UserId', 'recordedAt: DateTime', 'action: Text', 'targetRef: Text', 'oldValue, newValue: Text [0..1]'] if audit else ENTITIES[name].attributes
            classifier(p, name, 'design record' if audit else 'entity', attrs, op if isinstance(op, list) else [op],
                       24 + 442*c, [104, 383, 802, 1036][r], 355, [193, 331, 160, 180][r], GOLD if audit else PALE)
    directions = {(1, 0): ('▶', ('R', 'L')), (-1, 0): ('◀', ('L', 'R')),
                  (0, 1): ('▼', ('B', 'T')), (0, -1): ('▲', ('T', 'B'))}
    for rel in RELATIONS:
        if rel.source == rel.target == 'Ranking':
            link(p, 'Ranking', 'Ranking', f'{rel.name} · {rel.source_mult} : {rel.target_mult}',
                 ((.18, 1), (.82, 1)), 'assoc', [(530, 1290), (757, 1290)])
            continue
        sx, sy = positions[rel.source]
        tx, ty = positions[rel.target]
        direction = directions.get((tx-sx, ty-sy))
        if direction:  # Longer connectors belong on the full analysis diagram.
            marker, sides = direction
            label = f'{rel.name} {marker} · {rel.source_mult} : {rel.target_mult}'
            link(p, rel.source, rel.target, label, sides, 'owns' if rel.kind == 'composition' else 'assoc')
    return p


def controls():
    p = sheet('2 · Control and algorithm design', 'Design classes  /  Controllers and policies',
              'Seven coordinators and three state-dependent controls. A dashed arrow is a dependency. A hollow triangle marks specialization.', 2030, 1810)
    xs = [24, 504, 1030, 1540]
    for x, title in zip(xs, ['USE-CASE COORDINATORS', 'COLLABORATORS', 'STATE-DEPENDENT CONTROLS', 'POLICIES / ALGORITHMS']): section(p, title, x, 101, 420)
    rows = [
        ('EventConfigCoordinator', 'UC-01', ['saveEvent(details: EventDetails, rounds: RoundSpec[*]): EventId', 'reviseEvent(event: EventId, details: EventDetails, rounds: RoundSpec[*]): EventId', 'openEvent(event: EventId): EventStatus'], 'RuleValidator', 'business logic', ['validate(event: EventDetails, rounds: RoundSpec[*], existing: EventId [0..1]): Issues', 'checkOpen(event: EventDetails): Issues']),
        ('EntryCoordinator', 'UC-02', ['checkEntries(rows: Row[*]): EntryCheck', 'saveEntries(rows: ConfirmedRow[*]): EntryId[*]', 'substitute(team, outgoing, replacement, noticeTime): Receipt'], 'EntryValidator', 'business logic', ['validate(rows: Row[*], event: EventId, existing: AthleteView[*]): EntryCheck', 'checkSubstitution(team, outgoing, replacement, noticeTime, deadline, cards): Issues']),
        ('ScorecardSetupCoordinator', 'UC-03', ['loadRound(round: RoundId): RoundSheet', 'recordPairings(round: RoundId, pairings: Pairing[*]): MatchId[*]', 'recordBye(match: MatchId, entry: EntryId, byeNotice: Text): void', 'createCards(round: RoundId, assignments: Assignment[*]): CardId[*]'], 'AssignmentValidator', 'business logic', ['check(round: RoundId, proposed: Assignment[*], issued: Placement[*]): Issues', 'checkPairings(round: RoundId, pairings: Pairing[*]): Issues', 'checkBye(match: MatchId, entry: EntryId, byeNotice: Text): Issues']),
        ('CorrectionCoordinator', 'UC-08', ['preview(change: ArrowChange): Impact', 'apply(change: ArrowChange, impact: Impact): Receipt'], 'ImpactAnalyzer', 'algorithm', ['analyze(change: ArrowChange): Impact', 'recheck(impact: Impact): Boolean']),
        ('PublicationCoordinator', 'UC-09', ['preview(event: EventId, kind: RankingKind): Preview', 'publish(approved: Preview): RankingRef'], 'FinalRankingCalculator', 'algorithm', ['compile(qualification: RankingRef, matches: MatchId[*]): RankingRow[*]']),
        ('LookupCoordinator', 'UC-10', ['find(criteria: LookupCriteria): RankingRef[*]', 'detail(version: RankingRef): RankingView', 'export(version: RankingRef, format: Format): FileRef'], 'IRankingRepository', 'interface', ['findPublished(criteria: LookupCriteria): RankingRef[*]', 'readPublished(version: RankingRef): RankingView']),
        ('LiveScoreCoordinator', 'UC-11', ['subscribe(event: EventId, round: RoundId): ScoreFeed', 'cardChanged(card: CardId, revision: Integer)', 'unsubscribe(feed: ScoreFeed)'], 'LiveScoreboard', 'algorithm', ['build(cards: CardRef[*]): ScoreRow[*]'])]
    actor = {'UC-08': 'A3', 'UC-10': 'A1, A4', 'UC-11': 'A4'}
    for i, (n, uc, ops, peer, tag, other_ops) in enumerate(rows):
        y = 145 + 207*i
        classifier(p, n, 'coordinator', [], ops, xs[0], y, 400, 155,
                   trace=actor.get(uc, 'A1')+' · '+uc)
        classifier(p, peer, tag, [], other_ops, xs[1], y, 405, 155, BLUE)
        link(p, n, peer, kind='use')
    # UC-03: the setup coordinator asks the two state-dependent controls to create matches and cards.
    link(p, 'ScorecardSetupCoordinator', 'ScorecardControl', 'issue', ports=((.88, 0), (0, .93)), kind='use',
         points=[(376, 533), (958, 533), (958, 415)])
    link(p, 'ScorecardSetupCoordinator', 'MatchControl', 'recordPairing · recordBye · markReady', ports=((.96, 1), (0, .5)), kind='use',
         points=[(408, 740), (978, 740), (978, 1041)])
    def c(name, tag, col, y, h, attrs, ops, abstract=False, trace=''):
        classifier(p, name, tag, attrs, ops, xs[col], y, 410, h, PALE if col == 2 else BLUE, abstract, trace=trace)
    c('ScorecardControl', 'state dependent control', 2, 145, 290, ['state: ScorecardState'],
      ['saveDraft(card: CardId, values: CardValues, expectedVersion: Integer): CardRef', 'submit(card: CardId, values: CardValues, expectedVersion: Integer): CardRef',
       'verify(card: CardId, expectedVersion: Integer): CardRef', 'returnCard(card: CardId, reason: Text, expectedVersion: Integer): CardRef',
       'hold(card: CardId, reason: Text, expectedVersion: Integer): CardRef', 'release(card: CardId, expectedVersion: Integer): CardRef',
       'enterDecidedValue(card, arrow, value, expectedVersion): CardRef',
       'issue(entry: EntryId, round: RoundId, match: MatchId [0..1], scorer: UserId, placement: Placement): CardId'], trace='A1 · UC-03   |   A2 · UC-04   |   A3 · UC-05')
    c('AuthorizationPolicy', 'business logic', 3, 145, 86, [], ['mayVerify(user: UserId, card: CardRef): Boolean'])
    c('ScoreCalculator', 'algorithm', 3, 250, 110, [], ['calculate(values: CardValues): Totals', 'reconcile(card: CardRef, paper: PaperFigures): Totals'])
    c('RankingControl', 'state dependent control', 2, 500, 235, ['state: RankingState'],
      ['compute(event: EventId, entries: EntryId[*]): RankingRef', 'finalize(ranking: RankingRef, inputs: SourceVersions): RankingRef',
       'recordCutoff(ranking: RankingRef, sides: ShootOffSide[2..*]): ShootOffOrder', 'nextVersion(ranking: RankingRef): RankingRef'], trace='A3 · UC-06, UC-08')
    c('RankingCalculator', 'algorithm', 3, 480, 112, [], ['rank(cards: CardRef[*], entries: EntryId[*], round: RoundId): RankingRow[*]'])
    c('SeedCalculator', 'algorithm', 3, 622, 102, [], ['seed(entries: EntryId[*], cards: CardRef[*]): Seed[*]'])
    c('ShootOffComparator', 'algorithm', 3, 770, 115, [], ['compare(sides: ShootOffSide[2..*]): ShootOffOrder'], trace='F-13 · UC-06, UC-07')
    c('MatchControl', 'state dependent control', 2, 914, 255, ['state: MatchState'],
      ['open(id: MatchId): MatchView', 'recordTieEnds(id: MatchId, sides: ShootOffSide[2]): Outcome',
       'recordForfeit(id: MatchId, winner: EntryId): Outcome', 'finalize(id: MatchId): Outcome',
       'readOutcomes(matches: MatchId[*]): Outcome[*]', 'flagForReview(id: MatchId): void',
       'recordPairing(round: RoundId, matchNo: String, entries: EntryId[1..2]): MatchId', 'recordBye(id: MatchId, entry: EntryId, byeNotice: Text): Outcome',
       'markReady(id: MatchId, cards: CardId[2]): void'], trace='A1 · UC-03   |   A3 · UC-07, UC-08')
    decide = ['decide(a: CardRef, b: CardRef): Outcome']
    c('MatchScoringPolicy', 'abstract algorithm', 3, 950, 130, [], decide, True)
    classifier(p, 'SetSystemPolicy', 'algorithm', [], decide, 1445, 1175, 255, 100, BLUE)
    classifier(p, 'CumulativeScorePolicy', 'algorithm', [], decide, 1730, 1175, 270, 100, BLUE)
    for src, dst, exit_y in [('ScorecardControl', 'AuthorizationPolicy', .18), ('ScorecardControl', 'ScoreCalculator', .55),
                             ('RankingControl', 'RankingCalculator', .26), ('RankingControl', 'SeedCalculator', .78)]:
        link(p, src, dst, ports=((1, exit_y), 'L'), kind='use')
    link(p, 'RankingControl', 'ShootOffComparator', 'F-09 cutoff tie → F-13', ports=((1, .94), (0, .27)), kind='use')
    link(p, 'MatchControl', 'ShootOffComparator', 'F-13 match tie', ports=((1, .12), (0, .73)), kind='use')
    link(p, 'MatchControl', 'MatchScoringPolicy', 'F-11 / F-12', ports=((1, .55), 'L'), kind='use')
    text(p, '<b>Types:</b> operations take identifiers (EventId, EntryId, MatchId, CardId, RoundId), versioned references (CardRef, RankingRef) or value objects; none passes or returns a domain entity.', 24, 1585, 1940, 36)
    for sub, target in [('SetSystemPolicy', .25), ('CumulativeScorePolicy', .78)]:
        link(p, sub, 'MatchScoringPolicy', ports=('T', (target, 1)), kind='general')
    text(p, '<b>Verification:</b> Judge role; verifier must differ from the recorded enterer. F-05 reconciles electronic and paper records; F-06 uses both signed paper scorecards.', 24, 1625, 1940, 36)
    text(p, '<b>Cutoff:</b> on unpublished Official Qualification only. F-13 orders sides by score, then closest arrows. Repeat remaining ties; absence at announcement forfeits. Qualification scores do not change.', 24, 1665, 1940, 36)
    text(p, '<b>Correction:</b> start the next Provisional Qualification when affected. Show affected-match flags in UC-08/09 previews only; outcomes stand. Report affected published Final as outdated; recompile at republication.', 24, 1705, 1940, 36)
    text(p, '<b>Publication:</b> require cutoff-resolved Official Qualification. Final additionally requires all contested matches Finalized and all byes recorded. Compile Final in memory; save it as Official only when publishing.', 24, 1745, 1940, 36)
    return p


def boundaries():
    p = sheet('3 · Boundaries and contracts', 'Design classes  /  Boundaries and interfaces',
              'Browser views call authenticated application interfaces. File modules run inside the application server.', 1770, 1300)
    for x, label in [(24, 'ACTOR-FACING BOUNDARY CLASSES'), (937, 'PROVIDED INTERFACES AND ADAPTERS')]: section(p, label, x, 100, 750)
    uis = [
        ('EventConfigUI', 'A1 · UC-01', 'save(details: EventDetails): EventId', 'ICommand'),
        ('EntryListUI', 'A1 · UC-02', 'import(file: FileRef): EntryCheck', 'ICommand'),
        ('ScorecardSetupUI', 'A1 · UC-03', 'create(plan: AssignmentPlan): CardId[*]', 'ICommand'),
        ('PublicationUI', 'A1 · UC-09', 'approve(preview: Preview): RankingRef', 'ICommand'),
        ('LookupUI', 'A1, A4 · UC-10', 'detail(version: RankingRef): RankingView', 'IRankingRead'),
        ('ScoreboardUI', 'A4 · UC-11', 'subscribe(event: EventId, round: RoundId): ScoreFeed', 'IScoreFeed'),
        ('ScoreEntryUI', 'A2 · UC-04', 'submit(card: CardId, values: CardValues, expectedVersion: Integer): CardRef', 'ICommand'),
        ('VerificationUI', 'A3 · UC-05', 'verify(card: CardId, expectedVersion: Integer): CardRef', 'ICommand'),
        ('RankingUI', 'A3 · UC-06', 'finalize(ranking: RankingRef): RankingRef', 'ICommand'),
        ('MatchResultUI', 'A3 · UC-07', 'finalize(id: MatchId): Outcome', 'ICommand'),
        ('CorrectionUI', 'A3 · UC-08', 'preview(change: ArrowChange): Impact', 'ICommand'),
        ('LoginUI', 'A1, A2, A3', 'login(credentials: Credentials): SessionRef', 'ISession')]
    for i, (n, actor, op, port) in enumerate(uis):
        classifier(p, n, 'boundary', ['requires: '+port], [op], 24+429*(i%2), 145+160*(i//2), 397, 137, trace=actor)
    contracts = [
        ('ICommand', 'CommandGateway', ['submit(c: Command): Receipt'], 'application service'),
        ('IRankingRead', 'LookupCoordinator', ['find(criteria: LookupCriteria): RankingRef[*]', 'detail(version: RankingRef): RankingView', 'export(version: RankingRef, format: Format): FileRef'], 'coordinator'),
        ('ISession', 'SessionService', ['login(credentials: Credentials): SessionRef'], 'application service'),
        ('IScoreFeed', 'LiveScoreCoordinator', ['subscribe(event: EventId, round: RoundId): ScoreFeed', 'unsubscribe(feed: ScoreFeed)'], 'coordinator'),
        ('IEntryFile', 'EntryFileReader', ['readRows(file: FileRef): Row[*]'], 'file boundary'),
        ('IExport', 'ResultExportWriter', ['write(snapshot: RankingView, format: Format): FileRef'], 'file boundary')]
    for i, (iface, impl, ops, role) in enumerate(contracts):
        y = 145 + i*121
        classifier(p, iface, 'interface', [], ops, 937, y, 344, 109, BLUE)
        classifier(p, impl, role, [], ops, 1397, y, 345, 109)
        link(p, impl, iface, '«realize»', ('L', 'R'), kind='realize')
    text(p, 'ScoreEntryUI identifies an assigned card by its paper code and saves drafts using the expected version. Worklists read current records on open or reload.', 24, 1090, 1700, 45)
    text(p, 'LookupCoordinator lets A1 view and download published versions and A4 view them. Downloads use the published version, never the current scorecards.', 24, 1150, 1700, 45)
    text(p, 'ScoreboardUI needs no sign-in and has no write operation. IScoreFeed opens a server-sent event stream; its first event holds all rows of the round, later events the changed rows (DD-23).', 24, 1210, 1700, 45)
    return p


def improved():
    p = sheet('Evaluated design', 'Improved architecture',
              'Same subsystems as the preliminary architecture; the evaluation adds the checks and constraints in bold and the notes below.', 1440, 790)
    box(p, 'views', '«presentation»', 'Browser views', ['A1: setup, entries and publication', 'A2: assigned score entry', 'A3: verification and correction', 'A4: live scoreboard and lookup', '<b>Send expectedVersion with each write.</b>'], 24, 132, 320, 162)
    box(p, 'app', '«application»', 'Request handling', ['Authenticate and check the role.', 'Scope Scorer writes to assigned cards.', '<b>Check the role on every write and export (BR-12).</b>'], 535, 132, 320, 162)
    box(p, 'uc', '«application»', 'Use-case controls', ['Setup, scoring, verification and ranking', 'Correction, publication and lookup', '<b>State controls: Scorecard, Ranking, Match.</b>', '<b>One transaction per write command.</b>'], 1050, 132, 360, 162)
    box(p, 'docs', '«file boundaries»', 'Entry and result files', ['EntryFileReader reads supplied entries.', 'ResultExportWriter produces PDF and CSV.', '<b>Render the PDF before taking the event lock.</b>'], 24, 400, 320, 152, BLUE)
    box(p, 'store', '«persistence»', 'Domain records', ['Scorecards, corrections and audit history', 'Official and published ranking versions', '<b>revision column; published snapshots immutable.</b>'], 535, 400, 320, 152, GOLD)
    box(p, 'policy', '«domain logic»', 'Calculation policies', ['Validate entries, rounds and assignments.', 'Calculate scores, seeds and final rankings.', '<b>Stateless; one strategy per scoring system.</b>'], 1050, 400, 360, 152)
    link(p, 'views', 'app', 'command / query')
    link(p, 'app', 'uc', 'dispatch')
    link(p, 'uc', 'policy', 'evaluate', ('B', 'T'))
    link(p, 'uc', 'store', 'read / write', ((.25, 1), 'T'), points=[(1140, 356), (695, 356)])
    link(p, 'uc', 'docs', 'import / export', ((.1, 1), 'T'), points=[(1086, 326), (184, 326)])
    notes = [
        ('n_card', '{card lock}', 'Lock the scorecard row (SELECT … FOR UPDATE); reject when revision ≠ expectedVersion (DD-03).', 24, 'store', (.2, 1)),
        ('n_event', '{event lock}', 'Correction, publication, the ranking and match commands, substitution and card creation lock the event row; publication rechecks the pinned source versions (DD-06, DD-21).', 374, 'store', (.5, 1)),
        ('n_audit', '{audit in same transaction}', 'Insert the AuditEntry before commit; a failed check or write leaves both unchanged (DD-04).', 724, 'store', (.8, 1)),
        ('n_judge', '{verifier ≠ enterer}', 'The server refuses verification by the user who entered the card (DD-02, BR-12).', 1074, 'policy', 'B'),
    ]
    for cid, name, body, x, target, port in notes:
        p.vertex(f'<b>{name}</b><br>{body}', x, 640, 330, 110,
                 'shape=note;size=16;html=1;whiteSpace=wrap;align=left;verticalAlign=middle;spacingLeft=10;spacingRight=10;'
                 f'fontSize=13;fillColor=#fffbe6;strokeColor={INK};{FONT}', cid=cid, kind='note', meta={'text': plain(f'{name} {body}')})
        a = PORTS[port] if isinstance(port, str) else port
        p.edge('', f'html=1;dashed=1;endArrow=none;strokeColor={INK};exitX=0.5;exitY=0;entryX={a[0]};entryY={a[1]};',
               source=cid, target=target, kind='anchor', meta={'name': ''})
    return p


def tasks():
    p = sheet('Concurrent tasks', 'Concurrent task architecture',
              'Active tasks have bold borders; passive objects run in the task that calls them. Requests are synchronous with a reply (DD-17); the score stream is one-way (DD-23).', 1500, 920)
    for name, x, w in [('«node» Browser client', 24, 360), ('«node» Application server', 560, 440), ('«node» Database server', 1100, 376)]:
        p.vertex(name, x, 112, w, 786, 'dashed=1;fillColor=none;', kind='package',
                 meta={'name': name.split('» ')[1], 'stereotype': 'node'})

    def task(*args, **kwargs):
        box(*args, **kwargs)
        args[0].items[-1]['style'] += 'strokeWidth=3;'

    for cid, name, role, work, y in [
            ('a1', 'ResultsManagerSession', 'A1', 'Setup, entries, publication and lookup.', 152),
            ('a2', 'ScorerSession', 'A2', 'Draft and submit assigned cards.', 340),
            ('a3', 'JudgeSession', 'A3', 'Verification, rankings, matches, corrections.', 528)]:
        task(p, cid, '«user interaction» «multiple-instance task»', name,
             [f'One instance per signed-in {role}.', work, 'Sends a command and waits for the reply.'], 44, y, 320, 160)
    task(p, 'rh', '«demand driven» «multiple-instance task»', 'RequestHandler',
         ['One instance per request in progress,', 'from a bounded worker pool.', 'Checks session and role, then runs the command', 'in one transaction (DD-02).'], 580, 152, 400, 196)
    box(p, 'passive', '«passive objects»', 'Clustered in the request task',
        ['CommandGateway, coordinators, lifecycle controls,', 'policies, file adapters and repositories.', 'Control state is read from the database.'], 600, 400, 360, 140)
    box(p, 'pool', '«passive» «resource monitor»', 'ConnectionPool', ['Lends one connection per request.'], 600, 592, 360, 96)
    task(p, 'pg', '«demand driven» «multiple-instance task»', 'PostgreSQL backend',
         ['One process per pooled connection.', 'Row locks serialize writers on one', 'card (DD-03) or one event (DD-06, DD-21).'], 1120, 152, 336, 196, BLUE)
    box(p, 'db', '«data store»', 'ARS database', ['Domain, ranking and audit tables.', 'Readers see committed data.'], 1120, 400, 336, 140, GOLD)
    task(p, 'wal', '«event driven» «task»', 'WAL archiver', ['PostgreSQL process; copies each', 'completed WAL segment (DD-20).'], 1120, 592, 336, 96, BLUE)
    task(p, 'a4', '«user interaction» «multiple-instance task»', 'ViewerSession',
         ['One instance per open board or lookup (A4).', 'Opens the stream, takes all rows,', 'then applies changes in stream order.'], 44, 716, 320, 160)
    task(p, 'feed', '«event driven» «task»', 'ScoreFeedPublisher',
         ['Takes cardChanged from its queue after commit,', 'reads the round and rebuilds its rows', '(LiveScoreboard); sends the changed rows.'], 580, 740, 400, 136)
    for src, y in (('a1', .2), ('a2', .5), ('a3', .8)):
        link(p, src, 'rh', 'HTTPS request / reply', ('R', (0, y)))
    link(p, 'rh', 'pg', 'SQL / rows')
    link(p, 'rh', 'passive', 'executes', ('B', 'T'), kind='use')
    link(p, 'passive', 'pool', 'acquire / release', ('B', 'T'))
    link(p, 'feed', 'pool', 'acquire / release', ('T', 'B'))
    link(p, 'pg', 'db', 'lock, read, write', ('B', 'T'), kind='use')
    link(p, 'wal', 'db', 'read WAL', ('T', 'B'), kind='use')
    link(p, 'rh', 'feed', 'queue · cardChanged after commit', ((1, .9), (1, .2)), kind='signal', points=[(1020, 328), (1020, 767)])
    link(p, 'feed', 'a4', 'async · SSE changed rows', ('L', 'R'), kind='signal')
    link(p, 'a4', 'rh', 'HTTPS stream and lookup requests', ((1, .2), (0, .95)))
    return p


def packages(class_pages):
    entity_page, control_page, boundary_page = class_pages

    def names(page, predicate):
        return {it['meta']['name'] for it in page.items
                if it['kind'] in ('class', 'interface') and predicate(it)}

    entities = names(entity_page, lambda it: it['meta']['stereotype'] == 'entity')
    presentation = names(boundary_page, lambda it: it['meta']['stereotype'] == 'boundary')
    audit = names(entity_page, lambda it: it['meta']['stereotype'] == 'design record')
    contracts = names(boundary_page, lambda it: it['kind'] == 'interface')
    persistence = names(control_page, lambda it: it['kind'] == 'interface')
    server = names(control_page, lambda it: True) | names(boundary_page, lambda it: True)
    application = server - presentation - contracts - persistence

    p = sheet('Packages', 'Logical packages', 'An import points to the package whose names the client uses.', 880, 895)

    def folder(key, title, members, x, y, w, columns, color):
        members = sorted(members)
        rows = (len(members) + columns - 1) // columns
        h = 48 + 19 * rows
        p.vertex(title, x, y, w, h, f'tabWidth={min(w-20, 186)};tabHeight=25;'
                 f'fontSize=15;spacingLeft=8;spacingTop=-4;fillColor={color};', cid=key,
                 kind='package', meta={'name': title, 'members': members})
        col_width = (w - 16) / columns
        for col in range(columns):
            lines = members[col*rows:(col+1)*rows]
            if lines:
                p.vertex('<br>'.join(lines), 8 + col_width*col, 36, col_width, h-38,
                         f'fontSize=15;align=left;verticalAlign=top;spacing=0;{FONT}',
                         parent=key, kind='text')

    folder('browser', 'Presentation', presentation, 24, 98, 393, 2, BLUE)
    folder('api', 'Service contracts', contracts, 545, 98, 310, 2, PALE)
    folder('app', 'Application control', application, 24, 316, 831, 3, PALE)
    folder('domain', 'Domain entities', entities, 24, 618, 450, 3, PALE)
    folder('store', 'Persistence', persistence, 505, 618, 181, 1, GOLD)
    folder('audit', 'Shared audit', audit, 720, 618, 135, 1, GOLD)
    for src, dst, style in (
        ('browser', 'api', 'exitX=1;exitY=.4;entryX=0;entryY=.6;'),
        ('app', 'api', 'exitX=.80;exitY=.105;exitPerimeter=0;entryX=.464;entryY=1;'),
        ('app', 'domain', 'exitX=.19;exitY=1;entryX=.35;entryY=0;'),
        ('app', 'store', 'exitX=.69;exitY=1;entryX=.5;entryY=0;'),
        ('app', 'audit', 'exitX=.92;exitY=1;entryX=.5;entryY=0;'),
    ):
        p.edge('', style + 'fontSize=14;', source=src, target=dst, kind='dependency',
               meta={'stereotype': 'import'})
    return p


def components():
    p = sheet('Components', 'Software components and contracts',
              'Each dependency points from a client to the component that provides the named contract.', 1060, 555)
    box(p, 'views', '«component»', 'Role-specific views',
        ['Requires ISession, ICommand, IRankingRead and IScoreFeed.', 'EntryListUI uploads the selected file via ICommand; it does not parse it.'],
        24, 216, 235, 154)
    box(p, 'services', '«component»', 'Application services',
        ['Provides ISession (SessionService), ICommand (CommandGateway), IRankingRead (LookupCoordinator) and IScoreFeed (LiveScoreCoordinator).',
         'Requires IEntryFile, IExport and IRankingRepository.'], 398, 185, 278, 231)
    box(p, 'reader', '«component»', 'Entry file reader',
        ['EntryCoordinator calls EntryFileReader via IEntryFile to parse the upload.'], 825, 104, 208, 122, BLUE)
    box(p, 'writer', '«component»', 'Result export writer',
        ['Provides IExport for publication and authorized downloads.'], 825, 250, 208, 102, BLUE)
    box(p, 'repo', '«component»', 'Ranking repository',
        ['Provides IRankingRepository for published ranking queries.'], 825, 396, 208, 102, GOLD)
    link(p, 'views', 'services', 'ISession<br>ICommand<br>IRankingRead<br>IScoreFeed', kind='use')
    for key, contract, at in [('reader', 'IEntryFile', .17), ('writer', 'IExport', .55), ('repo', 'IRankingRepository', .84)]:
        link(p, 'services', key, contract, ((1, at), 'L'), 'use')
    return p


def deployment():
    p = sheet('Deployment', 'Deployment nodes', 'Communication paths connect the three runtime nodes. A venue screen is a browser client showing the scoreboard.', 1430, 384, 'communication_path')
    box(p, 'browser', '«node»', 'Browser client', ['Hosts the role-specific web application', 'and the read-only scoreboard.', 'Changing browsers requires a new login.'], 24, 140, 355, 165, kind='node')
    box(p, 'app', '«node»', 'Application server', ['Hosts the modular application.', 'Dates transactions and renders ranking files.'], 535, 140, 355, 165, kind='node')
    box(p, 'db', '«node»', 'Database server', ['Runs PostgreSQL 16.', 'Stores official data, revisions and audit records.'], 1045, 140, 355, 165, kind='node')
    for source, target, protocol in [('browser', 'app', 'HTTPS · requests / files / SSE'), ('app', 'db', 'SQL · reads / writes')]:
        p.edge(protocol, 'endArrow=none;labelBackgroundColor=#ffffff;', source=source, target=target,
               kind='communication_path', meta={'name': protocol})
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
     ['UQ (event_id, entry_no)']),
    (1, 3, 'entry_member', ['entry_id uuid FK → entry.id', 'athlete_id uuid FK → athlete.id', 'notice_received_at timestamptz?'],
     ['PK (entry_id, athlete_id)', 'One athlete for Individual, three for Team, two for Mixed Team.', 'UC-02 checks one age class per athlete per tournament across entries and substitutions.', 'Audit the written notice time and both members on substitution.']),
    (2, 0, 'user', ['id uuid PK', 'name text · role user_role'], ['Role: ResultsManager, Scorer or Judge.']),
    (2, 1, 'scorecard', ['card_no text PK', 'round_id uuid FK → round.id', 'entry_id uuid FK → entry.id · match_id uuid? FK → match.id',
                          'assigned_to uuid FK → user.id · entered_by uuid? FK → user.id', 'verified_by uuid? FK → user.id', 'target_butt integer · position position_code · detail detail_code',
                          'card_pair card_pair · status card_status · revision integer', 'written_total smallint? · written_10s smallint?', 'written_xs smallint? · written_9s smallint?',
                          'athlete_signed boolean · scorer_signed boolean', 'paper_evidence jsonb?'],
     ['UQ NULLS NOT DISTINCT (round_id, entry_id, match_id)', 'UQ (round_id, target_butt, detail, position)', 'A/B only in AB; C/D only in CD.', 'Verifier must differ from the recorded enterer.']),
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
     ['UQ (ranking_id, entry_id); tied ranks permitted.', 'A status-only row has no rank.']),
    (3, 2, 'ranking_entry_card', ['ranking_entry_id uuid FK → ranking_entry.id', 'card_no text FK → scorecard.card_no', 'card_revision integer'],
     ['PK (ranking_entry_id, card_no)', 'Records which verified card and revision contributed to the row.']),
    (3, 3, 'audit_entry', ['id bigint PK', 'actor_id uuid FK → user.id', 'action text · target_ref text', 'old_value jsonb? · new_value jsonb?', 'recorded_at timestamptz'],
     ['Design only: append atomically with the domain change (BR-00).']),
]


def schema():
    p = sheet('Database schema', 'PostgreSQL 16  /  Domain and audit tables',
              'PK = primary key. FK → referenced column. UQ = unique. ? = nullable. Lines show selected foreign keys; all references are named in the tables. '
              'Colour groups: competition, participants, scorecards and corrections, rankings and audit.', 2090, 1690)
    for c, r, name, rows, keys in SCHEMA_TABLES:
        classifier(p, name, 'PostgreSQL table', rows, keys, 24 + 492*c, 104 + 306*r, 465, 266,
                   BLUE if c%2 else PALE, table=True)
    for child, parent in [('event','tournament'), ('round','event'), ('match','round'), ('athlete','member_association'),
                          ('entry_member','entry'), ('scorecard','user'), ('end','scorecard'), ('arrow','end'),
                          ('correction','arrow'), ('ranking_entry','ranking'), ('ranking_entry_card','ranking_entry')]:
        link(p, child, parent, 'FK', ('T', 'B'), 'fk')
    link(p, 'ranking', 'ranking', 'FK', ((1, .25), (1, .75)), 'fk', [(2030, 171), (2030, 304)])
    text(p, 'A card lock protects entry and verification. An event lock serializes correction, publication, the ranking and match commands, substitution and card creation. Read PDF and CSV from frozen ranking data, not live scorecards.', 24, 1612, 1920, 40)
    return p


def build():
    class_pages = [entities(), controls(), boundaries()]
    return [(OUT / 'preliminary-architecture', [subsystem()]),
            (OUT / 'improved-architecture', [improved()]),
            (OUT / 'task-architecture', [tasks()]),
            (OUT / 'design-classes', class_pages),
            (OUT / 'packages', [packages(class_pages)]),
            (OUT / 'components', [components()]),
            (OUT / 'deployment', [deployment()]),
            (OUT / 'database-schema', [schema()])]
