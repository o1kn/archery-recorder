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
    'a1': ('ResultsManagerClient', ['A1 · EventConfigUI, EntryListUI, ScorecardSetupUI, PublicationUI, LookupUI, LoginUI']),
    'a2': ('ScorerClient', ['A2 · ScoreEntryUI, LoginUI']),
    'a3': ('JudgeClient', ['A3 · VerificationUI, RankingUI, MatchResultUI, CorrectionUI, LoginUI']),
    'a4': ('ViewerClient', ['A4 · ScoreboardUI, LookupUI', 'Read only, without sign-in.']),
}


def subsystem(evaluated=False):
    if evaluated:
        p = sheet('Evaluated design', 'Improved architecture',
                  'The same four clients share ARSService. Bold text and notes show the checks added after evaluation.', 1490, 940)
    else:
        p = sheet('Subsystem structuring', 'Preliminary architecture',
                  'Multiple Client/Single Service: each role has its own screens. All sessions use the same service.', 1490, 790)

    def change(line):
        return [f'<b>{line}</b>'] if evaluated else []

    container(p, 'ars', '«software system»', 'Archery Recorder System', 440, 100, 798, 664, '#fafcfb')
    container(p, 'svc', '«service» «subsystem»', 'ARSService', 30, 50, 738, 592, parent='ars')
    for i, (key, (name, lines)) in enumerate(CLIENTS.items()):
        rule = change('Send expectedVersion on updates.') if key != 'a4' else []
        box(p, key, '«user interaction» «client» «subsystem»', name, lines + rule,
            24, 152 + 150*i, 330, 136, BLUE, 'class')
        link(p, key, 'svc', '0..* : 1', ('R', (0, (70 + 150*i)/592)), 'assoc')

    box(p, 'access', '«coordinator»', 'Request handling',
        ['SessionService signs operators in. CommandGateway routes each command.'] +
        change('Check role and card assignment (BR-12). Run each write in one transaction.'),
        24, 58, 690, 120, kind='class', parent='svc')
    modules = [
        ('setup', 'Setup', ['UC-01 to UC-03', 'Events, entries, pairings, card issue and reassignment.']),
        ('ranking', 'Ranking and matches', ['UC-06 to UC-08', 'Entry status, rankings, match results and corrections.'] +
         change('RankingControl and MatchControl request card closure.')),
        ('publication', 'Publication', ['UC-09, UC-10', 'Publish a ranking or retrieve a published version.'] +
         change('Render the PDF before locking the event.')),
        ('scoring', 'Scoring', ['UC-04, UC-05', 'Record scores and check signed scorecards.'] +
         change('ScorecardControl also closes outstanding cards for UC-06 and UC-07.')),
        ('live', 'Live scores', ['UC-11', 'LiveScoreCoordinator sends provisional rows and removes ineligible rows.']),
        ('files', 'Entry and result files', ['EntryFileReader reads CSV.', 'ResultExportWriter produces PDF and CSV.']),
    ]
    for i, (key, name, lines) in enumerate(modules):
        row, col = divmod(i, 3)
        tag, fill = ('«input/output»', BLUE) if key == 'files' else ('«subsystem»', PALE)
        box(p, key, tag, name, lines, 24 + col*238, 196 + row*193, 214, 175, fill, 'class', 'svc')
    storage = ['Competition records and audit history.'] + change('Card revisions and immutable published snapshots.')
    box(p, 'db', '«data store»', 'ARS database', storage, 1290, 361, 176, 170, GOLD, 'class')
    link(p, 'svc', 'db', '1 : 1', kind='assoc')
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
              'Fourteen domain classes and one design-only audit record. Selected associations are shown; the analysis class diagram gives the complete graph.', 1832, 1410)
    rows = [
        [('Tournament', 'covers(date: Date): Boolean'), ('Event', ['revise(details: EventDetails, rounds: RoundSpec[*]): void', 'open(): void']), ('Round', 'isMatchPlay(): Boolean'), ('Match', 'finalize(winner: EntryId, outcome: Outcome): void')],
        [('MemberAssociation', 'identifies(code: String): Boolean'), ('Athlete', 'matches(number: String): Boolean'),
         ('Entry', ['replaceMember(outgoing: AthleteId, replacement: AthleteId, noticeTime: DateTime): void', 'setStatus(status: EntryStatus, reason: Text): void']),
         ('Scorecard', ['setScorer(scorer: UserId): void', 'verify(judge: UserId): void', 'markVoid(reason: Text): void'])],
        [('User', 'hasRole(role: Role): Boolean'), ('Correction', 'apply(arrow: ArrowNo): void'), ('Arrow', 'scoredValue(): Integer'), ('End', 'sumArrows(): Integer')],
        [('AuditEntry', 'changes(): ChangeSet'), ('Ranking', 'makeOfficial(): void'), ('RankingEntry', 'isRanked(): Boolean')],
    ]
    positions = {}
    for r, row in enumerate(rows):
        for c, (name, op) in enumerate(row):
            positions[name] = (c, r)
            audit = name == 'AuditEntry'
            attrs = ['actor: UserId', 'recordedAt: DateTime', 'action: Text', 'targetRef: Text', 'oldValue, newValue: Text [0..1]'] if audit else ENTITIES[name].attributes
            if name == 'Scorecard':
                attrs = (*attrs, 'revision: Integer')
            classifier(p, name, 'design record' if audit else 'entity', attrs, op if isinstance(op, list) else [op],
                       24 + 466*c, [104, 383, 842, 1076][r], 355, [193, 387, 160, 180][r], GOLD if audit else PALE)
    directions = {(1, 0): ('▶', ('R', 'L')), (-1, 0): ('◀', ('L', 'R')),
                  (0, 1): ('▼', ('B', 'T')), (0, -1): ('▲', ('T', 'B'))}
    for rel in RELATIONS:
        if rel.source == rel.target == 'Ranking':
            link(p, 'Ranking', 'Ranking', f'{rel.name} · {rel.source_mult} : {rel.target_mult}',
                 ((.18, 1), (.82, 1)), 'assoc', [(554, 1330), (781, 1330)])
            continue
        if rel.name == 'enters':
            link(p, rel.source, rel.target, f'enters ▶ · {rel.source_mult} : {rel.target_mult}',
                 ('T', (.22, 1)), 'assoc', [(201.5, 806), (1500, 806)])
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
        ('ScorecardSetupCoordinator', 'UC-03', ['loadRound(round: RoundId): RoundSheet', 'recordPairings(round: RoundId, pairings: Pairing[*]): MatchId[*]', 'recordBye(match: MatchId, entry: EntryId, byeNotice: Text): void', 'createCards(round: RoundId, assignments: Assignment[*]): CardId[*]', 'reassignScorer(card: CardId, scorer: UserId, expectedVersion: Integer): CardRef'], 'AssignmentValidator', 'business logic', ['check(round: RoundId, proposed: Assignment[*], issued: Placement[*]): Issues', 'checkPairings(round: RoundId, pairings: Pairing[*]): Issues', 'checkBye(match: MatchId, entry: EntryId, byeNotice: Text): Issues']),
        ('CorrectionCoordinator', 'UC-08', ['preview(change: ArrowChange): Impact', 'apply(change: ArrowChange, impact: Impact): Receipt'], 'ImpactAnalyzer', 'algorithm', ['analyze(change: ArrowChange): Impact', 'recheck(impact: Impact): Boolean']),
        ('PublicationCoordinator', 'UC-09', ['preview(event: EventId, kind: RankingKind): Preview', 'publish(approved: Preview): RankingRef'], 'FinalRankingCalculator', 'algorithm', ['compile(qualification: RankingRef, matches: MatchId[*]): RankingRow[*]']),
        ('LookupCoordinator', 'UC-10', ['find(criteria: LookupCriteria): RankingRef[*]', 'detail(version: RankingRef): RankingView', 'export(version: RankingRef, format: Format): FileRef'], 'IRankingRepository', 'interface', ['findPublished(criteria: LookupCriteria): RankingRef[*]', 'readPublished(version: RankingRef): RankingView']),
        ('LiveScoreCoordinator', 'UC-11', ['subscribe(event: EventId, round: RoundId): ScoreFeed', 'cardChanged(card: CardId, revision: Integer): void', 'unsubscribe(feed: ScoreFeed)'], 'LiveScoreboard', 'algorithm', ['build(cards: CardRef[*]): ScoreRow[*]'])]
    actor = {'UC-08': 'A3', 'UC-10': 'A1, A4', 'UC-11': 'A4'}
    for i, (n, uc, ops, peer, tag, other_ops) in enumerate(rows):
        y = 145 + 207*i
        h = 165 if uc == 'UC-03' else 155
        classifier(p, n, 'coordinator', [], ops, xs[0], y, 400, h,
                   trace=actor.get(uc, 'A1')+' · '+uc)
        classifier(p, peer, tag, [], other_ops, xs[1], y, 405, h, BLUE)
        link(p, n, peer, kind='use')
    link(p, 'ScorecardSetupCoordinator', 'ScorecardControl', 'issue · reassign', ports=((.88, 0), (0, .801)), kind='use',
         points=[(376, 533), (958, 533), (958, 415)])
    link(p, 'ScorecardSetupCoordinator', 'MatchControl', 'recordPairing · recordBye · markReady', ports=((.96, 1), (0, .5)), kind='use',
         points=[(408, 745), (978, 745), (978, 1041)])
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
    c('RankingControl', 'state dependent control', 2, 545, 210, ['state: RankingState'],
      ['recordStatus(entry: EntryId, status: EntryStatus, reason: Text): void',
       'compute(event: EventId, entries: EntryId[*]): RankingRef', 'finalize(ranking: RankingRef, inputs: SourceVersions): RankingRef',
       'recordCutoff(ranking: RankingRef, sides: ShootOffSide[2..*]): ShootOffOrder', 'nextVersion(ranking: RankingRef): RankingRef'], trace='A3 · UC-06, UC-08')
    c('RankingCalculator', 'algorithm', 3, 520, 112, [], ['rank(cards: CardRef[*], entries: EntryId[*], round: RoundId): RankingRow[*]'])
    c('SeedCalculator', 'algorithm', 3, 650, 102, [], ['seed(entries: EntryId[*], cards: CardRef[*]): Seed[*]'])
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
    link(p, 'RankingControl', 'ScorecardControl', 'voidCard', ports=('T', 'B'), kind='use')
    link(p, 'MatchControl', 'ScorecardControl', 'voidCard', ports=((0, .15), (0, .91)), kind='use',
         points=[(1001, 952), (1001, 452)])
    for src, dst, exit_y in [('ScorecardControl', 'AuthorizationPolicy', .128), ('ScorecardControl', 'ScoreCalculator', .475),
                             ('RankingControl', 'RankingCalculator', .15), ('RankingControl', 'SeedCalculator', .74)]:
        link(p, src, dst, ports=((1, exit_y), 'L'), kind='use')
    link(p, 'RankingControl', 'ShootOffComparator', 'F-09 cutoff tie → F-13', ports=((1, .94), (0, .27)), kind='use')
    link(p, 'MatchControl', 'ShootOffComparator', 'F-13 match tie', ports=((1, .12), (0, .73)), kind='use')
    link(p, 'MatchControl', 'MatchScoringPolicy', 'F-11 / F-12', ports=((1, .55), 'L'), kind='use')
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
              'Operators sign in to change records. Viewers have read-only access. File modules run inside the application server.', 1770, 1300)
    for x, label in [(24, 'ACTOR-FACING BOUNDARY CLASSES'), (937, 'PROVIDED INTERFACES AND ADAPTERS')]: section(p, label, x, 100, 750)
    uis = [
        ('EventConfigUI', 'A1 · UC-01', 'save(details: EventDetails): EventId', 'ICommand'),
        ('EntryListUI', 'A1 · UC-02', 'import(file: FileRef): EntryCheck', 'ICommand'),
        ('ScorecardSetupUI', 'A1 · UC-03', ['create(plan: AssignmentPlan): CardId[*]', 'reassignScorer(card, scorer, expectedVersion): CardRef'], 'ICommand'),
        ('PublicationUI', 'A1 · UC-09', 'approve(preview: Preview): RankingRef', 'ICommand'),
        ('LookupUI', 'A1, A4 · UC-10', 'detail(version: RankingRef): RankingView', 'IRankingRead'),
        ('ScoreboardUI', 'A4 · UC-11', ['subscribe(event: EventId, round: RoundId): ScoreFeed', 'push(changed: ScoreRow[*], removed: RowKey[*]): void'], 'IScoreFeed'),
        ('ScoreEntryUI', 'A2 · UC-04', 'submit(card: CardId, values: CardValues, expectedVersion: Integer): CardRef', 'ICommand'),
        ('VerificationUI', 'A3 · UC-05', 'verify(card: CardId, expectedVersion: Integer): CardRef', 'ICommand'),
        ('RankingUI', 'A3 · UC-06', ['recordStatus(entry: EntryId, status: EntryStatus, reason: Text): void', 'finalize(ranking: RankingRef): RankingRef'], 'ICommand'),
        ('MatchResultUI', 'A3 · UC-07', ['recordForfeit(id: MatchId, winner: EntryId): Outcome', 'finalize(id: MatchId): Outcome'], 'ICommand'),
        ('CorrectionUI', 'A3 · UC-08', 'preview(change: ArrowChange): Impact', 'ICommand'),
        ('LoginUI', 'A1, A2, A3', 'login(credentials: Credentials): SessionRef', 'ISession')]
    for i, (n, actor, op, port) in enumerate(uis):
        classifier(p, n, 'boundary', ['requires: '+port], op if isinstance(op, list) else [op],
                   24+429*(i%2), 145+160*(i//2), 397, 137, trace=actor)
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
    text(p, 'ScoreEntryUI uses the paper code and expected revision. Worklists omit Void cards. Authorized operators can read the reason but cannot reopen or reassign the card.', 24, 1090, 1700, 45)
    text(p, 'LookupCoordinator lets A1 view and download published versions and A4 view them. Downloads use the published version, never the current scorecards.', 24, 1150, 1700, 45)
    text(p, 'ScoreboardUI requires no sign-in. IScoreFeed replaces all rows on opening or reconnecting, then sends changed rows and removed row keys (DD-23).', 24, 1210, 1700, 45)
    return p


def improved():
    p = subsystem(evaluated=True)
    notes = [
        ('n_card', '{card lock}', 'Use SELECT … FOR UPDATE. Reject a stale revision or a write to a Void card (DD-03). Keep its reason and evidence.', 24, 'scoring', (.20, 1)),
        ('n_judge', '{verifier ≠ enterer}', 'Compare the Judge with the recorded enterer, even after a transfer or role change (DD-02, BR-12).', 389, 'scoring', (.75, 1)),
        ('n_event', '{event lock}', 'Lock the event, then the match if applicable, then affected cards in number order. Recheck before closure or publication (DD-06, DD-21).', 754, 'svc', 'B'),
        ('n_audit', '{audit in the same transaction}', 'Insert AuditEntry before commit. A failed write rolls back both the change and its audit record (DD-04).', 1119, 'db', 'B'),
    ]
    for cid, name, body, x, target, port in notes:
        p.vertex(f'<b>{name}</b><br>{body}', x, 798, 347, 114,
                 'shape=note;size=16;html=1;whiteSpace=wrap;align=left;verticalAlign=middle;spacingLeft=10;spacingRight=10;'
                 f'fontSize=13;fillColor=#fffbe6;strokeColor={INK};{FONT}', cid=cid, kind='note', meta={'text': plain(f'{name} {body}')})
        a = PORTS[port] if isinstance(port, str) else port
        p.edge('', f'html=1;dashed=1;endArrow=none;strokeColor={INK};exitX=0.5;exitY=0;entryX={a[0]};entryY={a[1]};',
               source=cid, target=target, kind='anchor', meta={'name': ''})
    return p


def tasks():
    p = sheet('Concurrent tasks', 'Concurrent task architecture',
              'Active tasks have bold borders; passive objects run in the task that calls them. Requests are synchronous with a reply (DD-17); the score stream is one-way (DD-23).', 1500, 920)
    for name, x, y, w, h in [('«node» Browser client', 24, 112, 360, 786),
                             ('«node» Application server', 560, 112, 440, 786),
                             ('«node» Database server', 1100, 112, 376, 600),
                             ('«node» Backup store', 1100, 732, 376, 166)]:
        p.vertex(name, x, y, w, h, 'dashed=1;fillColor=none;', kind='package',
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
         ['One process per pooled connection.', 'Lock order where needed: event, match,', 'then cards by number (DD-03, DD-06, DD-21).'], 1120, 152, 336, 196, BLUE)
    box(p, 'db', '«data store»', 'ARS database', ['Domain, ranking and audit tables.', 'Readers see committed data.'], 1120, 400, 336, 140, GOLD)
    task(p, 'wal', '«event driven» «task»', 'WAL archiver',
         ['PostgreSQL process; copies each completed', 'WAL segment to the backup store (DD-20).'], 1120, 592, 336, 96, BLUE)
    box(p, 'bk', '«data store»', 'Backup store', ['Archived WAL segments and base backups.'], 1120, 770, 336, 96, GOLD)
    task(p, 'a4', '«user interaction» «multiple-instance task»', 'ViewerSession',
         ['One instance per open board or lookup (A4).', 'Opens the stream, takes all rows,', 'then applies changes in stream order.'], 44, 716, 320, 160)
    task(p, 'feed', '«event driven» «task»', 'ScoreFeedPublisher',
         ['After commit, cardChanged triggers a fresh read.', 'LiveScoreboard rebuilds the round. Send changed', 'rows and removed row keys in stream order.'], 580, 740, 400, 136)
    for src, y in (('a1', .2), ('a2', .5), ('a3', .8)):
        link(p, src, 'rh', 'HTTPS request / reply', ('R', (0, y)))
    link(p, 'rh', 'pg', 'SQL / rows')
    link(p, 'rh', 'passive', 'executes', ('B', 'T'), kind='use')
    link(p, 'passive', 'pool', 'acquire / release', ('B', 'T'))
    link(p, 'feed', 'pool', 'acquire / release', ('T', 'B'))
    link(p, 'pg', 'db', 'lock, read, write', ('B', 'T'), kind='use')
    link(p, 'wal', 'db', 'read WAL', ('T', 'B'), kind='use')
    link(p, 'wal', 'bk', 'copy each completed segment', ('B', 'T'), kind='use')
    link(p, 'rh', 'feed', 'queue · cardChanged after commit', ((1, .9), (1, .2)), kind='signal', points=[(1020, 328), (1020, 767)])
    link(p, 'feed', 'a4', 'async · SSE rows and removals', ('L', 'R'), kind='signal')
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
              'A socket requires an interface. The adjoining ball provides it. Squares mark service ports; solid arrows show delegation.',
              1660, 784)

    def component(key, name, lines, x, y, w, h, tag='', fill=PALE, parent='1'):
        box(p, key, '«component»' + tag, name, lines, x, y, w, h, fill, parent=parent)
        icon(p, key, w)

    for key, y in [('a2', 151), ('a3', 284), ('a1', 417), ('a4', 590)]:
        component(key, CLIENTS[key][0], [], 24, y, 244, 98, fill=BLUE)
    container(p, 'svc', '«component» «executable»', 'ARSService', 500, 104, 708, 642, '#fafcfb', 'component')
    icon(p, 'svc', 708)
    # Inner component coordinates are local to the executable.
    for key, name, lines, x, y, w, h in [
        ('access', 'Access', ['SessionService', 'CommandGateway'], 46, 60, 244, 260),
        ('pub', 'Publication', ['PublicationCoordinator', 'LookupCoordinator'], 46, 388, 244, 122),
        ('live', 'Live scores', ['LiveScoreCoordinator'], 46, 538, 244, 84),
        ('setup', 'Setup', ['UC-01 to UC-03'], 386, 60, 256, 92),
        ('score', 'Scoring', ['UC-04, UC-05'], 386, 166, 256, 92),
        ('rank', 'Ranking and matches', ['UC-06 to UC-08'], 386, 300, 256, 92),
    ]:
        component(key, name, lines, x, y, w, h, parent='svc')
    for key, offset in [('setup', 46), ('score', 152), ('rank', 258)]:
        link(p, 'access', key, ports=((1, offset/260), 'L'), kind='use')
    link(p, 'access', 'pub', ports=('B', 'T'), kind='use')
    link(p, 'rank', 'score', ports=('T', 'B'), kind='use')

    def assembly(name, x, y, consumers, provider):
        # A short horizontal approach keeps the socket upright when several clients share it.
        for client, fraction in consumers:
            p.edge('', f'exitX=1;exitY={fraction};endArrow=halfCircle;endFill=0;endSize=12;',
                   source=client, tp=(x, y), points=[(x-22, y)], kind='connector')
        p.edge('', 'exitX=0;exitY=0.5;endArrow=oval;endFill=0;endSize=14;',
               source=provider, tp=(x, y), kind='connector')
        text(p, name, x+21, y-28, 134, 23, 13, ACCENT, True)

    def port(name, x, y):
        return p.vertex('', x-506, y-110, 12, 12, 'strokeWidth=1.4;', cid=name, kind='port', parent='svc')

    for name, y, clients, module, offset in [
        ('ISession', 200, [('a2', .30), ('a3', .24), ('a1', .20)], 'access', 36/260),
        ('ICommand', 344, [('a2', .70), ('a3', .74), ('a1', .50)], 'access', 180/260),
        ('IRankingRead', 540, [('a1', .80), ('a4', .30)], 'pub', 48/122),
        ('IScoreFeed', 684, [('a4', .74)], 'live', .5),
    ]:
        assembly(name, 368, y, clients, port(name, 500, y))
        p.edge('', f'exitX=1;exitY=0.5;entryX=0;entryY={offset};endArrow=open;',
               source=name, target=module, kind='connector')
    for name, y, module, offset, key, library in [
        ('IEntryFile', 210, 'setup', .5, 'reader', 'EntryFileReader'),
        ('IExport', 518, 'pub', 26/122, 'writer', 'ResultExportWriter'),
        ('IRankingRepository', 596, 'pub', 104/122, 'repo', 'RankingRepository'),
    ]:
        component(key, library, [], 1420, y-34, 216, 68, ' «library»', GOLD if key == 'repo' else BLUE)
        assembly(name, 1254, y, [(port(name, 1208, y), .5)], key)
        p.edge('', f'exitX=1;exitY={offset};entryX=0;entryY=0.5;endArrow=open;',
               source=module, target=name, kind='connector')
    return p


def deployment():
    p = sheet('Deployment', 'Deployment nodes and artifacts',
              'Browsers load one web client. Only the application talks to PostgreSQL. Backups stay on a separate machine (DD-20).',
              1500, 920, 'communication_path')

    def device(cid, name, x, y, w, h):
        container(p, cid, '«device»', name, x, y, w, h, BLUE, 'node')

    def runtime(cid, name, device_id, w, h):
        container(p, cid, '«executionEnvironment»', name, 16, 62, w, h, '#ffffff', 'node', device_id)

    def artifact(cid, name, parent, x, y, w, h, lines=()):
        box(p, cid, '«artifact»', name, lines, x, y, w, h, GOLD, 'artifact', parent)

    # draw.io rotates the cube's ports with direction=south. Map page sides back to local sides.
    def path(src, dst, label, start, end):
        link(p, src, dst, label, [(y, 1-x) for x, y in (start, end)], 'assoc')

    device('app', 'Application server', 544, 264, 382, 474)
    runtime('runtime', 'Application runtime', 'app', 340, 390)
    artifact('server', 'ars-server', 'runtime', 18, 64, 294, 176,
             ['«manifest» ARSService', 'EntryFileReader, ResultExportWriter,', 'RankingRepository'])
    artifact('web', 'ars-web-client', 'runtime', 18, 262, 294, 100, ['Browser files served over HTTPS.'])

    for i, name in enumerate(('Results office computer', 'Scorer tablet', 'Judge device', 'Venue screen or viewer device')):
        key = f'a{i+1}'
        device(key, f'A{i+1} · {name}', 24, 104 + 202*i, 352, 194)
        runtime(key+'.browser', 'Web browser', key, 310, 116)
        artifact(key+'.web', 'ars-web-client', key+'.browser', 16, 60, 268, 44)
        protocol = 'HTTPS · SSE · 0..* : 1' if i == 3 else 'HTTPS · 1..* : 1'
        path(key, 'app', protocol, PORTS['R'], (0, .08 + .28*i))

    device('db', 'Database server', 1080, 264, 394, 244)
    runtime('pg', 'PostgreSQL 16', 'db', 352, 164)
    artifact('data', 'ARS database', 'pg', 16, 60, 310, 82, ['Competition records and audit history.'])
    device('backup', 'Backup store', 1080, 614, 394, 162)
    artifact('wal', 'WAL archive', 'backup', 16, 64, 165, 70)
    artifact('base', 'Base backups', 'backup', 195, 64, 172, 70)
    path('app', 'db', 'SQL · 1 : 1', (1, .26), PORTS['L'])
    path('db', 'backup', 'WAL and base backup copy · 1 : 1', PORTS['B'], PORTS['T'])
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
