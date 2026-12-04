"""COMET design views. Coordinates describe the printed layout, not execution order."""
import re
from html import escape
from pathlib import Path

from diagram_lib import ACCENT, FONT, INK, Page
from domain_model import ENTITIES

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
        elif name == 'applies 1':
            meta.update(src_mult='0..*', dst_mult='1', name='applies')
    return p.edge(label, f'html=1;fontSize=11;strokeColor={INK};labelBackgroundColor=#ffffff;{FONT}{style}'
                  f'exitX={a[0]};exitY={a[1]};entryX={b[0]};entryY={b[1]};exitDx=0;exitDy=0;entryDx=0;entryDy=0;',
                  source=src, target=dst, points=points, kind=semantic, meta=meta)


def section(p, label, x, y, w):
    text(p, label, x, y, w, 20, 12, ACCENT, True)


def subsystem():
    p = sheet('Subsystem structuring', 'Preliminary architecture',
              'The integrated communication model groups the eleven interactions by shared boundaries, controls and stored entities.', 1440, 582)
    box(p, 'views', '«presentation»', 'Browser views', ['A1: setup, lineups and editions', 'A2: assigned score entry', 'A3: verification and adjudication'], 24, 132, 320, 142)
    box(p, 'app', '«application»', 'Request handling', ['Authenticate the account.', 'Check role and assigned duty before dispatch.'], 535, 132, 320, 142)
    box(p, 'uc', '«application»', 'Use-case controls', ['Setup, scoring, verification and decisions', 'Amendment, publication and lookup'], 1050, 132, 360, 142)
    box(p, 'docs', '«file boundaries»', 'Entry and result files', ['EntryFileReader reads supplied entries.', 'ResultExportWriter produces edition files.'], 24, 390, 320, 142)
    box(p, 'store', '«persistence»', 'Domain records', ['Card revisions, results and audit history', 'Released edition snapshots'], 535, 390, 320, 142)
    box(p, 'policy', '«domain logic»', 'Scoring policies', ['Validate assignments and rule versions.', 'Calculate totals, seeds and final placings.'], 1050, 390, 360, 142)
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
    p = sheet('1 · Entity design', 'Design classes  /  Entity aggregates',
              'Selected persistent classes. The diamond marks ownership. An unlabelled method on an entity is an internal operation, not a user permission.', 1650, 1110)
    xs, ys = [24, 450, 880, 1300], [130, 375, 620, 865]
    def entity(n, c, r, attrs, ops):
        classifier(p, n, 'entity', attrs, ops, xs[c], ys[r], 320, 155)
    entity('CompetitionEvent', 0, 0, ['id: EventId', 'state: EventState'], ['currentRules(): RuleSet'])
    entity('RuleSet', 1, 0, ['version: Integer', 'tieBreakOrder: CountKind[*] {ordered}', 'shootOffBoundaries: Integer[*]'], ['nextVersion(change: RuleChange): RuleSet'])
    entity('RankingTable', 2, 0, ['state: RankingState', 'countedCards: CardRevisionRef[*]'], ['certifyScores(): void', 'finalize(by: UserId, rules: RuleRef): void'])
    entity('TargetAssignment', 0, 1, ['id: AssignmentId', 'athlete: AthleteId', 'session: Integer'], ['matches(card: CardId): Boolean'])
    entity('RankingRow', 3, 0, ['rank, seed: Integer[0..1]', 'entry: EntryId', 'countedMembers: AthleteId[0..3]'], ['hasBoundaryTie(rules: RuleSet): Boolean'])
    entity('End', 2, 1, ['endNo: Integer', 'endTotal: Integer'], ['sumArrows(): Integer'])
    entity('Scorecard', 1, 1, ['cardId: CardId · version: Integer', 'state: ScorecardState', 'assignedTo: UserId', 'enteredBy, verifiedBy: UserId[0..1]'], ['submit(values: CardValues): CardRevisionRef', 'verify(judge: UserId, at: DateTime): void'])
    entity('Arrow', 3, 1, ['position: Integer', 'value: ArrowValue[0..1]'], ['rescore(v: ArrowValue, reason: Text): void'])
    entity('Match', 0, 2, ['id: MatchId', 'state: MatchState', 'isMedalMatch: Boolean'], ['finalize(outcomes: SideOutcome[2]): void'])
    entity('MatchSide', 1, 2, ['side: Side', 'entry: EntryId[0..1]', 'lineup: LineupRef[0..1]'], ['isBye(): Boolean'])
    entity('ResultEdition', 2, 2, ['version: Integer', 'state: EditionState', 'pdfRef: FileRef'], ['markUnderAmendment(): void', 'supersede(): void'])
    entity('FinalPlacing', 3, 2, ['entry: EntryId', 'rank: Integer', 'basis: PlacingBasis'], ['describeBasis(): PlacingBasis'])
    entity('MatchResult', 0, 3, ['outcomes: SideOutcome[2]', 'loserRoundLost: RoundId[0..1]', 'loserOneArrowAverage: Decimal(3)[0..1]'], ['appliedRules(): RuleRef'])
    entity('AuditEntry', 2, 3, ['who: UserId', 'when: DateTime', 'oldValue, newValue: Text[0..1]'], ['changes(): ChangeSet'])
    entity('Lineup', 1, 3, ['team: EntryId · version: Integer', 'members: AthleteId[2..3]', 'managerNoticeNo: String[0..1]', 'noticeReceivedAt: DateTime[0..1]', 'confirmedAt: DateTime'], ['contains(athlete: AthleteId): Boolean'])
    link(p, 'CompetitionEvent', 'RuleSet', '1 : 1..*', kind='owns')
    link(p, 'RankingTable', 'RuleSet', 'applies 1', ('L', 'R'), 'assoc')
    link(p, 'RankingTable', 'RankingRow', '1 : 0..*', kind='owns')
    link(p, 'TargetAssignment', 'Scorecard', 'qualification<br>0..1 : 0..1', kind='assoc')
    link(p, 'Scorecard', 'End', '1 : 1..*', kind='owns')
    link(p, 'End', 'Arrow', '1 : 1..*', kind='owns')
    link(p, 'MatchSide', 'Scorecard', 'elimination · 0..1 : 0..1', ('T', 'B'), 'assoc')
    link(p, 'Match', 'MatchSide', '1 : 2', kind='owns')
    link(p, 'Match', 'MatchResult', '1 : 0..1', ('B', 'T'), 'assoc')
    link(p, 'MatchSide', 'Lineup', '0..* : 0..1', ('B', 'T'), 'assoc')
    link(p, 'ResultEdition', 'FinalPlacing', '1 : 0..*', kind='owns')
    text(p, 'Each card belongs to one target assignment or match side. Only played ends are entered. Status-only rows follow ranked rows without a rank or seed. Seed members and confirmed lineups are distinct.', 24, 1047, 1580, 42)
    return p


