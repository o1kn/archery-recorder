"""Sequence diagrams for UC-01 .. UC-11 (analysis model, COMET style)."""
from pathlib import Path
import re
from diagram_lib import ACCENT, sequence

OUT = Path(__file__).resolve().parents[1] / "diagrams/analysis/sequence"

A1 = ("a1", "Results Officer", "actor")
A2 = ("a2", "Scorekeeper", "actor")
A3 = ("a3", "Judge", "actor")
AUDIT = ("audit", "AuditEntry", "entity")
EXPORT = ("writer", "ResultExportWriter", "output file boundary")

SEQ = {}

SEQ["UC-01"] = ("Configure Event", [
    A1, ("ui", "EventConfigUI", "user interaction"), ("co", "EventConfigCoordinator", "coordinator"),
    ("val", "RuleValidator", "business logic"), ("ev", "CompetitionEvent", "entity"),
    ("rs", "initial:RuleSet", "entity"), ("next", "next:RuleSet", "entity"),
    ("audit", "creation:AuditEntry", "entity"), ("revision", "revision:AuditEntry", "entity"),
], [
    ("frag", "alt", "add a new event"),
    ("m", "a1", "ui", "1: Add event request"),
    ("r", "ui", "a1", "2: Event form"),
    ("m", "a1", "ui", "3: Event type, bow class, gender, distance, ends, arrows per end"),
    ("m", "a1", "ui", "4: Match scoring method, tie-break order, substitution deadline"),
    ("m", "a1", "ui", "4.1: Select match play chart"),
    ("r", "ui", "a1", "4.2: Review chart-derived shoot-off boundaries"),
    ("m", "a1", "ui", "4.3: Set win threshold (individual 6; team/mixed 5)"),
    ("m", "a1", "ui", "4.4: Set cumulative ends (individual 5; team/mixed 4)"),
    ("m", "a1", "ui", "4.5: Set make-up permission by event level"),
    ("m", "ui", "co", "5: Check event details"),
    ("m", "co", "val", "6: Validate (details, tournament)"),
    ("r", "val", "co", "7: Validation result"),
    ("frag", "alt", "details valid"),
    ("r", "co", "ui", "7.1: Ready to save"),
    ("m", "a1", "ui", "7.2: Save"),
    ("m", "ui", "co", "7.3: Save validated event"),
    ("c", "co", "ev", "8: Open event"),
    ("c", "co", "rs", "9: Store version 1 for the new event"),
    ("c", "co", "audit", "10: Record who, when and new values"),
    ("r", "co", "ui", "11: Event saved"),
    ("r", "ui", "a1", "12: Confirmation"),
    ("else", "8a: required field missing"),
    ("r", "co", "ui", "8a: Missing fields"),
    ("r", "ui", "a1", "8a.1: Highlight fields, nothing saved"),
    ("else", "8b: event already exists"),
    ("r", "co", "ui", "8b: Duplicate event"),
    ("r", "ui", "a1", "8b.1: Report duplicate; nothing saved"),
    ("end",),
    ("else", "1a: edit rules used by a finalized result"),
    ("r", "ui", "a1", "1a: Request basis for change"),
    ("m", "a1", "ui", "1a.1: Changed rules with basis note"),
    ("m", "ui", "co", "1a.2: Save rule change"),
    ("c", "co", "next", "1a.3: Store next rule version; retain the original"),
    ("c", "co", "revision", "1a.4: Record the rule change and its basis"),
    ("end",),
])

SEQ["UC-02"] = ("Record Entries", [
    A1, ("ui", "EntryListUI", "user interaction"), ("file", "EntryFileReader", "input file boundary"),
    ("co", "EntryCoordinator", "coordinator"), ("val", "EntryValidator", "business logic"),
    ("ath", "Athlete", "entity"), ("en", "Entry", "entity"), AUDIT,
], [
    ("m", "a1", "ui", "1: Select event"),
    ("frag", "alt", "register athletes"),
    ("frag", "alt", "file upload"),
    ("m", "a1", "ui", "2: Upload entry file"),
    ("m", "ui", "co", "2.1: Submit uploaded file reference"),
    ("m", "co", "file", "3: Parse supplied file"),
    ("r", "file", "co", "4: Rows (ID, name, gender, delegation, bow class)"),
    ("else", "manual entry"),
    ("m", "a1", "ui", "4a: Type ID, name, gender, delegation and bow class"),
    ("m", "ui", "co", "4a.1: Submit manually entered rows"),
    ("end",),
    ("m", "co", "val", "6: Validate (rows, event)"),
    ("r", "val", "co", "7: Valid rows, errors, warnings"),
    ("r", "co", "ui", "8: Check result"),
    ("r", "ui", "a1", "9: Valid list with flagged rows"),
    ("frag", "alt", "3a: row format error"),
    ("m", "a1", "ui", "3a.1: Fix row or drop row"),
    ("else", "3b: athlete already has an entry in this event"),
    ("r", "ui", "a1", "3b.1: Row blocked"),
    ("else", "3c: same name, different athlete ID"),
    ("m", "a1", "ui", "3c.1: Confirm both athletes"),
    ("end",),
    ("m", "a1", "ui", "10: Save"),
    ("m", "ui", "co", "11: Save valid, confirmed rows only"),
    ("m", "co", "ath", "12: Find or create athlete (by ID)"),
    ("m", "co", "en", "13: Create individual entries"),
    ("frag", "opt", "delegation meets team makeup (BR-03); 3d: otherwise no team entry"),
    ("m", "co", "en", "14: Create team entry for delegation"),
    ("end",),
    ("m", "co", "audit", "15: Create entry for registration"),
    ("r", "co", "ui", "16: Entries saved"),
    ("r", "ui", "a1", "17: Confirmation"),
    ("else", "6a: withdraw an athlete with an existing card"),
    ("m", "a1", "ui", "6a.1: Withdraw athlete"),
    ("m", "ui", "co", "6a.2: Withdraw entry"),
    ("m", "co", "en", "6a.3: Mark withdrawn; retain scorecard"),
    ("m", "co", "audit", "6a.4: Create withdrawal entry"),
    ("end",),
])

