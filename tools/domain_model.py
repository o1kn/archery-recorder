"""Analysis entities and named relationships. Multiplicities belong to their drawn ends."""
from typing import NamedTuple


class Entity(NamedTuple):
    name: str
    attributes: tuple[str, ...]


ENTITIES = {entity.name: entity for entity in (
    Entity('Tournament', ('name: String', 'venue: String', 'startDate: Date', 'endDate: Date')),
    Entity('Event', ('division: Recurve | Compound | Barebow', 'gender: Men | Women | Mixed',
                     'ageClass: Open | U21 | U18 | U15 | 50+',
                     'type: Individual | Team | MixedTeam', 'status: Draft | Open | Closed',
                     'substitutionDeadline: DateTime [0..1]')),
    Entity('Round', ('kind: Qualification | MatchPlay', 'stage: String [0..1]', 'distanceM: Integer',
                     'endCount: Integer', 'arrowsPerEnd: Integer')),
    Entity('MemberAssociation', ('code: String', 'name: String')),
    Entity('Athlete', ('athleteNo: String', 'name: String', 'gender: Male | Female')),
    Entity('Entry', ('entryNo: String', 'status: Active | Withdrawn | Disqualified', 'statusNote: Text [0..1]')),
    Entity('Match', ('matchNo: String', 'status: Paired | Ready | Scoring | ReadyToFinalize | Finalized | Bye',
                     'outcome: Score | ShootOff | Forfeit | Bye [0..1]', 'byeNotice: Text [0..1]',
                     'reviewRequired: Boolean')),
    Entity('Scorecard', ('cardNo: String', 'targetButt: Integer', 'position: A | B | C | D', 'detail: AB | CD',
                         'cardPair: ElectronicAndPaper | TwoPaper',
                         'revision: Integer',
                         'status: NotEntered | Draft | Submitted | Returned | OnHold | Verified | Void',
                         'voidReason: Text [0..1]',
                         'writtenTotal: Integer [0..1]', 'written10s: Integer [0..1]',
                         'writtenXs: Integer [0..1]', 'written9s: Integer [0..1]',
                         'athleteSigned: Boolean', 'scorerSigned: Boolean',
                         '/total: Integer [0..1]', '/tens: Integer', '/xs: Integer', '/nines: Integer')),
    Entity('End', ('endNo: Integer', 'kind: Regular | ShootOff', '/endTotal: Integer', '/setPoints: Integer [0..1]')),
    Entity('Arrow', ('seq: Integer', 'value: M | 1..10 | X [0..1]', 'forfeited: Boolean',
                     'judgeInitials: String [0..1]', 'closestRank: Integer [0..1]')),
    Entity('Correction', ('reason: Text', 'oldValue: ArrowValue', 'newValue: ArrowValue', 'correctedAt: DateTime')),
    Entity('Ranking', ('kind: Qualification | Final', 'status: Provisional | Official', 'version: Integer',
                       'publishedAt: DateTime [0..1]', '/cutoffResolved: Boolean')),
    Entity('RankingEntry', ('rank: Integer [0..1]', 'total: Integer [0..1]', 'tens: Integer [0..1]',
                            'xs: Integer [0..1]', 'nines: Integer [0..1]',
                            'status: Withdrawn | Disqualified | ShortTeam [0..1]')),
    Entity('User', ('name: String', 'role: ResultsManager | Scorer | Judge')),
)}


class Relation(NamedTuple):
    source: str
    target: str
    kind: str
    source_mult: str
    target_mult: str
    name: str


RELATIONS = (
    Relation('Tournament', 'Event', 'composition', '1', '1..*', 'includes'),
    Relation('Event', 'Round', 'composition', '1', '1..*', 'consists of'),
    Relation('Event', 'Entry', 'composition', '1', '0..*', 'accepts'),
    Relation('MemberAssociation', 'Athlete', 'association', '1', '0..*', 'registers'),
    Relation('Entry', 'Athlete', 'association', '0..*', '1..3', 'is formed by'),
    Relation('Round', 'Match', 'composition', '1', '0..*', 'schedules'),
    Relation('Match', 'Entry', 'association', '0..*', '1..2', 'is contested by'),
    Relation('Match', 'Entry', 'association', '0..*', '0..1', 'is won by'),
    Relation('Scorecard', 'Entry', 'association', '0..*', '1', 'records'),
    Relation('Scorecard', 'Round', 'association', '0..*', '1', 'is shot in'),
    Relation('Scorecard', 'Match', 'association', '0..2', '0..1', 'scores'),
    Relation('Scorecard', 'End', 'composition', '0..1', '0..*', 'contains'),
    Relation('RankingEntry', 'End', 'composition', '0..1', '0..*', 'records cutoff shoot-off'),
    Relation('End', 'Arrow', 'composition', '1', '1..*', 'contains'),
    Relation('Correction', 'Arrow', 'association', '0..*', '1', 'corrects'),
    Relation('User', 'Correction', 'association', '1', '0..*', 'approves'),
    Relation('User', 'Scorecard', 'association', '1', '0..*', 'is assigned'),
    Relation('User', 'Scorecard', 'association', '0..1', '0..*', 'enters'),
    Relation('User', 'Scorecard', 'association', '0..1', '0..*', 'verifies'),
    Relation('Ranking', 'Event', 'association', '0..*', '1', 'ranks'),
    Relation('Ranking', 'Ranking', 'association', '0..*', '0..1', 'uses qualification source'),
    Relation('Ranking', 'RankingEntry', 'composition', '1', '0..*', 'lists'),
    Relation('RankingEntry', 'Entry', 'association', '0..*', '1', 'places'),
    Relation('RankingEntry', 'Scorecard', 'association', '0..*', '0..*', 'counts'),
)
