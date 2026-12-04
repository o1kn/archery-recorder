"""Domain facts shared by the overview and packaged analysis views."""
from typing import NamedTuple
from diagram_lib import klass


class Entity(NamedTuple):
    name: str
    attributes: tuple
    abstract: bool = False


ENTITIES = {
    'tour': Entity('Tournament', ('id: TournamentId', 'name: String', 'venue: String', 'startDate: Date', 'endDate: Date')),
    'ev': Entity('CompetitionEvent', ('id: EventId', 'type: Individual | Team | Mixed', 'bowClass: Recurve | Compound',
         'gender: Men | Women | Mixed', 'state: Draft | Open | Closed')),
    'rs': Entity('RuleSet', ('version: Integer', 'distanceM: Integer', 'ends: Integer', 'arrowsPerEnd: Integer',
         'matchScoring: Sets | Cumulative', 'tieBreakOrder: CountKind [*] {ordered}',
         'substitutionDeadline: DateTime', 'matchPlayChart: Text', 'shootOffBoundaries: Integer[*]',
         'basisNote: Text [0..1]', 'setPointsToWin: Integer', 'matchEnds: Integer',
         'makeUpAllowed: Boolean')),
    'rd': Entity('Round', ('kind: Qualification | Elimination', 'stage: String', 'sessions: Integer')),
    'ta': Entity('TargetAssignment', ('session: Integer', 'targetNo: Integer', 'position: A | B | C | D')),
    'rt': Entity('RankingTable', ('state: Open | Computed | ScoresOfficial | TiePending | Finalized | NeedsRecompute',
         'computedAt: DateTime [0..1]', 'finalizedBy: UserId [0..1]',
         'countedCards: (CardId, version)[*]')),
    'rr': Entity('RankingRow', ('rank, seed: Integer [0..1]', 'total: Integer [0..1]',
         'tens, xs, nines: Integer [0..1]', 'status: DNS | DNF | DSQ | ShortTeam [0..1]')),
    'ed': Entity('ResultEdition', ('version: Integer', 'scope: Event | Round',
         'state: Published | UnderAmendment | Superseded', 'publishedAt: DateTime',
         'pdfRef: FileRef')),
    'fp': Entity('FinalPlacing', ('rank: Integer', 'basis: MedalMatch | RoundLost | QualificationOnly',
         'roundLost: RoundId [0..1]', 'oneArrowAverage: Decimal(3) [0..1]')),
    'en': Entity('Entry', ('entryId: EntryId', 'state: Active | Withdrawn | DNS | DNF | DSQ'), True),
    'ie': Entity('IndividualEntry', ()),
    'te': Entity('TeamEntry', ('kind: Team | Mixed',)),
    'ath': Entity('Athlete', ('athleteId: AthleteId', 'fullName: String', 'gender: Male | Female',
         'bowClass: Recurve | Compound')),
    'del': Entity('Delegation', ('code: String', 'name: String', 'codeScheme: NOC | Province | Club')),
    'lu': Entity('Lineup', ('version: Integer', 'managerNoticeNo: String [0..1]', 'noticeReceivedAt: DateTime [0..1]', 'confirmedAt: DateTime')),
    'mt': Entity('Match', ('matchNo: String', 'isMedalMatch: Boolean',
         'state: AwaitingLineup | Ready | Scoring | ReadyToFinalize | ShootOffPending | Finalized '
         '| Bye')),
    'ms': Entity('MatchSide', ('side: A | B', 'isBye: Boolean')),
    'mr': Entity('MatchResult', ('winner: A | B', 'totalA: Integer [0..1]', 'totalB: Integer [0..1]',
         'placingA: Integer [0..1]', 'placingB: Integer [0..1]', 'finalizedBy: UserId',
         'loserRoundLost: RoundId [0..1]', 'loserOneArrowAverage: Decimal(3) [0..1]')),
    'set': Entity('MatchSet', ('setNo: Integer', 'scoreA: Integer', 'scoreB: Integer', 'setPointsA: Integer',
         'setPointsB: Integer')),
    'so': Entity('ShootOff', ('closestToCentre: A | B [0..1]',)),
    'soa': Entity('ShootOffArrow', ('side: A | B', 'value: ArrowValue', 'closestOrder: Integer [0..1]')),
    'dc': Entity('Decision', ('kind: Forfeit | NoShow | Disqualified | Absent | Eligibility', 'decisionNo: String',
         'decidedBy: UserId')),
    'am': Entity('Amendment', ('reportNo: String', 'reason: Text', 'oldValues: ArrowValue[*]', 'newValues: ArrowValue[*]',
         'approvedBy: UserId', 'approvedAt: DateTime')),
    'sc': Entity('Scorecard', ('cardId: CardId', 'state: NotEntered | Draft | Submitted | Returned | OnHold | Verified',
         'version: Integer', 'assignedTo: UserId', 'enteredBy: UserId [0..1]', 'verifiedBy: UserId [0..1]', 'returnReason: Text [0..1]',
         'verifiedAt: DateTime [0..1]', 'athleteSigned: Boolean', 'scorerSigned: Boolean',
         'paperTotal: Integer [0..1]', 'paperTens: Integer [0..1]', 'paperXs: Integer [0..1]',
         'paperOriginal1Ref: String [0..1]', 'paperOriginal2Ref: String [0..1]',
         'entryMode: Paired | PaperFallback')),
    'end': Entity('End', ('endNo: Integer', 'endTotal: Integer')),
    'ar': Entity('Arrow', ('position: Integer', 'value: M | 1..10 | X [0..1]', 'rescoreReason: Text [0..1]')),
    'call': Entity('ScoringCall', ('kind: LineCutter | Bouncer | PassThrough | Hanging | Embedded | HitInNock | WrongFace | '
         'ExcessArrows',
         'endNo: Integer', 'valueBefore: ArrowValue', 'valueAfter: ArrowValue', 'judgeId: UserId',
         'reason: Text', 'ruleRef: String')),
    'pen': Entity('Penalty', ('kind: EarlyOrLateShot | OutOfSequence | ReleaseOutsideTime | OverShootTeam | '
         'MultiArrowSameSpot',
         'endNo: Integer', 'forfeitedValue: ArrowValue', 'judgeId: UserId',
         'ruleRef: String = "13.3"')),
    'make': Entity('MakeUpRecord', ('reason: EquipmentFailure | Medical | LateArrival', 'arrowsAllowed: Integer',
         'arrowsShot: Integer', 'approvedBy: UserId')),
    'ua': Entity('UserAccount', ('userId: UserId', 'name: String', 'role: Officer | Scorekeeper | Judge')),
    'du': Entity('Duty', ('role: Scorekeeper | Judge', 'scope: Event | Target', 'session: Integer [0..1]')),
    'us': Entity('UserSession', ('sessionId: SessionId', 'userId: UserId', 'startedAt: DateTime',
         'pinVerified: Boolean')),
    'au': Entity('AuditEntry', ('who: UserId', 'when: DateTime', 'target: Identifier', 'action: String', 'oldValue: Text [0..1]',
         'newValue: Text [0..1]')),
}