SEQ["UC-03"] = ("Prepare Scorecards", [
    A1, ("ui", "ScorecardSetupUI", "user interaction"), ("co", "ScorecardSetupCoordinator", "coordinator"),
    ("val", "AssignmentValidator", "business logic"), ("rd", "Round", "entity"), ("lu", "Lineup", "entity"),
    ("mt", "Match", "entity"),
    ("sc", "Scorecard", "entity"), AUDIT,
], [
    ("m", "a1", "ui", "1: Select event round"),
    ("m", "ui", "co", "2: Get round"),
    ("m", "co", "rd", "3: Read entries, sessions, matches"),
    ("r", "rd", "co", "4: Round data"),
    ("r", "ui", "a1", "5: Round sheet"),
    ("frag", "alt", "prepare new cards"),
    ("frag", "alt", "official bye supplied"),
    ("m", "a1", "ui", "6b.1: Record official bye for supplied pairing"),
    ("m", "ui", "co", "6b.2: Confirm bye"),
    ("m", "co", "mt", "6b.3: Record advancing side; create no cards"),
    ("m", "co", "audit", "6b.4: Create bye entry"),
    ("else", "qualification or complete two-sided pairing"),
    ("frag", "alt", "qualification round"),
    ("m", "a1", "ui", "6: Place each athlete on a target of a session"),
    ("else", "elimination round"),
    ("m", "a1", "ui", "6b: Enter supplied two-sided pairing"),
    ("end",),
    ("m", "a1", "ui", "7: Assign a scorekeeper to each target"),
    ("m", "ui", "co", "8: Validate proposed assignments"),
    ("m", "co", "val", "10: Check assignments (BR-02, BR-12)"),
    ("r", "val", "co", "11: Result"),
    ("frag", "opt", "two-sided team match"),
    ("m", "co", "lu", "11.1: Check lineups of both sides"),
    ("end",),
    ("frag", "alt", "4a: athlete placed twice in round, or 4b: scorekeeper on two targets at once"),
    ("r", "co", "ui", "11a: Assignment errors"),
    ("r", "ui", "a1", "11a.1: Show conflicts, no card created"),
    ("else", "4c: team match missing a lineup"),
    ("m", "co", "mt", "4c.1: Set Awaiting lineup; create no match cards"),
    ("m", "co", "audit", "4c.2: Create match state change entry"),
    ("r", "co", "ui", "4c.3: Lineup required for this match"),
    ("else", "valid assignments and all required lineups present"),
    ("r", "co", "ui", "12: Ready to create"),
    ("m", "a1", "ui", "13: Create cards"),
    ("m", "ui", "co", "13.1: Recheck assignments and both required lineups; create assigned cards"),
    ("frag", "loop", "each qualification athlete or each side of a two-sided match"),
    ("m", "co", "sc", "14: Create unique card code with assignedTo; enteredBy unset"),
    ("end",),
    ("frag", "opt", "two-sided match with both assigned cards"),
    ("m", "co", "mt", "14.1: Mark match Ready"),
    ("end",),
    ("m", "co", "audit", "15: Create entry for card preparation"),
    ("r", "co", "ui", "15.1: Return numbered blanks matching assigned card codes"),
    ("r", "ui", "a1", "16: Use the displayed codes on paper; reopen without reissuing"),
    ("end",),
    ("end",),
    ("else", "6a: change assignment of an already scored card"),
    ("m", "a1", "ui", "6a.1: Request assignment change"),
    ("m", "ui", "co", "6a.2: Change scorekeeper or athlete"),
    ("frag", "alt", "valid scorekeeper reassignment"),
    ("m", "co", "sc", "6a.3: Change assignedTo only; retain enteredBy and scores"),
    ("m", "co", "audit", "6a.4: Create reassignment entry"),
    ("else", "athlete replacement"),
    ("r", "co", "ui", "6a.5: Refused; athlete unchanged"),
    ("end",),
    ("end",),
])