def controls():
    p = sheet('2 · Control and algorithm design', 'Design classes  /  Controllers and policies',
              'Six stateless coordinators serve one use case each. Four state-dependent controls dispatch statechart events. A dashed arrow is a dependency. A hollow triangle marks specialization.', 2030, 1670)
    xs = [24, 504, 1030, 1540]
    for x, title in zip(xs, ['USE-CASE COORDINATORS', 'COLLABORATORS', 'STATE-DEPENDENT CONTROLS', 'POLICIES / ALGORITHMS']): section(p, title, x, 101, 420)
    rows = [
        ('EventConfigCoordinator', 'UC-01', ['saveEvent(details: EventDetails): EventId', 'changeRules(id: EventId, rules: Rules, basis: Text): RuleRef'], 'RuleValidator', 'business logic', ['validate(details: EventDetails, tournament: TournamentId): Issues']),
        ('EntryCoordinator', 'UC-02', ['checkEntries(rows: Row[*]): EntryCheck', 'saveEntries(rows: ConfirmedRow[*]): EntryId[*]'], 'EntryValidator', 'business logic', ['validate(rows: Row[*], event: EventId): EntryCheck']),
        ('ScorecardSetupCoordinator', 'UC-03', ['createCards(round: RoundId, assignments: Assignment[*]): CardId[*]'], 'AssignmentValidator', 'business logic', ['check(round: RoundId, proposed: Assignment[*]): Issues']),
        ('LineupCoordinator', 'UC-11', ['eligibleAthletes(team: EntryId): AthleteId[*]', 'confirmLineup(team: EntryId, members: AthleteId[*], notice: Notice[0..1]): LineupRef'], 'LineupValidator', 'business logic', ['check(team: EntryId, members: AthleteId[*], notice: Notice[0..1]): Issues']),
        ('AmendmentCoordinator', 'UC-08', ['preview(change: ProposedAmendment): Impact', 'apply(id: AmendmentId): ChangeReceipt'], 'ImpactAnalyzer', 'algorithm', ['analyze(change: ProposedAmendment): Impact']),
        ('LookupCoordinator', 'UC-10', ['find(criteria: LookupCriteria): EditionSummary[*]', 'detail(id: EditionId): EditionView'], 'IEditionRepository', 'interface', ['find(criteria: LookupCriteria): EditionSummary[*]', 'detail(id: EditionId): EditionView'])]
    for i, (n, uc, ops, peer, tag, other_ops) in enumerate(rows):
        y = 145 + 207*i
        classifier(p, n, 'coordinator', [], ops, xs[0], y, 400, 155,
                   trace=('A3' if uc == 'UC-08' else 'A1')+' · '+uc)
        classifier(p, peer, tag, [], other_ops, xs[1], y, 405, 155, BLUE)
        link(p, n, peer, kind='use')
    def c(name, tag, col, y, h, attrs, ops, abstract=False, trace=''):
        classifier(p, name, tag, attrs, ops, xs[col], y, 410, h, PALE if col == 2 else BLUE, abstract, trace=trace)
    c('ScorecardControl', 'state dependent control', 2, 145, 290, ['state: ScorecardState'],
      ['saveDraft(card: CardId, values: CardValues, expectedVersion: Integer): CardRef', 'submit(card: CardId, values: CardValues, expectedVersion: Integer): CardRef',
       'verify(card: CardId, expectedVersion: Integer): CardRef', 'returnCard(card: CardId, reason: Text, expectedVersion: Integer): CardRef',
       'hold(card: CardId, reason: Text, expectedVersion: Integer): CardRef', 'release(card: CardId, expectedVersion: Integer): CardRef',
       'rescoreArrow(card: CardId, change: ArrowChange, expectedVersion: Integer): CardRef'], trace='A2 · UC-04   |   A3 · UC-05')
    c('AuthorizationPolicy', 'business logic', 3, 145, 86, [], ['mayVerify(user: UserId, card: CardRef): Boolean'])
    c('ScoreCalculator', 'algorithm', 3, 250, 110, [], ['calculate(values: CardValues): Totals', 'reconcile(card: CardRef, paper: PaperFigures): Totals'])
    c('PenaltyApplier', 'business logic', 3, 380, 84, [], ['apply(penalty: Penalty, values: CardValues): CardValues'])
    c('RankingControl', 'state dependent control', 2, 510, 225, ['state: RankingState'],
      ['compute(event: EventId, round: RoundId): TableRef', 'certifyScores(table: TableId): TableRef',
       'recordShootOff(row: RowId, arrows: ShootOffArrow[*]): TableRef', 'finalize(table: TableId): TableRef', 'invalidate(table: TableId): void'], trace='A3 · UC-06, UC-08')
    c('RankingCalculator', 'algorithm', 3, 505, 110, [], ['rank(cards: CardRef[*], rules: RuleRef): RankingRow[*]'])
    c('SeedCalculator', 'algorithm', 3, 635, 110, [], ['seed(entries: EntryId[*], rows: RankingRow[*]): Seed[*]'])
    c('MatchControl', 'state dependent control', 2, 815, 215, ['state: MatchState'],
      ['open(id: MatchId): MatchView', 'recordShootOff(id: MatchId, arrows: ShootOffArrow[*]): Outcome',
       'recordDecision(id: MatchId, decision: SideDecision): Outcome', 'finalize(id: MatchId): MatchResult'], trace='A3 · UC-07')
    decide = ['decide(a: CardRef, b: CardRef, tie: ShootOff[0..1]): Outcome']
    c('MatchScoringPolicy', 'abstract algorithm', 3, 815, 130, ['rules: RuleRef'], decide, True)
    classifier(p, 'SetSystemPolicy', 'algorithm', [], decide, 1445, 1050, 255, 100, BLUE)
    classifier(p, 'CumulativeScorePolicy', 'algorithm', [], decide, 1730, 1050, 270, 100, BLUE)
    c('EditionControl', 'state dependent control', 2, 1200, 165, ['state: EditionState'],
      ['checkScope(scope: ScopeRef): Preview', 'publish(approved: Preview): EditionRef', 'markUnderAmendment(id: EditionId): void'], trace='A1 · UC-09   |   A3 · UC-08')
    c('FinalRankingCalculator', 'algorithm', 3, 1200, 165, [], ['compile(results: FinalizedScope): FinalPlacing[*]'])
    for src, dst, exit_y in [('ScorecardControl', 'AuthorizationPolicy', .18), ('ScorecardControl', 'ScoreCalculator', .55),
                             ('ScorecardControl', 'PenaltyApplier', .89), ('RankingControl', 'RankingCalculator', .26), ('RankingControl', 'SeedCalculator', .78)]:
        link(p, src, dst, ports=((1, exit_y), 'L'), kind='use')
    link(p, 'MatchControl', 'MatchScoringPolicy', ports=((1, .30), 'L'), kind='use')
    for sub, target in [('SetSystemPolicy', .25), ('CumulativeScorePolicy', .78)]:
        link(p, sub, 'MatchScoringPolicy', ports=('T', (target, 1)), kind='general')
    link(p, 'EditionControl', 'FinalRankingCalculator', kind='use')
    text(p, '<b>Verification:</b> require assigned judge duty and an enterer other than the judge. Hold or return a paired card without its written total. Only PaperFallback caps the reconciled sum at the lower written total.', 24, 1430, 1940, 45)
    text(p, '<b>Setup and correction:</b> UC-11 records the lineup only. UC-03 issues team cards after both confirmations; an explicit bye has no card. A correction moves any active affected ranking to NeedsRecompute.', 24, 1490, 1940, 45)
    text(p, '<b>UC-07:</b> finalize records both outcomes. Medal placings go only to eligible sides; DSQ has no placing. A scored elimination loss retains its round and one-arrow average (BR-20).', 24, 1550, 1940, 45)
    return p


