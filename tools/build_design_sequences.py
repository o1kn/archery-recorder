"""Design-level sequence diagrams: design classes, repositories and transaction boundaries."""
from pathlib import Path
from diagram_lib import sequence

OUT = Path(__file__).resolve().parents[1] / "diagrams/design"

ACCESS = ("access", "Access", "service boundary")
GW = ("gw", "CommandGateway", "application service")
TX = ("tx", "UnitOfWork", "Data access")
MATCHES = ("mrepo", "MatchRepository", "repository")
AUDIT = ("audit", "AuditRepository", "repository")
DB = ("db", "PostgreSQL", "ARS database")

SUBMIT = ("UC-04 submit scorecard: design sequence", [
    ("a2", "Scorer", "actor"), ("ui", "ScoreEntryUI", "boundary"), ACCESS, GW,
    ("ctl", "ScorecardControl", "state dependent control"),
    ("calc", "ScoreCalculator", "algorithm"), TX, MATCHES,
    ("repo", "ScorecardRepository", "repository"), AUDIT, DB,
    ("feed", "ScoreFeedPublisher", "task · one per instance"),
], [
    ("m", "a2", "ui", "1: Submit signed scorecard"),
    ("m", "ui", "access", "2: ICommand.submit(SubmitCard{card, values, expectedVersion})"),
    ("s", "access", "3: Check session, role, origin and CSRF token"),
    ("m", "access", "gw", "4: submit(command)"),
    ("m", "gw", "ctl", "5: submit(card: CardId, values: CardValues, expectedVersion: Integer): CardRef"),
    ("m", "ctl", "tx", "6: begin()"),
    ("m", "tx", "db", "7: BEGIN"),
    ("frag", "opt", "Match Play card: serialize with a forfeit (DD-21)"),
    ("m", "ctl", "mrepo", "8: lockForProgress(card: CardId): MatchState"),
    ("m", "mrepo", "db", "9: Lock event, then match (SELECT … FOR UPDATE)"),
    ("r", "mrepo", "ctl", "10: MatchState"),
    ("end",),
    ("m", "ctl", "repo", "11: findForUpdate(card): Scorecard"),
    ("m", "repo", "db", "12: SELECT … FROM scorecard WHERE card_no = ? FOR UPDATE"),
    ("r", "repo", "ctl", "13: Scorecard{state, revision, scorerId}"),
    ("frag", "alt", "assigned Scorer; current revision; editable card; match absent, Ready or Scoring; round cleared (DD-02, DD-03)"),
    ("m", "ctl", "calc", "14: calculate(values): Totals"),
    ("r", "calc", "ctl", "15: Totals or validation issues"),
    ("frag", "alt", "valid values and both signatures present"),
    ("s", "ctl", "16: card.submit(values, totals): Submitted, revision + 1"),
    ("m", "ctl", "repo", "17: save(card)"),
    ("m", "repo", "db", "18: UPDATE scorecard SET … WHERE card_no = ? AND revision = ?"),
    ("frag", "opt", "first submission in a Ready match"),
    ("m", "ctl", "mrepo", "19: markScoring(card: CardId)"),
    ("m", "mrepo", "db", "20: UPDATE match SET status = 'Scoring' WHERE id = ? AND status = 'Ready'"),
    ("end",),
    ("m", "ctl", "audit", "21: save(AuditEntry{actor, time, card and any match transition, before, after})"),
    ("m", "audit", "db", "22: INSERT audit_entry"),
    ("m", "ctl", "repo", "23: queueCardChanged(card, revision)"),
    ("m", "repo", "db", "24: Queue transactional NOTIFY"),
    ("m", "ctl", "tx", "25: commit()"),
    ("m", "tx", "db", "26: COMMIT"),
    ("a", "db", "feed", "27: cardChanged to both listeners"),
    ("r", "ctl", "gw", "28: CardRef(card, revision)"),
    ("else", "invalid values or missing signature"),
    ("m", "ctl", "tx", "29: rollback()"),
    ("m", "tx", "db", "30: ROLLBACK"),
    ("r", "ctl", "gw", "31: Rejected(issues)"),
    ("end",),
    ("else", "not assigned, stale revision, Void, frozen round or other non-editable state"),
    ("m", "ctl", "tx", "32: rollback()"),
    ("m", "tx", "db", "33: ROLLBACK"),
    ("r", "ctl", "gw", "34: Conflict(current revision) | Forbidden"),
    ("end",),
    ("r", "gw", "access", "35: Receipt"),
    ("r", "access", "ui", "36: Receipt; on success record card, revision, state and server time"),
    ("r", "ui", "a2", "37: Show result or errors"),
])