SEQ["UC-04"] = ("Enter Scorecard", [
    A2, ("ui", "ScoreEntryUI", "user interaction"),
    ("calc", "ScoreCalculator", "algorithm"), ("ctl", "ScorecardControl", "state dependent control"),
    ("sc", "Scorecard", "entity"), AUDIT,
], [
    ("m", "a2", "ui", "1: Open my cards"),
    ("m", "ui", "ctl", "1.1: List cards assigned to scorekeeper"),
    ("r", "ctl", "ui", "1.2: Assigned cards"),
    ("m", "a2", "ui", "2: Type paper code or select assigned card"),
    ("m", "ui", "ctl", "2.3: Open by code for authenticated scorekeeper"),
    ("m", "ctl", "sc", "2.4: Look up by code and assignedTo"),
    ("frag", "alt", "unknown or unassigned code"),
    ("r", "ctl", "ui", "2.4a: No card details"),
    ("else", "assigned card"),
    ("r", "sc", "ctl", "2.5: Header, values, return reason"),
    ("frag", "opt", "2a: returned card"),
    ("r", "ctl", "ui", "2a.1: Show stored return reason and previous values"),
    ("end",),
    ("r", "ui", "a2", "3: Athlete or team, session, number of ends"),
    ("m", "a2", "ui", "4: Check name against paper card"),
    ("frag", "alt", "4a: name differs from paper card"),
    ("m", "a2", "ui", "4a.1: Report mismatch (note)"),
    ("m", "ui", "ctl", "4a.2: Report mismatch (card, note)"),
    ("m", "ctl", "sc", "4a.3: Store reason for officer's next setup-list load"),
    ("m", "ctl", "audit", "4a.4: Create mismatch entry"),
    ("r", "ctl", "ui", "4a.5: Stop entry until paper and assigned card match"),
    ("else", "identity matches"),
    ("m", "a2", "ui", "5: Enter values per end as called"),
    ("frag", "opt", "5b: values not descending within an end"),
    ("r", "ui", "a2", "5b.1: Warn about arrow order"),
    ("m", "a2", "ui", "5b.2: Check order against paper"),
    ("end",),
    ("frag", "alt", "5a: save for later"),
    ("m", "a2", "ui", "5a: Save draft"),
    ("m", "ui", "ctl", "5a.1: saveDraft(card, values, expectedVersion)"),
    ("m", "ctl", "sc", "5a.2: Save assigned draft and enteredBy; retain return reason"),
    ("m", "ctl", "audit", "5a.3: Create draft entry"),
    ("r", "ctl", "ui", "5a.4: Committed draft version"),
    ("r", "ui", "a2", "5a.5: Show saved draft revision; reload if the reply is lost"),
    ("else", "prepare to submit"),
    ("frag", "opt", "7c: signed paper pair after service resumes"),
    ("m", "a2", "ui", "7c.1: Select PaperFallback and identify both signed originals"),
    ("m", "a2", "ui", "7c.2: Enter lower disputed arrows and lower written total; leave blanks absent"),
    ("m", "ui", "calc", "7c.3: Cap reconciled arrow sum at lower written total when present"),
    ("end",),
    ("m", "ui", "calc", "6: Calculate end totals, grand total, 10s, Xs"),
    ("frag", "alt", "6a/6b: invalid or missing arrow in a played end"),
    ("r", "ui", "a2", "6a/b: Fix highlighted cells; enter M for a miss"),
    ("else", "valid cells"),
    ("m", "a2", "ui", "7: Enter paper total, 10s, Xs as written"),
    ("r", "ui", "a2", "7.1: Paper figures beside computed figures"),
    ("m", "a2", "ui", "7.2: Compare totals, 10s, Xs"),
    ("frag", "opt", "7a: totals differ"),
    ("m", "a2", "ui", "7a.1: Recheck arrows; note any paper addition error for judge"),
    ("end",),
    ("frag", "opt", "7b: missing paper total, 10s or Xs"),
    ("m", "a2", "ui", "7b.1: Include missing-field flags with submitted values"),
    ("r", "ui", "a2", "7b.2: Blank counts receive no credit; submission available"),
    ("end",),
    ("m", "a2", "ui", "8: Confirm scorer signature"),
    ("m", "a2", "ui", "8.1: Confirm athlete signature"),
    ("frag", "alt", "8a: required signature missing"),
    ("r", "ui", "a2", "8a.1: Submission blocked"),
    ("m", "a2", "ui", "8a.2: Save flagged draft"),
    ("m", "ui", "ctl", "8a.3: saveDraft(card, flagged values, expectedVersion)"),
    ("m", "ctl", "sc", "8a.4: Save assigned draft, signature flags and enteredBy"),
    ("m", "ctl", "audit", "8a.5: Create flagged draft entry"),
    ("r", "ctl", "ui", "8a.6: Committed draft version"),
    ("else", "required signatures present"),
    ("m", "a2", "ui", "9: Submit signed card"),
    ("m", "ui", "ctl", "9.1: submit(card, values, expectedVersion)"),
    ("m", "ctl", "sc", "10: Check role, assignment, state, signatures and version"),
    ("m", "ctl", "calc", "10.1: Validate submitted values"),
    ("r", "calc", "ctl", "10.2: Validation result"),
    ("frag", "alt", "all checks pass"),
    ("m", "ctl", "sc", "10.3: Save Submitted card and actual enteredBy"),
    ("m", "ctl", "audit", "10.4: Create submission entry"),
    ("r", "ctl", "ui", "10.6: Committed Submitted status and version"),
    ("else", "6a: invalid value, or 6b: empty cell in played end"),
    ("r", "ctl", "ui", "6a/b.1: Reject with cell errors"),
    ("else", "10a: duplicate submit or stale page"),
    ("r", "ctl", "ui", "10a.1: Reject with current version; no second submission"),
    ("end",),
    ("end",),
    ("end",),
    ("r", "ui", "a2", "10.7: Show confirmed status or errors; if reply lost, reload before assuming success"),
    ("end",),
    ("end",),
    ("end",),
])