def boundaries():
    p = sheet('3 · Boundaries and contracts', 'Design classes  /  Boundaries and interfaces',
              'Browser views call authenticated application interfaces. File modules run inside the application server.', 1770, 1240)
    for x, label in [(24, 'ACTOR-FACING BOUNDARY CLASSES'), (937, 'PROVIDED INTERFACES AND ADAPTERS')]: section(p, label, x, 100, 750)
    uis = [
        ('EventConfigUI', 'A1 · UC-01', 'save(details: EventDetails): EventId', 'ICommand'),
        ('EntryListUI', 'A1 · UC-02', 'import(file: FileRef): EntryCheck', 'ICommand'),
        ('ScorecardSetupUI', 'A1 · UC-03', 'create(plan: AssignmentPlan): CardId[*]', 'ICommand'),
        ('LineupUI', 'A1 · UC-11', 'confirm(lineup: ProposedLineup): LineupRef', 'ICommand'),
        ('PublicationUI', 'A1 · UC-09', 'approve(preview: Preview): EditionRef', 'ICommand'),
        ('LookupUI', 'A1 · UC-10', 'detail(id: EditionId): EditionView', 'IEditionRead'),
        ('ScoreEntryUI', 'A2 · UC-04', 'submit(card, values, expectedVersion): CardRef', 'ICommand'),
        ('VerificationUI', 'A3 · UC-05', 'verify(card: CardId, expectedVersion: Integer): CardRef', 'ICommand'),
        ('RankingUI', 'A3 · UC-06', 'certify(table: TableId): TableRef', 'ICommand'),
        ('MatchResultUI', 'A3 · UC-07', 'finalize(id: MatchId): MatchResult', 'ICommand'),
        ('AmendmentUI', 'A3 · UC-08', 'preview(change: ProposedAmendment): Impact', 'ICommand'),
        ('LoginUI', 'A1, A2, A3', 'login(credentials: Credentials): SessionRef', 'ISession')]
    for i, (n, actor, op, port) in enumerate(uis):
        classifier(p, n, 'boundary', ['requires: '+port], [op], 24+429*(i%2), 145+160*(i//2), 397, 137, trace=actor)
    contracts = [
        ('ICommand', 'CommandGateway', ['submit(c: Command): Receipt'], 'application service'),
        ('IEditionRead', 'LookupCoordinator', ['find(criteria: LookupCriteria): EditionSummary[*]', 'detail(id: EditionId): EditionView', 'export(id: EditionId, format: Format): FileRef'], 'coordinator'),
        ('ISession', 'SessionService', ['login(credentials: Credentials): SessionRef'], 'application service'),
        ('IEntryFile', 'EntryFileReader', ['readRows(file: FileRef): Row[*]'], 'file boundary'),
        ('IExport', 'ResultExportWriter', ['write(snapshot: EditionSnapshot, status: EditionState, format: Format): FileRef'], 'file boundary')]
    for i, (iface, impl, ops, role) in enumerate(contracts):
        y = 145 + i*121
        classifier(p, iface, 'interface', [], ops, 937, y, 344, 109, BLUE)
        classifier(p, impl, role, [], ops, 1397, y, 345, 109)
        link(p, impl, iface, '«realize»', ('L', 'R'), kind='realize')
    text(p, 'ScoreEntryUI identifies an assigned card by its paper code and saves drafts using the expected version. Worklists read current records on open or reload.', 24, 1090, 1700, 45)
    text(p, 'After checking officer access, LookupCoordinator renders a download from the frozen snapshot and current status label. The issued PDF is never overwritten.', 24, 1150, 1700, 45)
    return p


def improved():
    p = sheet('Evaluated design', 'Improved architecture',
              'The server checks each request. A card write and an edition release use separate transactions.', 1170, 720)

    def frame(cid, title, x, y, w, h):
        p.vertex('', x, y, w, h, 'rounded=0;dashed=1;fillColor=none;', cid=cid,
                 kind='frame', meta={'name': title})
        text(p, title, x+12, y+4, w-24, 30, 14, bold=True)

    frame('server', 'Application server', 16, 88, 1140, 610)
    frame('txn', 'Transaction boundary · one write command', 630, 128, 502, 540)
    box(p, 'gate', '«application service»', 'Request handling',
        ['Authenticate the session.', 'Check role and assigned scope before dispatching commands or reads.'],
        36, 174, 218, 136)
    box(p, 'card', '«control»', 'ScorecardControl',
        ['For review, require an assigned judge other than the enterer.'], 346, 174, 228, 122)
    box(p, 'issue', '«control»', 'EditionControl',
        ['Approve only an A1 preview pinned to its source revisions and base edition.'], 346, 373, 228, 125)
    box(p, 'lookup', '«coordinator»', 'LookupCoordinator',
        ['A1 only. Read released editions and serve the frozen snapshot.'], 36, 398, 218, 122)
    box(p, 'writer', '«file boundary»', 'ResultExportWriter',
        ['Prepare the PDF from the preview before taking the scope lock.'], 346, 559, 228, 106, BLUE)
    box(p, 'cardlock', '«persistence»', 'Card lock',
        ['Lock the card. Recheck duty, authorship, state and expected revision; append the new revision.'],
        650, 174, 222, 147, GOLD)
    box(p, 'scopelock', '«persistence»', 'Publication scope lock',
        ['Lock the scope. Recheck eligibility, source revisions and base edition. Supersede the predecessor, then insert the snapshot and prepared PDF.'],
        650, 373, 222, 178, GOLD)
    box(p, 'audit', '«persistence»', 'AuditEntry',
        ['Insert the actor, time, target and change before commit.'], 934, 279, 178, 137, GOLD)
    link(p, 'gate', 'card', kind='use')
    link(p, 'gate', 'issue', ports=((1, .84), (0, .34)), kind='use')
    link(p, 'gate', 'lookup', ports=('B', 'T'), kind='use')
    link(p, 'issue', 'writer', ports=('B', 'T'), kind='use')
    link(p, 'card', 'cardlock', kind='use')
    link(p, 'issue', 'scopelock', kind='use')
    link(p, 'cardlock', 'audit', ports=('R', (0, .22)), kind='use')
    link(p, 'scopelock', 'audit', ports=('R', (0, .8)), kind='use')
    text(p, 'Commit the change and audit row together. A failed check or write leaves both unchanged.',
         650, 574, 455, 68)
    return p


def packages(class_pages):
    entity_page, control_page, boundary_page = class_pages

    def names(page, predicate):
        return {it['meta']['name'] for it in page.items
                if it['kind'] in ('class', 'interface') and predicate(it)}

    entities = {e.name for e in ENTITIES.values()} | names(entity_page, lambda it: True)
    presentation = names(boundary_page, lambda it: it['meta']['stereotype'] == 'boundary')
    audit = {ENTITIES['au'].name}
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
    folder('domain', 'Domain entities', entities - audit, 24, 618, 450, 3, PALE)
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
        ['Requires ISession, ICommand and IEditionRead.', 'EntryListUI uploads the selected file via ICommand; it does not parse it.'],
        24, 216, 235, 154)
    box(p, 'services', '«component»', 'Application services',
        ['Provides ISession (SessionService), ICommand (CommandGateway) and IEditionRead (LookupCoordinator).',
         'Requires IEntryFile, IExport and IEditionRepository.'], 398, 185, 278, 211)
    box(p, 'reader', '«component»', 'Entry file reader',
        ['EntryCoordinator calls EntryFileReader via IEntryFile to parse the upload.'], 825, 104, 208, 122, BLUE)
    box(p, 'writer', '«component»', 'Result export writer',
        ['Provides IExport for publication and authorized downloads.'], 825, 250, 208, 102, BLUE)
    box(p, 'repo', '«component»', 'Edition repository',
        ['Provides IEditionRepository for released-edition queries.'], 825, 396, 208, 102, GOLD)
    link(p, 'views', 'services', 'ISession<br>ICommand<br>IEditionRead', kind='use')
    for key, contract, at in [('reader', 'IEntryFile', .17), ('writer', 'IExport', .55), ('repo', 'IEditionRepository', .84)]:
        link(p, 'services', key, contract, ((1, at), 'L'), 'use')
    return p


def deployment():
    p = sheet('Deployment', 'Deployment nodes', 'Communication paths connect the three runtime nodes.', 1430, 384, 'communication_path')
    box(p, 'browser', '«node»', 'Browser client', ['Hosts the role-specific web application.', 'Changing browsers requires a new login.'], 24, 140, 355, 165, kind='node')
    box(p, 'app', '«node»', 'Application server', ['Hosts the modular application.', 'Dates transactions and renders edition files.'], 535, 140, 355, 165, kind='node')
    box(p, 'db', '«node»', 'Database server', ['Runs PostgreSQL 16.', 'Stores official data, revisions and audit records.'], 1045, 140, 355, 165, kind='node')
    for source, target, protocol in [('browser', 'app', 'HTTPS · requests / files'), ('app', 'db', 'SQL · reads / writes')]:
        p.edge(protocol, 'endArrow=none;labelBackgroundColor=#ffffff;', source=source, target=target,
               kind='communication_path', meta={'name': protocol})
    return p


def _schema_tables():
    tables = []

    def table(c, r, name, rows, keys):
        tables.append((c, r, name, rows, keys))

    table(0, 0, 'competition_event', ['event_id uuid PK', 'tournament_id uuid FK → tournament.id', 'name text', 'bow_class text', 'kind text', 'gender text'],
          ['UQ (tournament_id, kind, bow_class, gender)'])
    table(0, 1, 'rule_set', ['event_id uuid FK → competition_event.event_id', 'version integer', 'tie_break_order text[]', 'shoot_off_boundaries integer[]', 'substitution_deadline timestamptz', 'set_points_to_win smallint · match_ends smallint'],
          ['PK (event_id, version)', 'CHECK (version > 0)'])
    table(0, 2, 'ranking_table', ['table_id uuid PK', 'round_id uuid FK → competition_round.id', 'event_id uuid · rule_version integer', 'state ranking_state', 'finalized_by uuid? FK → user_account.id'],
          ['FK (event_id, rule_version) → rule_set(event_id, version)'])
    table(0, 3, 'match_result', ['match_id uuid PK/FK → match.id', 'event_id uuid · rule_version integer', 'side_a jsonb · side_b jsonb', 'loser_round_id uuid? FK → competition_round.id', 'loser_one_arrow_average numeric(5,3)?'],
          ['FK (event_id, rule_version) → rule_set(event_id, version)', 'BR-20: round UP to 0.001 before storage.'])
    table(1, 0, 'scorecard', ['card_id text PK (also printed paper identifier)', 'assignment_id uuid? FK → target_assignment.id', 'match_side_id uuid? FK → match_side.id', 'assigned_to uuid FK → user_account.id', 'version integer · state card_state'],
          ['UQ (assignment_id) · UQ (match_side_id)', 'CHECK (num_nonnulls(assignment_id, match_side_id) = 1)'])
    table(1, 1, 'scorecard_revision', ['card_id text FK → scorecard.card_id', 'version integer · state card_state', 'entered_by uuid? FK → user_account.id', 'verified_by uuid? FK → user_account.id', 'athlete_signed boolean · scorer_signed boolean', 'paper_total smallint? · paper_tens smallint? · paper_xs smallint?', 'entry_mode entry_mode', 'paper_original_1_ref text? · paper_original_2_ref text?'],
          ['PK (card_id, version) · immutable revision', 'PaperFallback submission requires two distinct signed original references.', 'CHECK (verified_by IS NULL OR (entered_by IS NOT NULL AND verified_by <> entered_by))'])
    table(1, 2, 'arrow_value', ['card_id text · version integer', 'end_no smallint · position smallint', 'value text?   (NULL = no entry, not M)'],
          ['PK (card_id, version, end_no, position)', 'FK (card_id, version) → scorecard_revision', "CHECK (value IN ('M','1','2','3','4','5','6','7','8','9','10','X'))"])
    table(1, 3, 'ranking_input', ['table_id uuid FK → ranking_table.table_id', 'card_id text · version integer'],
          ['PK (table_id, card_id)', 'FK (card_id, version) → scorecard_revision', 'Pins the exact counted revision; never a mutable head.'])
    table(2, 0, 'lineup', ['team_entry_id uuid FK → team_entry.id', 'version integer', 'manager_notice_no text?', 'notice_received_at timestamptz?', 'confirmed_at timestamptz'],
          ['PK (team_entry_id, version)', 'Compare documented notice receipt against the cutoff.'])
    table(2, 2, 'lineup_member', ['team_entry_id uuid · version integer', 'athlete_id uuid FK → athlete.id'],
          ['PK (team_entry_id, version, athlete_id)', 'FK (team_entry_id, version) → lineup'])
    table(2, 3, 'match_side', ['id uuid PK · match_id uuid FK → match.id', 'entry_id uuid? FK → entry.id', 'lineup_version integer?'],
          ['FK (entry_id, lineup_version) → lineup(team_entry_id, version)', 'CHECK (lineup_version IS NULL OR entry_id IS NOT NULL)', 'Team cards require both sides’ confirmed lineup versions.'])
    table(2, 4, 'decision', ['decision_no text PK · kind text', 'decided_by uuid FK → user_account.id', 'entry_id uuid? FK → entry.id', 'match_side_id uuid? FK → match_side.id'],
          ['CHECK (num_nonnulls(entry_id, match_side_id) = 1)',
           "CHECK ((entry_id IS NOT NULL AND kind IN ('QualificationStatus', 'EntryDSQ', 'Eligibility')) OR "
           "(match_side_id IS NOT NULL AND kind IN ('Forfeit', 'NoShow', 'MatchDSQ')))"])
    table(1, 4, 'scoring_call', ['id uuid PK · card_id text · version integer', 'end_no smallint · kind text', 'judge_id uuid FK → user_account.id', 'value_before text · value_after text', 'rule_ref text · reason text'],
          ['FK (card_id, version) → scorecard_revision'])
    table(2, 1, 'audit_entry', ['audit_id bigint GENERATED ALWAYS AS IDENTITY PK', 'actor_id uuid FK → user_account.id', 'action text · target_ref text', 'old_value jsonb? · new_value jsonb?', 'recorded_at timestamptz'],
          ['Append only; one transaction with the domain change.'])
    table(3, 0, 'publication_scope', ['scope_id uuid PK', 'event_id uuid FK → competition_event.event_id', 'round_id uuid? FK → competition_round.id'],
          ['UQ NULLS NOT DISTINCT (event_id, round_id)', 'NULL round denotes an event-wide release.', 'Scope row lock serializes release and source invalidation.'])
    table(3, 1, 'result_edition', ['edition_id uuid PK · scope_id uuid FK → publication_scope.scope_id', 'version integer · state edition_state', 'approved_by uuid FK → user_account.id · source_revisions jsonb', 'published_at timestamptz · snapshot jsonb · pdf bytea', 'supersedes_id uuid? UQ FK → result_edition.edition_id'],
          ['UQ (scope_id, version)', "UNIQUE INDEX (scope_id) WHERE state <> 'Superseded'", 'The issued PDF and snapshot are immutable; the edition status may change.'])
    table(3, 2, 'final_placing', ['edition_id uuid FK → result_edition.edition_id', 'entry_id uuid FK → entry.id', 'rank integer · basis placing_basis', 'round_lost uuid? FK → competition_round.id', 'one_arrow_average numeric(5,3)?'],
          ['PK (edition_id, entry_id) · CHECK (rank > 0)', 'No uniqueness constraint on rank: tied ranks are valid.'])
    return tables


SCHEMA_TABLES = _schema_tables()


def schema():
    p = sheet('Database schema', 'PostgreSQL 16  /  Key physical tables',
              'Selected columns and constraints. PK = primary key. FK → table.column. UQ = unique. ? = nullable. Unmarked columns are NOT NULL. Straight lines highlight selected foreign keys.', 2080, 1900)
    cols = [24, 540, 1056, 1572]
    for i, s in enumerate(['RULES / FINALIZATION', 'CARD HISTORY / COUNTED INPUTS', 'LINEUPS / AUDIT', 'PUBLICATION']): section(p, s, cols[i], 105, 470)
    for c, r, name, rows, keys in SCHEMA_TABLES:
        classifier(p, name, 'PostgreSQL table', rows, keys, cols[c], 152 + 313*r, 470, 244,
                   BLUE if c%2 else PALE, table=True)
    for child, parent in [('rule_set','competition_event'), ('ranking_table','rule_set'), ('scorecard_revision','scorecard'), ('arrow_value','scorecard_revision'), ('result_edition','publication_scope'), ('final_placing','result_edition')]:
        link(p, child, parent, 'FK', ('T', 'B'), 'fk')
    text(p, '<b>Card version:</b> authorize the operator, lock the head and compare the expected version before appending a revision. Reassignment changes the assignee, not authorship.', 24, 1680, 2010, 44)
    text(p, '<b>Edition version:</b> under the scope lock, recheck eligibility, sources and base version; supersede the predecessor before inserting its replacement in the same transaction.', 24, 1730, 2010, 44)
    text(p, '<b>Other FK targets:</b> tournament, competition_round, match, target_assignment, team_entry, athlete, user_account and entry use uuid primary keys.', 24, 1780, 2010, 44)
    text(p, '<b>Database enums:</b> card_state, ranking_state and edition_state use lifecycle values. entry_mode distinguishes Paired and PaperFallback evidence. placing_basis follows BR-20.', 24, 1830, 2010, 44)
    return p


def build():
    class_pages = [entities(), controls(), boundaries()]
    return [(OUT / 'preliminary-architecture', [subsystem()]),
            (OUT / 'improved-architecture', [improved()]),
            (OUT / 'design-classes', class_pages),
            (OUT / 'packages', [packages(class_pages)]),
            (OUT / 'components', [components()]),
            (OUT / 'deployment', [deployment()]),
            (OUT / 'database-schema', [schema()])]