PUBLISH = ("UC-09 publish results: design sequence", [
    ("a1", "ResultsManager", "actor"), ("ui", "PublicationUI", "boundary"), ACCESS, GW,
    ("co", "PublicationCoordinator", "coordinator"), ("writer", "ResultExportWriter", "file boundary"), TX,
    ("erepo", "EventRepository", "repository"), ("rrepo", "RankingRepository", "repository"),
    MATCHES, AUDIT, DB,
], [
    ("m", "a1", "ui", "1: Publish reviewed ranking"),
    ("m", "ui", "access", "2: ICommand.submit(PublishResults{preview})"),
    ("s", "access", "3: Check session, Results Manager role, origin and CSRF token"),
    ("m", "access", "gw", "4: submit(command)"),
    ("m", "gw", "co", "5: publish(approved: Preview): RankingRef"),
    ("m", "co", "writer", "6: write(approved.snapshot, PDF): FileRef"),
    ("r", "writer", "co", "7: Staged FileRef or error"),
    ("frag", "alt", "export succeeds"),
    ("m", "co", "tx", "8: begin()"),
    ("m", "tx", "db", "9: BEGIN"),
    ("m", "co", "erepo", "10: lockForUpdate(event): Event"),
    ("m", "erepo", "db", "11: SELECT … FROM event WHERE id = ? FOR UPDATE"),
    ("m", "co", "rrepo", "12: findCurrent(event, kind)"),
    ("m", "rrepo", "db", "13: Read current Qualification version and publication state"),
    ("frag", "opt", "Final requested"),
    ("m", "co", "mrepo", "14: sourceVersions(event): MatchVersion[*]"),
    ("m", "mrepo", "db", "15: Read outcomes, winners and eligible Verified revisions; exclude Void"),
    ("r", "mrepo", "co", "16: Source versions for F-14"),
    ("end",),
    ("frag", "alt", "sources and publication state match the approved preview; affected rounds cleared (DD-06)"),
    ("frag", "alt", "Final requested"),
    ("m", "co", "rrepo", "17: save(Ranking{Final, Official, publishedAt, rows, snapshot, file})"),
    ("m", "rrepo", "db", "18: INSERT ranking with snapshot and PDF; INSERT ranking_entry rows"),
    ("else", "Qualification requested"),
    ("m", "co", "rrepo", "19: setPublishedAt(version, now, approved.snapshot, file)"),
    ("m", "rrepo", "db", "20: UPDATE ranking SET published_at = ?, snapshot = ?, pdf = ? WHERE id = ? AND published_at IS NULL"),
    ("end",),
    ("m", "co", "audit", "21: save(AuditEntry{actor, time, version, publish})"),
    ("m", "audit", "db", "22: INSERT audit_entry"),
    ("m", "co", "tx", "23: commit()"),
    ("m", "tx", "db", "24: COMMIT"),
    ("r", "co", "gw", "25: RankingRef(version, file)"),
    ("else", "source or publication changed, or round suspended"),
    ("m", "co", "tx", "26: rollback()"),
    ("m", "tx", "db", "27: ROLLBACK"),
    ("r", "co", "gw", "28: StalePreview or suspended; discard staged file"),
    ("end",),
    ("else", "export failed"),
    ("r", "co", "gw", "29: ExportFailed; previous snapshot remains"),
    ("end",),
    ("r", "gw", "access", "30: Receipt"),
    ("r", "access", "ui", "31: Receipt"),
    ("r", "ui", "a1", "32: Show version or explain rejection"),
])


def build():
    return [(OUT / "design-sequence-uc04-submit", [sequence(*SUBMIT)]),
            (OUT / "design-sequence-uc09-publish", [sequence(*PUBLISH)])]