SEQ["UC-05"] = ("Verify Scorecard", [
    A3, ("ui", "VerificationUI", "user interaction"), ("ctl", "ScorecardControl", "state dependent control"),
    ("auth", "AuthorizationPolicy", "business logic"), ("calc", "ScoreCalculator", "algorithm"),
    ("sc", "Scorecard", "entity"), AUDIT,
], [
    ("m", "a3", "ui", "1: Open pending cards"),
    ("m", "ui", "ctl", "2: List submitted cards (judge)"),
    ("r", "ctl", "ui", "3: Cards of assigned events"),
    ("m", "a3", "ui", "4: Select card"),
    ("m", "ui", "ctl", "5: Open card"),
    ("m", "ctl", "auth", "6: Check judge duty and judge differs from enteredBy on every write"),
    ("r", "auth", "ctl", "7: Authorization decision"),
    ("frag", "alt", "2a: judge entered this card"),
    ("r", "ctl", "ui", "2a.1: Verification denied"),
    ("r", "ui", "a3", "2a.2: Card view without Verify"),
    ("else", "authorized judge"),
    ("m", "ctl", "sc", "8: Read card"),
    ("r", "ctl", "ui", "9: Card revision, arrows, totals, paper references and notes"),
    ("r", "ui", "a3", "9.1: Show code, arrows and written figures from the selected revision"),
    ("frag", "alt", "PaperFallback evidence"),
    ("r", "ui", "a3", "9.1a: Show both signed original references"),
    ("m", "a3", "ui", "9.1b: Confirm comparison of both originals and their recorded figures"),
    ("else", "Paired evidence"),
    ("m", "a3", "ui", "9.1c: Check recorded values against the signed original"),
    ("end",),
    ("m", "ui", "ctl", "9.1d: Reconcile the reviewed figures"),
    ("m", "ctl", "calc", "9.2: Reconcile numeric values; cap PaperFallback sum at the lower written total if present"),
    ("r", "calc", "ctl", "9.3: Reconciled figures; no credit for absent paper counts"),
    ("r", "ctl", "ui", "9.4: Show reconciled total and any missing written figures"),
    ("r", "ui", "a3", "10: Card view"),
    ("frag", "opt", "BR-15: disputed arrow"),
    ("m", "a3", "ui", "10a: Enter call type, end, before/after value, reason and rule reference"),
    ("m", "ui", "ctl", "10a.1: Confirm call with reason, rule reference, initials and expectedVersion"),
    ("m", "ctl", "calc", "10a.2: Reconcile the awarded value and recalculate the total against signed evidence"),
    ("r", "calc", "ctl", "10a.3: Revised figures and total"),
    ("m", "ctl", "sc", "10a.4: Check expectedVersion; save call, awarded value and revised total; retain Submitted"),
    ("m", "ctl", "audit", "10a.5: Record scoring call in the same transaction"),
    ("r", "ctl", "ui", "10a.6: Return committed revision and revised figures"),
    ("r", "ui", "a3", "10a.7: Review awarded value and revised total for this revision"),
    ("end",),
    ("frag", "opt", "BR-16: penalty"),
    ("m", "a3", "ui", "10b: Initial penalty (kind, end, Art. 13.3)"),
    ("m", "ui", "ctl", "10b.1: Apply penalty to recorded values"),
    ("m", "ctl", "sc", "10b.2: Attach Penalty with judge ID, forfeited value"),
    ("m", "ctl", "calc", "10b.3: Recompute penalized score"),
    ("m", "ctl", "audit", "10b.4: Create penalty entry"),
    ("end",),
    ("frag", "opt", "BR-19: make-up or late arrival"),
    ("m", "a3", "ui", "10c: Enter reason, approval, allowed/shot arrows"),
    ("m", "ui", "ctl", "10c.1: Submit reason, event allowance and applicable chair decision"),
    ("frag", "alt", "permitted equipment or medical interruption, or late arrival with chair acceptance of force majeure"),
    ("m", "ctl", "sc", "10c.2: Attach MakeUpRecord within the authorized allowance"),
    ("m", "ctl", "audit", "10c.3: Record authorization and approving official"),
    ("else", "interruption not permitted or late arrival without chair acceptance"),
    ("r", "ctl", "ui", "10c.4: No authorization or record; missed late-arrival arrows are forfeited"),
    ("end",),
    ("end",),
    ("r", "ctl", "ui", "10d: Provide current committed card revision and reconciled figures"),
    ("r", "ui", "a3", "10d.1: Review figures for this revision before disposition"),
    ("frag", "alt", "paper evidence complete, including written total; reconciled card matches"),
    ("m", "a3", "ui", "11: Verify"),
    ("m", "ui", "ctl", "12: Verify card (expectedVersion = reviewed revision)"),
    ("m", "ctl", "sc", "13: Under lock check expectedVersion, duty and enteredBy; set Verified, verifiedBy and server time"),
    ("m", "ctl", "audit", "14: Create verification entry"),
    ("else", "4a: correction required, including missing written total"),
    ("m", "a3", "ui", "4a.1: Return (reason)"),
    ("m", "ui", "ctl", "4a.2: Return card (reason, expectedVersion)"),
    ("m", "ctl", "sc", "4a.3: Under lock check expectedVersion; set Returned"),
    ("m", "ctl", "audit", "4a.3a: Create return entry with reason"),
    ("else", "4b: one arrow re-scored"),
    ("m", "a3", "ui", "4b.1: New arrow value, reason"),
    ("m", "ui", "ctl", "4b.2: Re-score arrow (value, reason, expectedVersion)"),
    ("m", "ctl", "calc", "4b.3: Recompute totals"),
    ("m", "ctl", "sc", "4b.4: Under lock check expectedVersion; save value and reason"),
    ("m", "ctl", "audit", "4b.5: Create entry with old and new values"),
    ("else", "4c: missing written total or insufficient evidence; hold for review"),
    ("m", "a3", "ui", "4c.1: Hold (reason)"),
    ("m", "ui", "ctl", "4c.2: Hold card (reason, expectedVersion)"),
    ("m", "ctl", "sc", "4c.3: Under lock check expectedVersion; set On hold"),
    ("m", "ctl", "audit", "4c.4: Create hold entry with reason"),
    ("frag", "opt", "assigned judge later releases held card"),
    ("m", "a3", "ui", "4c.5: Release held card"),
    ("m", "ui", "ctl", "4c.6: Request release (expectedVersion)"),
    ("m", "ctl", "auth", "4c.7: Check judge assignment"),
    ("m", "ctl", "sc", "4c.8: Under lock check expectedVersion; restore Submitted"),
    ("m", "ctl", "audit", "4c.9: Create release entry"),
    ("r", "ctl", "ui", "4c.10: Card eligible for assigned submitted-card list"),
    ("end",),
    ("end",),
    ("end",),
])

