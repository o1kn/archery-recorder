"""Design-level sequence diagrams: design classes, repositories and transaction boundaries."""
from pathlib import Path
from diagram_lib import sequence

OUT = Path(__file__).resolve().parents[1] / "diagrams/design"

DB = ("db", "PostgreSQL", "database")
TX = ("tx", "UnitOfWork", "transaction")
GW = ("gw", "CommandGateway", "application service")
AUDIT = ("audit", "AuditRepository", "repository")

SUBMIT = ("UC-04 submit scorecard: design sequence", [
    ("a2", "Scorer", "actor"), ("ui", "ScoreEntryUI", "boundary"), GW,
    ("ctl", "ScorecardControl", "state dependent control"), TX,
    ("repo", "ScorecardRepository", "repository"), ("calc", "ScoreCalculator", "algorithm"), AUDIT, DB,
    ("feed", "ScoreFeedPublisher", "task"),
], [
    ("m", "a2", "ui", "1: Submit signed scorecard"),
    ("m", "ui", "gw", "2: submit(SubmitCard{card, values, expectedVersion}): Receipt"),
    ("s", "gw", "3: authenticate(session); requireRole(Scorer)"),
    ("m", "gw", "ctl", "4: submit(card: CardId, values: CardValues, expectedVersion: Integer): CardRef"),
    ("m", "ctl", "tx", "5: begin()"),
    ("m", "ctl", "repo", "6: findForUpdate(card): Scorecard"),
    ("m", "repo", "db", "7: SELECT … FROM scorecard WHERE card_no = ? FOR UPDATE"),
    ("r", "repo", "ctl", "8: Scorecard{state, revision, scorerId}"),
    ("frag", "alt", "scorerId = caller, state in {NotEntered, Draft, Returned}, revision = expectedVersion (DD-02, DD-03)"),
    ("m", "ctl", "calc", "9: calculate(values): Totals"),
    ("r", "calc", "ctl", "10: Totals, Issues"),
    ("frag", "alt", "no issues and both signatures present"),
    ("s", "ctl", "11: card.submit(values, totals): state Submitted, revision + 1"),
    ("m", "ctl", "repo", "12: save(card)"),
    ("m", "repo", "db", "13: UPDATE scorecard SET … WHERE card_no = ? AND revision = ?"),
    ("m", "ctl", "audit", "14: save(AuditEntry{actor, time, card, before, after})"),
    ("m", "audit", "db", "15: INSERT INTO audit_entry …"),
    ("m", "ctl", "tx", "16: commit()"),
    ("a", "ctl", "feed", "17: cardChanged(card, revision) (DD-23)"),
    ("r", "ctl", "gw", "18: CardRef(card, revision)"),
    ("else", "invalid values or missing signature"),
    ("m", "ctl", "tx", "19: rollback()"),
    ("r", "ctl", "gw", "20: Rejected(issues)"),
    ("end",),
    ("else", "not assigned, not editable or stale revision"),
    ("m", "ctl", "tx", "21: rollback()"),
    ("r", "ctl", "gw", "22: Conflict(current revision) | Forbidden"),
    ("end",),
    ("r", "gw", "ui", "23: Receipt"),
    ("r", "ui", "a2", "24: Show submitted card or the errors to fix"),
])

PUBLISH = ("UC-09 publish results: design sequence", [
    ("a1", "ResultsManager", "actor"), ("ui", "PublicationUI", "boundary"), GW,
    ("co", "PublicationCoordinator", "coordinator"), ("writer", "ResultExportWriter", "file boundary"), TX,
    ("erepo", "EventRepository", "repository"), ("rrepo", "RankingRepository", "repository"),
    ("mrepo", "MatchRepository", "repository"), AUDIT, DB,
], [
    ("m", "a1", "ui", "1: Publish reviewed ranking"),
    ("m", "ui", "gw", "2: submit(PublishResults{preview}): Receipt"),
    ("s", "gw", "3: authenticate(session); requireRole(ResultsManager)"),
    ("m", "gw", "co", "4: publish(approved: Preview): RankingRef"),
    ("m", "co", "writer", "5: write(approved.snapshot, PDF): FileRef"),
    ("r", "writer", "co", "6: FileRef (staged, not yet visible)"),
    ("frag", "alt", "export succeeds"),
    ("m", "co", "tx", "7: begin()"),
    ("m", "co", "erepo", "8: lockForUpdate(event): Event"),
    ("m", "erepo", "db", "9: SELECT … FROM event WHERE id = ? FOR UPDATE"),
    ("m", "co", "rrepo", "10: findCurrent(event, kind): Qualification version, publication state"),
    ("frag", "opt", "Final requested"),
    ("m", "co", "mrepo", "11: sourceVersions(event): MatchVersion[*]"),
    ("end",),
    ("frag", "alt", "sources and publication state still match the approved preview (DD-06)"),
    ("frag", "alt", "Final requested"),
    ("m", "co", "rrepo", "12: save(Ranking{Final, Official, publishedAt, rows, snapshot, file})"),
    ("m", "rrepo", "db", "13: INSERT INTO ranking (…, snapshot, pdf) …; INSERT INTO ranking_entry …"),
    ("else", "Qualification requested"),
    ("m", "co", "rrepo", "14: setPublishedAt(version, now, approved.snapshot, file)"),
    ("m", "rrepo", "db", "15: UPDATE ranking SET published_at = ?, snapshot = ?, pdf = ? WHERE id = ? AND published_at IS NULL"),
    ("end",),
    ("m", "co", "audit", "16: save(AuditEntry{actor, time, version, publish})"),
    ("m", "audit", "db", "17: INSERT INTO audit_entry …"),
    ("m", "co", "tx", "18: commit()"),
    ("r", "co", "gw", "19: RankingRef(version, file)"),
    ("else", "sources or publication state changed"),
    ("m", "co", "tx", "20: rollback()"),
    ("r", "co", "gw", "21: StalePreview"),
    ("end",),
    ("else", "export failed"),
    ("r", "co", "gw", "22: ExportFailed; previous snapshot remains"),
    ("end",),
    ("r", "gw", "ui", "23: Receipt"),
    ("r", "ui", "a1", "24: Show published version, or ask for a fresh preview"),
])


def build():
    return [(OUT / "design-sequence-uc04-submit", [sequence(*SUBMIT)]),
            (OUT / "design-sequence-uc09-publish", [sequence(*PUBLISH)])]