def entity_box(page, key, x, y, w, *, parent='1', extra_lines=0, cid=None):
    entity = ENTITIES[key]
    klass(page, cid or key, 'entity', entity.name, entity.attributes, x, y, w=w, abstract=entity.abstract)
    box = page.items[-1]
    box['parent'] = parent
    box['h'] += 14 * extra_lines


class Relation(NamedTuple):
    kind: str
    source_mult: str = ''
    target_mult: str = ''
    name: str = ''
    source_role: str = ''
    target_role: str = ''


RELATIONS = {
    ('tour', 'ev'): Relation('composition', '1', '1..*'),
    ('ev', 'rs'): Relation('composition', '1', '1..*', '', '', 'versions'),
    ('ev', 'rd'): Relation('composition', '1', '1..*'),
    ('rd', 'ta'): Relation('composition', '1', '0..*'),
    ('ev', 'en'): Relation('composition', '1', '0..*'),
    ('rt', 'rd'): Relation('association', '0..*', '1', 'Ranks'),
    ('rt', 'rs'): Relation('association', '0..*', '1', 'Applies', '', 'applied'),
    ('rt', 'rr'): Relation('composition', '1', '0..*'),
    ('rr', 'en'): Relation('association', '0..*', '1', 'Lists'),
    ('ed', 'ev'): Relation('association', '0..*', '1', 'Publishes'),
    ('ed', 'ed'): Relation('association', '0..1', '0..1', 'supersedes'),
    ('ed', 'fp'): Relation('composition', '1', '0..*'),
    ('fp', 'en'): Relation('association', '0..*', '1', 'Places'),
    ('ie', 'en'): Relation('generalization'),
    ('te', 'en'): Relation('generalization'),
    ('ie', 'ath'): Relation('association', '0..*', '1', 'Represents'),
    ('te', 'del'): Relation('association', '0..*', '1', 'Represents'),
    ('del', 'ath'): Relation('association', '1', '1..*', 'Registers'),
    ('te', 'lu'): Relation('composition', '1', '0..*'),
    ('lu', 'ath'): Relation('association', '0..*', '2..3', 'Names', '', 'members'),
    ('ta', 'ath'): Relation('association', '0..*', '1', 'Places'),
    ('rd', 'mt'): Relation('composition', '1', '0..*'),
    ('mt', 'ms'): Relation('composition', '1', '2'),
    ('ms', 'en'): Relation('association', '0..*', '0..1', 'Is taken by'),
    ('ms', 'lu'): Relation('association', '0..*', '0..1', 'Uses'),
    ('mr', 'mt'): Relation('association', '0..1', '1', 'Concludes'),
    ('mr', 'rs'): Relation('association', '0..*', '1', 'Applies', '', 'applied'),
    ('mt', 'set'): Relation('composition', '1', '0..*'),
    ('mt', 'so'): Relation('composition', '1', '0..1'),
    ('mr', 'so'): Relation('association', '0..1', '0..1', 'Settled by'),
    ('so', 'soa'): Relation('composition', '1', '1..*'),
    ('dc', 'ms'): Relation('association', '0..1', '0..1', 'Rules on'),
    ('dc', 'en'): Relation('association', '0..*', '0..1', 'Rules on'),
    ('am', 'dc'): Relation('association', '0..1', '0..1', 'Revises'),
    ('am', 'sc'): Relation('association', '0..*', '0..1', 'Corrects'),
    ('sc', 'ta'): Relation('association', '0..1', '0..1', 'Scores'),
    ('sc', 'ms'): Relation('association', '0..1', '0..1', 'Scores'),
    ('sc', 'ua'): Relation('association', '0..*', '1', 'Assigned to'),
    ('sc', 'end'): Relation('composition', '1', '1..*'),
    ('end', 'ar'): Relation('composition', '1', '1..*'),
    ('sc', 'call'): Relation('composition', '1', '0..*'),
    ('sc', 'pen'): Relation('composition', '1', '0..*'),
    ('sc', 'make'): Relation('composition', '1', '0..*'),
    ('ua', 'du'): Relation('composition', '1', '0..*'),
    ('us', 'ua'): Relation('association', '0..*', '1', 'Opened by'),
}