SEQ["UC-06"] = ("Finalize Qualification Result", [
    A3, ("ui", "RankingUI", "user interaction"), ("ctl", "RankingControl", "state dependent control"),
    ("rs", "RuleSet", "entity"),
    ("en", "Entry", "entity"), ("dc", "Decision", "entity"),
    ("sc", "Scorecard", "entity"), ("rank", "RankingCalculator", "algorithm"), ("seed", "SeedCalculator", "algorithm"),
    ("rt", "RankingTable", "entity"), AUDIT,
], [
    ("m", "a3", "ui", "1: Select event"),
    ("m", "a3", "ui", "2: Compute ranking"),
    ("m", "ui", "ctl", "3: Compute (event, round)"),
    ("m", "ctl", "sc", "4: Cards of round with state"),
    ("r", "sc", "ctl", "5: Cards"),
    ("m", "ctl", "en", "5.0a: Read round entries, including teams and non-starters"),
    ("m", "ctl", "dc", "5.0b: Read official qualification dispositions for these entries"),
    ("frag", "alt", "a required entry has neither a verified card nor an official disposition"),
    ("r", "ctl", "ui", "2a.1: Identify entries with missing evidence or an unverified card"),
    ("r", "ui", "a3", "2a.2: Show blockers; no ranking computed"),
    ("else", "every required entry has a verified card or an official disposition"),
    ("m", "ctl", "rs", "5.1: Read applied version"),
    ("r", "rs", "ctl", "5.2: Tie-break order, shoot-off boundaries"),
    ("m", "ctl", "rank", "6: Rank verified scores for eligible entries only"),
    ("m", "ctl", "rank", "6.1: Flag equal totals spanning any RuleSet boundary before counts"),
    ("m", "ctl", "rank", "6.2: Apply versioned order to other ties"),
    ("m", "ctl", "rank", "6.3: Assign equal rank to remaining non-boundary ties"),
    ("r", "rank", "ctl", "7: Individual ranking"),
    ("m", "ctl", "seed", "8: Seed team entries (BR-04)"),
    ("r", "seed", "ctl", "9: Seeds, counted members (no seed for short teams)"),
    ("m", "ctl", "rt", "9.1: Append status-only rows after seeded rows; omit total, rank and seed"),
    ("m", "ctl", "rt", "10: Save computed table"),
    ("m", "ctl", "audit", "10.0: Create entry for computed table"),
    ("r", "ctl", "ui", "10.1: Ranking, counted members, previous table if amended"),
    ("r", "ui", "a3", "11: Review qualification totals, counts"),
    ("m", "a3", "ui", "12: Certify scores"),
    ("m", "ui", "ctl", "13: Certify reviewed scores"),
    ("m", "ctl", "rt", "14: Mark scores official"),
    ("m", "ctl", "audit", "14.1: Create certification entry"),
    ("r", "ctl", "ui", "15: List pending boundary ties"),
    ("frag", "loop", "8a: boundary shoot-off result available at last distance"),
    ("m", "a3", "ui", "8a.1: Enter shoot-off result"),
    ("m", "ui", "ctl", "8a.2: Record shoot-off"),
    ("m", "ctl", "rank", "8a.3: Re-rank tied entries only"),
    ("m", "ctl", "rt", "8a.4: Save updated positions with scores still official"),
    ("m", "ctl", "audit", "8a.4a: Create boundary decision entry"),
    ("r", "ctl", "ui", "8a.5: List remaining boundary ties"),
    ("end",),
    ("m", "a3", "ui", "16: Finalize"),
    ("m", "ui", "ctl", "17: Finalize table"),
    ("frag", "alt", "9a: boundary shoot-off pending"),
    ("r", "ctl", "ui", "9a.1: Block finalization"),
    ("r", "ui", "a3", "9a.2: Scores remain official"),
    ("else", "no pending boundary shoot-off"),
    ("m", "ctl", "rt", "18: Save finalized ranking with counted cards, RuleSet version"),
    ("m", "ctl", "audit", "19: Log finalization"),
    ("r", "ctl", "ui", "20: Finalized ranking version"),
    ("end",),
    ("end",),
])

SEQ["UC-07"] = ("Finalize Match Result", [
    A3, ("ui", "MatchResultUI", "user interaction"), ("ctl", "MatchControl", "state dependent control"),
    ("sc", "Scorecard", "entity"), ("pol", "MatchScoringPolicy", "algorithm"), ("rs", "RuleSet", "entity"), ("mt", "Match", "entity"), AUDIT,
], [
    ("m", "a3", "ui", "1: Select supplied two-sided match; official byes have no cards"),
    ("m", "ui", "ctl", "2: Open match"),
    ("m", "ctl", "sc", "3: Cards of both sides"),
    ("r", "sc", "ctl", "4: Cards with state"),
    ("frag", "alt", "BR-19: absence at shooting order or match start"),
    ("m", "a3", "ui", "3b: Confirm forfeit with decision number"),
    ("m", "ui", "ctl", "3b.0: Record forfeit (decision number); advance present side without scores"),
    ("else", "other official decision, including disqualification"),
    ("m", "a3", "ui", "3b.1: Enter reason and decision number"),
    ("m", "ui", "ctl", "3b.2: Record numbered decision; no score for affected side"),
    ("r", "ui", "a3", "3b.3: Review outcomes for both sides"),
    ("else", "ordinary scored match; both cards verified"),
    ("m", "ctl", "rs", "5: Read setPointsToWin or matchEnds (BR-17)"),
    ("frag", "alt", "set play"),
    ("m", "ctl", "pol", "5.1: Award set points (win 2; tie 1 each)"),
    ("m", "ctl", "mt", "5.2: Prepare MatchSet scores and points for finalization"),
    ("m", "ctl", "pol", "5.3: Compare points with RuleSet win threshold"),
    ("else", "compound cumulative"),
    ("m", "ctl", "pol", "5b: Compare totals after prescribed ends"),
    ("end",),
    ("r", "pol", "ctl", "6: Proposed outcome for each side, or tie"),
    ("r", "ui", "a3", "7: Sides, lineups, scores and proposal"),
    ("frag", "opt", "3a: tie"),
    ("frag", "alt", "side absent at official results announcement"),
    ("m", "a3", "ui", "3a.1: Declare shoot-off forfeit with decision number"),
    ("m", "ui", "ctl", "3a.2: Record forfeit (decision number) and present side as winner"),
    ("else", "both sides present"),
    ("frag", "loop", "repeat while BR-18 leaves tie unresolved"),
    ("m", "a3", "ui", "3a.3: Enter arrows per side (individual 1; mixed 2; team 3)"),
    ("m", "ui", "ctl", "3a.4: Submit values with closest-to-centre order"),
    ("m", "ctl", "mt", "3a.5: Save ShootOffArrow records"),
    ("m", "ctl", "audit", "3a.5a: Create shoot-off entry"),
    ("m", "ctl", "pol", "3a.6: Compare totals, then closest arrows in order"),
    ("end",),
    ("end",),
    ("end",),
    ("else", "2a: no numbered decision and a card is not verified"),
    ("r", "ctl", "ui", "2a.0: Reject ordinary scoring"),
    ("r", "ui", "a3", "2a.1: Finalize blocked"),
    ("end",),
    ("frag", "opt", "winner determined by numbered decision or verified scores"),
    ("m", "a3", "ui", "8: Finalize"),
    ("m", "ui", "ctl", "9: Finalize match"),
    ("m", "ctl", "mt", "10: Save both outcomes and applied rule set version; finalize"),
    ("frag", "opt", "scored elimination loss"),
    ("m", "ctl", "mt", "10.1: Store round lost with one-arrow average (ceiling to 0.001)"),
    ("end",),
    ("frag", "opt", "medal match: for each eligible side only"),
    ("m", "ctl", "mt", "11: Record eligible side's placing; retain DSQ disposition without a placing"),
    ("end",),
    ("m", "ctl", "audit", "12: Create match finalization entry"),
    ("r", "ctl", "ui", "13: Finalized outcomes for both sides"),
    ("end",),
])

SEQ["UC-08"] = ("Amend Verified Result", [
    A3, ("ui", "AmendmentUI", "user interaction"), ("co", "AmendmentCoordinator", "coordinator"),
    ("imp", "ImpactAnalyzer", "algorithm"), ("sc", "Scorecard", "entity"), ("entry", "Entry", "entity"), ("rctl", "RankingControl", "state dependent control"),
    ("ed", "ResultEdition", "entity"), AUDIT,
    ("mctl", "MatchControl", "state dependent control"),
], [
    ("frag", "alt", "BR-20: disqualification after publication"),
    ("m", "a3", "ui", "D1: Record DSQ decision with reason, report number"),
    ("m", "ui", "co", "D2: Preview affected positions"),
    ("m", "co", "imp", "D3: Identify affected rankings, editions"),
    ("r", "co", "ui", "D4: Proposed impact; completed matches unchanged"),
    ("frag", "opt", "judge confirms disqualification"),
    ("m", "a3", "ui", "D5: Approve decision"),
    ("m", "ui", "co", "D6: Apply decision"),
    ("m", "co", "entry", "D7: Set state DSQ"),
    ("m", "co", "rctl", "D8: Remove gained position"),
    ("m", "co", "rctl", "D9: Invalidate active rankings; require recomputation"),
    ("m", "co", "ed", "D10: Flag affected editions Under amendment"),
    ("m", "co", "audit", "D11: Create entry with judge, decision and report"),
    ("end",),
    ("else", "verified score correction"),
    ("m", "a3", "ui", "1: Select verified card"),
    ("m", "a3", "ui", "2: Amend"),
    ("m", "a3", "ui", "3: New values"),
    ("m", "a3", "ui", "4: Reason, report number"),
    ("m", "ui", "co", "5: Preview amendment"),
    ("m", "co", "imp", "6: Analyse impact (card, new values)"),
    ("m", "imp", "rctl", "7: Recompute what-if; 5a: all eligible delegation athletes"),
    ("r", "rctl", "imp", "8: Changed ranks, seeds"),
    ("m", "imp", "ed", "9: Editions that contain these results"),
    ("r", "imp", "co", "10: Affected tables, matches, editions"),
    ("r", "co", "ui", "10.1: Preview warning: identify affected finalized matches; no change yet"),
    ("r", "ui", "a3", "11: Compare values and review impact; completed matches stay unchanged"),
    ("frag", "alt", "judge approves"),
    ("m", "a3", "ui", "12: Approve"),
    ("m", "ui", "co", "13: Apply amendment"),
    ("m", "co", "sc", "14: New card version"),
    ("m", "co", "rctl", "15: Mark affected active rankings NeedsRecompute"),
    ("frag", "opt", "a finalized match is affected"),
    ("m", "co", "mctl", "16a: amendmentApproved: flag match for review; keep the official result"),
    ("end",),
    ("m", "co", "ed", "16: Mark edition Under amendment"),
    ("m", "co", "audit", "17: Create entry with old/new values and report number"),
    ("else", "8a: judge cancels"),
    ("m", "a3", "ui", "8a.1: Cancel; card unchanged"),
    ("end",),
    ("end",),
])

SEQ["UC-09"] = ("Publish Official Results", [
    A1, ("ui", "PublicationUI", "user interaction"), ("ctl", "EditionControl", "state dependent control"),
    ("rt", "RankingTable", "entity"), ("mt", "Match", "entity"), ("final", "FinalRankingCalculator", "algorithm"), ("ed", "ResultEdition", "entity"),
    EXPORT, AUDIT,
], [
    ("m", "a1", "ui", "1: Select event or round"),
    ("m", "ui", "ctl", "2: Check scope"),
    ("m", "ctl", "rt", "3: Ranking table state"),
    ("m", "ctl", "mt", "4: Read contested match states and A1 bye records"),
    ("frag", "alt", "2a: qualification or contested match unfinished, or bye not recorded by A1"),
    ("r", "ui", "a1", "2a.1: Open results listed, publish blocked"),
    ("else", "qualification finalized, contested matches Finalized and all byes recorded by A1"),
    ("frag", "opt", "event complete"),
    ("m", "ctl", "final", "4.1: Compile final ranking from finalized results (BR-20)"),
    ("r", "final", "ctl", "4.2: Placings by medal match, round lost or qualification; no DSQ rank"),
    ("end",),
    ("r", "ctl", "ui", "4.3: Edition preview with available placings"),
    ("r", "ui", "a1", "5: Preview"),
    ("frag", "alt", "officer cancels preview"),
    ("m", "a1", "ui", "5b: Cancel preview"),
    ("m", "ui", "ctl", "5b.1: Cancel publication"),
    ("r", "ctl", "ui", "5b.2: Preview discarded; no edition written"),
    ("else", "officer approves preview"),
    ("m", "a1", "ui", "6: Publish"),
    ("m", "ui", "ctl", "7: Publish edition"),
    ("m", "ctl", "writer", "8: Render PDF synchronously from frozen approval snapshot"),
    ("frag", "alt", "PDF ready; scope lock confirms qualification and contested matches final, A1 byes recorded, approval versions current"),
    ("frag", "opt", "5a: an earlier edition exists"),
    ("m", "ctl", "ed", "5a.1: Earlier edition state Superseded"),
    ("end",),
    ("m", "ctl", "ed", "9: Insert approved snapshot with next edition number and server time"),
    ("m", "ctl", "audit", "10: Create issuance and supersession entries in same transaction"),
    ("r", "ctl", "ui", "11: Committed edition and PDF download"),
    ("r", "ui", "a1", "12: Issued edition number and PDF; CSV available from same snapshot"),
    ("else", "render, basis check or transaction fails"),
    ("r", "ctl", "ui", "12a: No edition issued; previous edition unchanged"),
    ("end",),
    ("end",),
    ("end",),
])

SEQ["UC-10"] = ("Look Up Published Results", [
    A1, ("ui", "LookupUI", "user interaction"), ("co", "LookupCoordinator", "coordinator"),
    ("ed", "ResultEdition", "entity"), EXPORT,
], [
    ("m", "a1", "ui", "1: Event, round, match, athlete ID or team ID"),
    ("m", "ui", "co", "2: Find editions"),
    ("m", "co", "ed", "3: Query released editions after checking officer role"),
    ("r", "ed", "co", "4: Matching editions"),
    ("frag", "alt", "event has no released editions"),
    ("r", "ui", "a1", "2a.1: No official result yet"),
    ("else", "released editions exist, but none match the criteria"),
    ("r", "ui", "a1", "2b.1: No result found"),
    ("else", "at least one released edition matches"),
    ("r", "ui", "a1", "5: List with version, state"),
    ("m", "a1", "ui", "6: Select edition"),
    ("m", "ui", "co", "7: Get edition detail"),
    ("r", "co", "ui", "8: Detail; team seed members shown apart from match lineup"),
    ("frag", "alt", "4a: entry has status only"),
    ("r", "ui", "a1", "4a.1: List status-only rows after rankings; no score, rank or seed"),
    ("else", "scored entry"),
    ("frag", "opt", "edition contains final placings"),
    ("r", "co", "ui", "8.1: Rank with medal-match, round-lost or qualification-only basis"),
    ("r", "ui", "a1", "8.2: Show lost round with one-arrow average where applicable"),
    ("end",),
    ("end",),
    ("frag", "opt", "export requested"),
    ("m", "a1", "ui", "9: Choose PDF or CSV for selected edition"),
    ("m", "ui", "co", "10: Request export by edition ID and format"),
    ("m", "co", "ed", "11: Authorize officer and read selected released snapshot and status"),
    ("m", "co", "writer", "12: Write PDF/CSV with edition number, scope and applicable status"),
    ("r", "writer", "co", "13: Result file"),
    ("r", "co", "ui", "14: Download selected edition without changing it"),
    ("end",),
    ("end",),
])

SEQ["UC-11"] = ("Confirm Team Lineup", [
    A1, ("ui", "LineupUI", "user interaction"), ("co", "LineupCoordinator", "coordinator"),
    ("val", "LineupValidator", "business logic"), ("te", "TeamEntry", "entity"), ("mt", "Match", "entity"),
    ("rs", "RuleSet", "entity"),
    ("lu", "Lineup", "entity"), AUDIT,
], [
    ("m", "a1", "ui", "1: Select team entry"),
    ("m", "ui", "co", "2: Get eligible athletes"),
    ("m", "co", "te", "3: Read eligible qualifiers by rank"),
    ("r", "co", "ui", "4: Highest-ranked eligible lineup (3 team / 2 mixed)"),
    ("r", "ui", "a1", "5: Proposed lineup"),
    ("frag", "opt", "substitution requested"),
    ("m", "a1", "ui", "6: Enter replacement from manager’s written notice"),
    ("m", "a1", "ui", "7: Enter notice number and documented noticeReceivedAt"),
    ("end",),
    ("m", "ui", "co", "8: Validate proposed lineup"),
    ("m", "co", "val", "9: Check qualification, delegation, bow class, team makeup"),
    ("frag", "opt", "substitution requested"),
    ("m", "val", "rs", "10: Read applied substitution deadline"),
    ("r", "rs", "val", "10.1: Cutoff; require noticeReceivedAt at or before cutoff"),
    ("m", "val", "mt", "11: Check for existing match card"),
    ("end",),
    ("r", "val", "co", "12: Validation result"),
    ("frag", "alt", "5a: invalid members or missing written notice"),
    ("r", "co", "ui", "5a.1: Reject lineup with reason"),
    ("r", "ui", "a1", "5a.2: Show reason"),
    ("else", "5b: late substitution notice or existing match card"),
    ("r", "co", "ui", "5b.1: Block substitution with reason"),
    ("r", "ui", "a1", "5b.2: Show reason"),
    ("else", "valid default lineup or authorized substitution"),
    ("r", "co", "ui", "13: Ready to confirm"),
    ("m", "a1", "ui", "14: Confirm"),
    ("m", "ui", "co", "15: Save confirmed lineup"),
    ("m", "co", "val", "15.1: Recheck eligibility and substitution receipt cutoff / absence of match cards"),
    ("frag", "alt", "checks still pass"),
    ("m", "co", "lu", "16: Save lineup version and confirmedAt; store notice number and noticeReceivedAt for substitution"),
    ("m", "co", "audit", "17: Create lineup confirmation entry"),
    ("r", "co", "ui", "18: Confirmed lineup version; no cards created"),
    ("r", "ui", "a1", "19: Lineup saved"),
    ("else", "basis changed before confirmation"),
    ("r", "co", "ui", "19a: Reject; lineup unchanged"),
    ("end",),
    ("end",),
])

SLUG = {
    "UC-01": "configure-event", "UC-02": "record-entries", "UC-03": "prepare-scorecards",
    "UC-04": "enter-scorecard", "UC-05": "verify-scorecard", "UC-06": "finalize-qualification-result",
    "UC-07": "finalize-match-result", "UC-08": "amend-verified-result", "UC-09": "publish-official-results",
    "UC-10": "look-up-published-results", "UC-11": "confirm-team-lineup",
}


# Keep scenario join keys separate from the execution numbers printed on both views.
STEP = {}
for uc, (_, _, rows) in SEQ.items():
    keys = STEP[uc] = {}
    for i, (kind, *args) in enumerate(rows):
        if kind in ('m', 'r', 'a', 'c'):
            src, dst, message = args
            key, body = message.split(': ', 1)
            if key in keys:
                raise ValueError(f'{uc}: duplicate step {key}')
            keys[key] = number = str(len(keys) + 1)
            args = [src, dst, f'{number}: {body}']
        if kind in ('m', 'r', 'a', 'c', 'frag', 'else'):
            # The old scenario branch keys are not UML message numbers or SRS step IDs.
            args[-1] = re.sub(r'(?<![\w-])\d+[a-z](?:/\d*[a-z])?: ', '', args[-1])
            rows[i] = (kind, *args)


# Each start key names the first message in a referenced interaction.
PHASES = {
    'UC-04': (('1', 'Identify card'), ('5', 'Draft the scorecard'),
              ('8', 'Check signatures and submit')),
    'UC-05': (('1', 'Open card'), ('9.1', 'Review signed evidence'),
              ('11', 'Record disposition')),
}


def phases(uc):
    starts = [(int(STEP[uc][key]), title) for key, title in PHASES[uc]]
    for i, (first, title) in enumerate(starts):
        last = starts[i + 1][0] - 1 if i + 1 < len(starts) else len(STEP[uc])
        yield title, first, last


def excerpt(rows, first, last):
    """Keep only the operands that enclose messages on this detail page."""
    output, stack = [], []
    for kind, *args in rows:
        if kind == 'frag':
            stack.append((args[0], [(args[1], [])]))
        elif kind == 'else':
            stack[-1][1].append((args[0], []))
        elif kind == 'end':
            op, operands = stack.pop()
            operands = [(g, body) for g, body in operands if body]
            target = stack[-1][1][-1][1] if stack else output
            for i, (guard, body) in enumerate(operands):
                target.append(('else', guard) if i else
                              ('frag', 'opt' if op == 'alt' and len(operands) == 1 else op, guard))
                target.extend(body)
            if operands:
                target.append(('end',))
        elif first <= int(args[-1].partition(':')[0]) <= last:
            (stack[-1][1][-1][1] if stack else output).append((kind, *args))
    return output


def sequence_pages(uc, title, parts, rows):
    if uc not in PHASES:
        return [sequence(f'{uc} {title}: sequence diagram', parts, rows)]
    sections = list(phases(uc))
    # Interaction uses are opaque UML frames, not guards or message exchanges.
    overview = sequence(f'{uc} {title}: interaction overview', parts, [])
    conditions = {
        'UC-04': ('', 'If the assigned identity matches the paper', 'If preparing to submit'),
        'UC-05': ('', 'If the judge is authorized', 'After evidence review'),
    }[uc]
    for i, ((name, _, _), condition) in enumerate(zip(sections, conditions)):
        x, y, w = 22, 144 + i * 102, overview.width - 100
        if condition:
            overview.vertex(condition, x + 8, y - 27, w - 16, 24,
                            'labelBackgroundColor=#ffffff;fontSize=12;fontStyle=2;', kind='text')
        overview.vertex('ref', x, y, w, 64,
                        f'shape=umlFrame;width=48;height=20;fillColor=#ffffff;strokeColor={ACCENT};',
                        kind='frame')
        overview.vertex(f'<b>{name}</b> · page {i+2}', x + 56, y + 18, w - 112, 28,
                        'labelBackgroundColor=#ffffff;align=center;fontSize=15;', kind='text')
    overview.height = 465
    for item in overview.items:
        if item['kind'] == 'lifeline':
            item['h'] = overview.height - item['y'] - 18
    return [overview] + [
        sequence(f'{uc} {name} · messages {first}–{last}', parts, excerpt(rows, first, last))
        for name, first, last in sections
    ]


def build():
    return [(OUT / f"{uc}-{SLUG[uc]}", sequence_pages(uc, name, parts, rows))
            for uc, (name, parts, rows) in SEQ.items()]


if __name__ == "__main__":
    for f in build():
        print(f)
