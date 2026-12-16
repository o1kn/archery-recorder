"""Sequence diagrams for the eleven Archery Recorder use cases."""
from pathlib import Path
import re
from diagram_lib import ACCENT, sequence

OUT = Path(__file__).resolve().parents[1] / "diagrams/analysis/sequence"

A1 = ("a1", "ResultsManager", "actor")
A2 = ("a2", "Scorer", "actor")
A3 = ("a3", "Judge", "actor")
A4 = ("a4", "Viewer", "actor")
EXPORT = ("writer", "ResultExportWriter", "output file boundary")

SEQ = {}

SEQ["UC-01"] = ("Configure Event", [
    A1, ("ui", "EventConfigUI", "user interaction"), ("co", "EventConfigCoordinator", "coordinator"),
    ("val", "RuleValidator", "business logic"), ("tr", "Tournament", "entity"),
    ("ev", "Event", "entity"), ("rd", "Round", "entity"),
], [
    ("m", "a1", "ui", "1: Add event request"),
    ("r", "ui", "a1", "2: Event form"),
    ("m", "a1", "ui", "3: Select tournament; enter category and Team substitution deadline"),
    ("m", "a1", "ui", "4: Enter round kind, stage, distance, ends and arrows per end"),
    ("m", "ui", "co", "5: saveEvent(details, rounds)"),
    ("m", "co", "tr", "5.1: findEvent(category): EventId [0..1]"),
    ("m", "co", "val", "6: validate(details, rounds, existing): Issues (BR-01, BR-10, BR-17)"),
    ("frag", "alt", "settings complete, event not duplicated and combination supported by Book 3"),
    ("c", "co", "ev", "7: create(tournament, details): status Draft"),
    ("frag", "loop", "each configured round"),
    ("c", "co", "rd", "8: create(event, roundSpec)"),
    ("end",),
    ("r", "co", "ui", "9: eventId; event Draft"),
    ("frag", "opt", "Results Manager revises the Draft before opening"),
    ("m", "a1", "ui", "9.1: Change event or round settings"),
    ("m", "ui", "co", "9.2: reviseEvent(eventId, details, rounds)"),
    ("m", "co", "tr", "9.3: findEvent(category, except: eventId): EventId [0..1]"),
    ("m", "co", "val", "9.4: validate(details, rounds, existing): Issues"),
    ("frag", "alt", "revised settings valid and no other event has the category"),
    ("m", "co", "ev", "9.5: revise(details, rounds): status stays Draft"),
    ("r", "co", "ui", "9.6: revised Draft event"),
    ("else", "revised settings invalid or category taken by another event"),
    ("r", "co", "ui", "9.7: issues; Draft unchanged"),
    ("end",),
    ("end",),
    ("frag", "opt", "Results Manager confirms the Draft event"),
    ("m", "a1", "ui", "9.8: Confirm and open event"),
    ("m", "ui", "co", "9.9: openEvent(eventId)"),
    ("m", "co", "ev", "9.9.1: readDetails(): EventDetails with type and substitutionDeadline"),
    ("m", "co", "val", "9.10: checkOpen(details): Issues (Team or Mixed Team needs deadline)"),
    ("frag", "alt", "ready to open"),
    ("m", "co", "ev", "9.11: open(): Draft → Open"),
    ("r", "co", "ui", "9.12: event Open"),
    ("else", "Team or Mixed Team event without a substitution deadline"),
    ("r", "co", "ui", "9.13: issues; event stays Draft"),
    ("end",),
    ("end",),
    ("else", "missing settings, duplicate event or unsupported combination"),
    ("r", "co", "ui", "10: issues; nothing saved"),
    ("end",),
])

SEQ["UC-02"] = ("Record Entries", [
    A1, ("ui", "EntryListUI", "user interaction"), ("file", "EntryFileReader", "input file boundary"),
    ("co", "EntryCoordinator", "coordinator"), ("val", "EntryValidator", "business logic"),
    ("ev", "Event", "entity"), ("ma", "MemberAssociation", "entity"), ("ath", "Athlete", "entity"),
    ("en", "Entry", "entity"), ("sc", "Scorecard", "entity"),
], [
    ("frag", "alt", "register entries"),
    ("m", "a1", "ui", "1: Select event and supply entry rows or file"),
    ("m", "ui", "co", "2: checkEntries(rows, file)"),
    ("frag", "opt", "file supplied"),
    ("m", "co", "file", "3: readRows(file)"),
    ("r", "file", "co", "4: rows: athleteNo, name, gender, association"),
    ("end",),
    ("m", "co", "ma", "4.1: identifies(codes): registered associations"),
    ("m", "co", "ath", "4.2: findByNumbers(athleteNos): athletes, their entries and age class"),
    ("m", "co", "val", "5: validate(rows, event, existing): EntryCheck (BR-02, BR-03)"),
    ("r", "co", "ui", "6: EntryCheck: valid rows, errors"),
    ("m", "a1", "ui", "7: Confirm valid entries"),
    ("m", "ui", "co", "8: saveEntries(confirmedRows)"),
    ("m", "co", "ath", "8.1: findByNumbers(athleteNos): athletes, their entries and age class"),
    ("m", "co", "val", "8.2: validate(confirmedRows, event, existing): EntryCheck (repeated at save)"),
    ("frag", "alt", "confirmed rows still valid"),
    ("frag", "loop", "each confirmed entry"),
    ("m", "co", "ath", "10: findOrRegister(athleteNo, association)"),
    ("m", "co", "en", "11: create(event, entryNo, athletes): EntryId"),
    ("end",),
    ("r", "co", "ui", "11.1: EntryId[*]"),
    ("else", "checks fail at save"),
    ("r", "co", "ui", "11.2: issues; nothing saved"),
    ("end",),
    ("else", "Substitution"),
    ("m", "a1", "ui", "12: Supply team, outgoing member, replacement and notice time"),
    ("m", "ui", "co", "13: substitute(team, outgoing, replacement, noticeTime)"),
    ("m", "co", "ev", "13.1: lock(): substitutionDeadline (event lock held until commit)"),
    ("m", "co", "sc", "14: findCards(replacement, team): cards, read under the event lock"),
    ("m", "co", "val", "15: checkSubstitution(team, outgoing, replacement, noticeTime, deadline, cards): Issues (BR-03, BR-08)"),
    ("frag", "alt", "outgoing is a member, team valid after swap, notice by deadline, no match-play card"),
    ("m", "co", "en", "16: replaceMember(outgoing, replacement, noticeTime)"),
    ("r", "co", "ui", "16.1: Receipt: members updated; seed unchanged"),
    ("else", "substitution not permitted"),
    ("r", "co", "ui", "17: refusal reason; members unchanged; lock released"),
    ("end",),
    ("end",),
])

SEQ["UC-03"] = ("Prepare Scorecards", [
    A1, ("ui", "ScorecardSetupUI", "user interaction"), ("co", "ScorecardSetupCoordinator", "coordinator"),
    ("val", "AssignmentValidator", "business logic"), ("rd", "Round", "entity"),
    ("mctl", "MatchControl", "state dependent control"), ("sctl", "ScorecardControl", "state dependent control"),
    ("mt", "Match", "entity"), ("sc", "Scorecard", "entity"),
], [
    ("m", "a1", "ui", "1: Select round"),
    ("m", "ui", "co", "2: loadRound(round)"),
    ("m", "co", "rd", "3: readSheet(): entries, matches, issued placements"),
    ("r", "co", "ui", "4: RoundSheet"),
    ("frag", "opt", "match-play round whose supplied pairings are not yet recorded"),
    ("m", "a1", "ui", "4.1: Enter the committee's supplied pairings"),
    ("m", "ui", "co", "4.2: recordPairings(round, pairings)"),
    ("m", "co", "val", "4.3: checkPairings(round, pairings): Issues"),
    ("frag", "alt", "each pairing names entries of this event"),
    ("frag", "loop", "each supplied pairing"),
    ("m", "co", "mctl", "4.4: recordPairing(round, matchNo, entries)"),
    ("c", "mctl", "mt", "4.5: create(round, matchNo, entries): Paired"),
    ("end",),
    ("r", "co", "ui", "4.6: MatchId[*] recorded"),
    ("else", "invalid pairing"),
    ("r", "co", "ui", "4.7: issues; no match recorded"),
    ("end",),
    ("end",),
    ("frag", "alt", "official bye"),
    ("m", "a1", "ui", "5: Identify entry advancing by bye and the committee's bye notice"),
    ("m", "ui", "co", "6: recordBye(match, entry, byeNotice)"),
    ("m", "co", "val", "6.1: checkBye(match, entry, byeNotice): Issues"),
    ("frag", "alt", "Paired match with one supplied entry and a committee bye notice"),
    ("m", "co", "mctl", "7: recordBye(match, entry, byeNotice)"),
    ("m", "mctl", "mt", "7.1: setBye(winner, byeNotice): status and outcome Bye, no cards"),
    ("r", "co", "ui", "7.2: bye recorded; entry advances"),
    ("else", "no committee bye notice (incomplete pairing) or cards already issued"),
    ("r", "co", "ui", "7.3: issues; bye refused"),
    ("end",),
    ("else", "qualification or two-entry match"),
    ("m", "a1", "ui", "8: Assign target butt, position, detail and scorer to each entry"),
    ("m", "ui", "co", "9: createCards(round, assignments)"),
    ("m", "co", "rd", "9.1: readSheet(): members and issued cards, read under the event lock"),
    ("m", "co", "val", "10: check(round, assignments, issued): Issues (A, B in AB; C, D in CD)"),
    ("frag", "alt", "valid assignments and no card yet for these entries"),
    ("frag", "loop", "each qualification entry or each entry in the paired match"),
    ("m", "co", "sctl", "11: issue(entry, round, match, scorer, placement)"),
    ("c", "sctl", "sc", "11.1: create(entry, round, match, scorer, placement): NotEntered"),
    ("end",),
    ("frag", "opt", "individual, team or Mixed Team match"),
    ("m", "co", "mctl", "12: markReady(match, cardA, cardB)"),
    ("m", "mctl", "mt", "12.1: setReady(cardA, cardB): status Ready"),
    ("end",),
    ("r", "co", "ui", "13: CardId[*] for paper scorecards"),
    ("else", "cards already issued for these entries"),
    ("r", "co", "ui", "13.1: existing CardId[*]; none issued"),
    ("else", "assignment conflict or position outside its detail"),
    ("r", "co", "ui", "14: conflicts; none issued"),
    ("end",),
    ("end",),
    ("frag", "opt", "Results Manager moves an issued card to another Scorer"),
    ("m", "a1", "ui", "15: Select an issued card and its new Scorer"),
    ("m", "ui", "co", "16: reassignScorer(card, scorer, expectedVersion)"),
    ("m", "co", "sctl", "17: reassign(card, scorer, expectedVersion)"),
    ("frag", "alt", "card not Verified, revision current and new user holds the Scorer role"),
    ("m", "sctl", "sc", "17.1: setScorer(scorer): state and enterer unchanged"),
    ("r", "co", "ui", "17.2: CardRef; the former Scorer loses access"),
    ("else", "card Verified, stale revision or user not a Scorer"),
    ("r", "co", "ui", "17.3: refusal; assignment unchanged"),
    ("end",),
    ("end",),
])

SEQ["UC-04"] = ("Enter Scorecard", [
    A2, ("ui", "ScoreEntryUI", "user interaction"), ("ctl", "ScorecardControl", "state dependent control"),
    ("sc", "Scorecard", "entity"), ("calc", "ScoreCalculator", "algorithm"),
], [
    ("m", "a2", "ui", "1: Select assigned card or type paper card number"),
    ("m", "ui", "ctl", "2: open(cardNo)"),
    ("m", "ctl", "sc", "3: findAssigned(cardNo, scorer)"),
    ("frag", "alt", "unknown or unassigned card"),
    ("r", "ctl", "ui", "4: not found"),
    ("else", "assigned card"),
    ("frag", "opt", "returned card"),
    ("r", "ctl", "ui", "4.1: returnReason, previousValues"),
    ("end",),
    ("r", "ui", "a2", "4.2: Check entry and number against paper scorecard"),
    ("frag", "opt", "identity matches the paper card"),
    ("m", "a2", "ui", "5: Enter arrow values in descending order for each end; M for a miss"),
    ("frag", "opt", "arrow score lost under Art. 13.3"),
    ("m", "a2", "ui", "5.1: Keep arrow value and mark forfeited as initialled by the judge"),
    ("end",),
    ("m", "a2", "ui", "6: Record card pair, written total and number of 10s and Xs or 9s"),
    ("m", "ui", "calc", "7: calculate(values): Totals; forfeited arrow = M"),
    ("frag", "alt", "save for later"),
    ("m", "a2", "ui", "7.1: Save draft"),
    ("m", "ui", "ctl", "7.2: saveDraft(card, values, expectedVersion)"),
    ("m", "ctl", "sc", "7.3: storeDraft(values, forfeitFlags)"),
    ("else", "prepare to submit"),
    ("m", "a2", "ui", "8: Confirm athlete and scorer signatures"),
    ("m", "ui", "ctl", "9: submit(card, values, expectedVersion)"),
    ("m", "ctl", "calc", "10: calculate(values): Totals, Issues"),
    ("frag", "alt", "assigned editable card, complete arrows and both signatures"),
    ("m", "ctl", "sc", "11: submit(values, signatures, writtenFigures): status Submitted"),
    ("r", "ctl", "ui", "12: CardRef (Submitted)"),
    ("else", "invalid values, missing signature or card no longer editable"),
    ("r", "ctl", "ui", "13: rejected: errors"),
    ("end",), ("end",), ("end",), ("end",),
])

SEQ["UC-05"] = ("Verify Scorecard", [
    A3, ("ui", "VerificationUI", "user interaction"), ("ctl", "ScorecardControl", "state dependent control"),
    ("auth", "AuthorizationPolicy", "business logic"), ("calc", "ScoreCalculator", "algorithm"),
    ("sc", "Scorecard", "entity"),
], [
    ("m", "a3", "ui", "1: Select submitted scorecard"),
    ("m", "ui", "ctl", "2: openForVerification(card)"),
    ("m", "ctl", "auth", "3: mayVerify(judge, card): Boolean (BR-12)"),
    ("frag", "alt", "not a Judge or verifying own entry"),
    ("r", "ctl", "ui", "4: denied"),
    ("else", "Judge did not enter this card"),
    ("m", "ctl", "sc", "5: readEvidence(): values, written figures, signatures"),
    ("r", "ui", "a3", "9.1: Compare both signed scorecards"),
    ("frag", "opt", "submitted arrow value needs changing"),
    ("m", "a3", "ui", "9.2: Re-enter final arrow value as decided"),
    ("m", "ui", "ctl", "9.3: enterDecidedValue(card, arrow, value, expectedVersion)"),
    ("m", "ctl", "sc", "9.4: setArrowValue(arrow, value): status stays Submitted"),
    ("end",),
    ("m", "ui", "ctl", "10: reconcile(card)"),
    ("frag", "alt", "electronic and paper scorecard"),
    ("m", "ctl", "calc", "10.1: reconcile(card, paper): Totals (F-05)"),
    ("else", "two paper scorecards"),
    ("m", "ctl", "calc", "10.2: reconcile(card, paperB): Totals (F-06)"),
    ("end",),
    ("r", "ctl", "ui", "10.3: Totals, missing written figures"),
    ("frag", "alt", "complete signed evidence including written total"),
    ("m", "a3", "ui", "11: Verify reviewed values"),
    ("m", "ui", "ctl", "12: verify(card, expectedVersion)"),
    ("m", "ctl", "sc", "13: verify(judge): status Verified"),
    ("else", "return for scorer action"),
    ("m", "a3", "ui", "14: Supply return reason"),
    ("m", "ui", "ctl", "15: returnCard(card, reason, expectedVersion)"),
    ("m", "ctl", "sc", "16: setReturned(reason): Scorer sees reason"),
    ("else", "insufficient evidence"),
    ("m", "a3", "ui", "17: Hold for review"),
    ("m", "ui", "ctl", "18: hold(card, reason, expectedVersion)"),
    ("m", "ctl", "sc", "19: setOnHold(reason)"),
    ("frag", "opt", "eligible Judge later releases held card"),
    ("m", "a3", "ui", "20: Release held card"),
    ("m", "ui", "ctl", "21: release(card, expectedVersion)"),
    ("m", "ctl", "sc", "22: setSubmitted()"),
    ("end",), ("end",), ("end",),
])

SEQ["UC-06"] = ("Finalize Qualification Ranking", [
    A3, ("ui", "RankingUI", "user interaction"), ("ctl", "RankingControl", "state dependent control"),
    ("en", "Entry", "entity"), ("sc", "Scorecard", "entity"), ("end", "End", "entity"),
    ("rank", "RankingCalculator", "algorithm"), ("seed", "SeedCalculator", "algorithm"),
    ("cmp", "ShootOffComparator", "algorithm"),
    ("rt", "Ranking", "entity"), ("row", "RankingEntry", "entity"),
], [
    ("m", "a3", "ui", "1: Select Qualification Round"),
    ("frag", "opt", "withdrawal or disqualification"),
    ("m", "a3", "ui", "2: Supply entry status and reason"),
    ("m", "ui", "ctl", "3: recordStatus(entry, status, reason)"),
    ("m", "ctl", "en", "4: setStatus(Withdrawn | Disqualified, note)"),
    ("end",),
    ("m", "ui", "ctl", "5: compute(event, entries)"),
    ("m", "ctl", "en", "6: readStatusAndMembers()"),
    ("m", "ctl", "sc", "7: findVerified(round): CardRef[*]"),
    ("frag", "alt", "required card missing or unverified"),
    ("r", "ctl", "ui", "8: missing evidence; computation blocked"),
    ("else", "required evidence complete"),
    ("m", "ctl", "rank", "9: rank(cards, entries, round): rows, cutoff ties (F-07 to F-09)"),
    ("m", "ctl", "seed", "10: seed(entries, cards): Seed[*] (F-10)"),
    ("m", "ctl", "rt", "11: saveProvisional(Qualification)"),
    ("m", "ctl", "row", "12: link(entry, rank, cards); status-only rows unranked"),
    ("r", "ctl", "ui", "13: provisional places, seeds, pending cutoff ties"),
    ("m", "a3", "ui", "19: Confirm qualification ranking"),
    ("m", "ui", "ctl", "20: finalize(ranking, inputs)"),
    ("frag", "alt", "reviewed inputs still current"),
    ("m", "ctl", "rt", "21: makeOfficial(); a cutoff tie may remain"),
    ("frag", "loop", "unpublished Official Qualification has a pending cutoff tie and new evidence"),
    ("m", "a3", "ui", "14: Enter cutoff shoot-off evidence or absence at announcement"),
    ("m", "ui", "ctl", "15: recordCutoff(ranking, sides)"),
    ("frag", "opt", "arrows were shot"),
    ("m", "ctl", "end", "16: recordShootOff(arrows, closestRank); scores unchanged"),
    ("end",),
    ("m", "ctl", "cmp", "17: compare(sides: ShootOffSide[2..*]): ShootOffOrder (F-09 uses F-13)"),
    ("r", "cmp", "ctl", "17.1: ShootOffOrder; absent side last, unresolved ties repeat"),
    ("m", "ctl", "row", "18: setCutoffPlace(order); scores unchanged"),
    ("r", "ctl", "ui", "18.1: /cutoffResolved"),
    ("end",),
    ("else", "inputs changed"),
    ("r", "ctl", "ui", "22: refused: inputs changed; recompute"),
    ("end",), ("end",),
])

SEQ["UC-07"] = ("Finalize Match Result", [
    A3, ("ui", "MatchResultUI", "user interaction"), ("ctl", "MatchControl", "state dependent control"),
    ("sc", "Scorecard", "entity"), ("pol", "MatchScoringPolicy", "algorithm"),
    ("cmp", "ShootOffComparator", "algorithm"),
    ("end", "End", "entity"), ("arrow", "Arrow", "entity"), ("mt", "Match", "entity"),
], [
    ("m", "a3", "ui", "1: Select match"),
    ("m", "ui", "ctl", "2: open(match)"),
    ("m", "ctl", "mt", "3: readEntriesAndStatus()"),
    ("frag", "alt", "Bye: read only"),
    ("m", "ctl", "mt", "4: readBye(): advancing entry; no scores"),
    ("else", "Ready or Scoring; Judge declares a forfeit"),
    ("m", "a3", "ui", "5: Confirm forfeit and winning entry"),
    ("m", "ui", "ctl", "6: recordForfeit(match, winner)"),
    ("m", "ctl", "mt", "7: finalize(winner, Forfeit)"),
    ("else", "ReadyToFinalize; scored match"),
    ("m", "ctl", "sc", "8: readMatchCards(): CardRef[2]"),
    ("frag", "alt", "both cards verified"),
    ("m", "ctl", "pol", "9: decide(cardA, cardB): Outcome (F-11, F-12)"),
    ("r", "pol", "ctl", "10: Outcome: winner or tie"),
    ("frag", "loop", "match remains tied"),
    ("m", "a3", "ui", "11: Enter shoot-off arrow values and closest order, or absence at announcement"),
    ("m", "ui", "ctl", "12: recordTieEnds(match, sides)"),
    ("frag", "opt", "arrows were shot"),
    ("m", "ctl", "end", "13: addShootOffEnd(side)"),
    ("m", "ctl", "arrow", "14: record(value, closestRank)"),
    ("end",),
    ("m", "ctl", "cmp", "15: compare(sides: ShootOffSide[2..*]): ShootOffOrder (F-11/F-12 use F-13)"),
    ("r", "cmp", "ctl", "15.1: ShootOffOrder; absent side last, unresolved tie repeats"),
    ("end",),
    ("r", "ctl", "ui", "16: winner and basis"),
    ("m", "a3", "ui", "17: Confirm winner"),
    ("m", "ui", "ctl", "18: finalize(match)"),
    ("m", "ctl", "mt", "19: finalize(winner, Score | ShootOff | Forfeit)"),
    ("else", "card missing or not verified"),
    ("r", "ctl", "ui", "20: blocked: card missing or unverified"),
    ("end",),
    ("else", "otherwise"),
    ("r", "ctl", "ui", "21: blocked: action not allowed in this state"),
    ("end",),
])

SEQ["UC-08"] = ("Correct Verified Score", [
    A3, ("ui", "CorrectionUI", "user interaction"), ("co", "CorrectionCoordinator", "coordinator"),
    ("imp", "ImpactAnalyzer", "algorithm"), ("arrow", "Arrow", "entity"), ("corr", "Correction", "entity"),
    ("rctl", "RankingControl", "state dependent control"), ("mctl", "MatchControl", "state dependent control"),
], [
    ("m", "a3", "ui", "1: Select verified scorecard and identify arrows, new values and reason"),
    ("m", "ui", "co", "2: preview(change)"),
    ("m", "co", "arrow", "3: readValue()"),
    ("m", "co", "imp", "4: analyze(change): Impact"),
    ("r", "imp", "co", "5: Impact: rankings, outdated Final, finalized matches"),
    ("m", "co", "mctl", "5.1: readOutcomes(matches); outcomes unchanged"),
    ("r", "co", "ui", "6: Impact preview; flags informational only"),
    ("frag", "alt", "judge approves reviewed correction"),
    ("m", "a3", "ui", "7: Approve correction"),
    ("m", "ui", "co", "8: apply(change, impact)"),
    ("m", "co", "imp", "8.1: recheck(impact): arrows, ranking versions, matches"),
    ("frag", "alt", "values valid and reviewed sources unchanged"),
    ("frag", "loop", "each changed arrow"),
    ("c", "co", "corr", "9: create(arrow, oldValue, newValue, reason, judge)"),
    ("m", "co", "arrow", "10: setValue(newValue)"),
    ("end",),
    ("frag", "opt", "Official Qualification affected"),
    ("m", "co", "rctl", "11: nextVersion(ranking); published snapshots kept"),
    ("end",),
    ("frag", "opt", "finalized match affected"),
    ("m", "co", "mctl", "11.1: flagForReview(match); outcome kept"),
    ("end",),
    ("else", "value invalid or source changed"),
    ("r", "co", "ui", "11.2: rejected: fresh preview needed; nothing changed"),
    ("end",),
    ("else", "judge cancels"),
    ("m", "a3", "ui", "13: Discard preview without changing scores or results"),
    ("end",),
])

SEQ["UC-09"] = ("Publish Official Results", [
    A1, ("ui", "PublicationUI", "user interaction"), ("co", "PublicationCoordinator", "coordinator"),
    ("rt", "Ranking", "entity"), ("mt", "Match", "entity"),
    ("final", "FinalRankingCalculator", "algorithm"), EXPORT,
], [
    ("m", "a1", "ui", "1: Select event and Qualification or Final results"),
    ("m", "ui", "co", "2: preview(event, kind)"),
    ("m", "co", "rt", "3: readState(): status, /cutoffResolved, version, publications"),
    ("frag", "opt", "Final ranking requested"),
    ("m", "co", "mt", "4: readSources(): statuses, verified scores, byes, versions"),
    ("end",),
    ("frag", "alt", "Qualification not Official or cutoff unresolved; for Final also block on unfinished contests or unrecorded byes"),
    ("r", "co", "ui", "5: blockers; no publication"),
    ("else", "Official cutoff-resolved Qualification; for Final every contest Finalized and every bye recorded"),
    ("frag", "opt", "Final ranking requested"),
    ("m", "co", "final", "6: compile(qualification, matches): RankingRow[*] (F-14)"),
    ("r", "final", "co", "7: Final positions; disqualified entries unranked"),
    ("end",),
    ("r", "co", "ui", "8: Preview: rows, placing basis, source versions, informational flags"),
    ("frag", "alt", "Results Manager confirms"),
    ("m", "a1", "ui", "9: Publish reviewed ranking"),
    ("m", "ui", "co", "10: publish(approved)"),
    ("m", "co", "writer", "11: write(snapshot, PDF): FileRef"),
    ("frag", "alt", "export succeeds"),
    ("frag", "critical", "event lock: recheck sources and publication state, commit together"),
    ("m", "co", "rt", "11.1: recheck(sourceVersions, publicationState)"),
    ("frag", "opt", "Final requested"),
    ("m", "co", "mt", "11.2: recheck(matchVersions): contests Finalized, byes recorded"),
    ("end",),
    ("frag", "alt", "sources and publication state unchanged and eligible"),
    ("frag", "alt", "Final requested"),
    ("m", "co", "rt", "12: saveOfficialFinal(snapshot, publishedAt, sourceQualification)"),
    ("else", "Qualification requested"),
    ("m", "co", "rt", "12.1: setPublishedAt(now, snapshot)"),
    ("end",),
    ("r", "co", "ui", "13: RankingRef: version, download"),
    ("else", "sources or publication state changed (stale or repeated confirmation)"),
    ("r", "co", "ui", "14: rejected: stale or repeated preview"),
    ("end",), ("end",),
    ("else", "export failed"),
    ("r", "co", "ui", "14.1: export failed; previous snapshot remains"),
    ("end",),
    ("else", "Results Manager cancels"),
    ("m", "a1", "ui", "15: Discard preview"),
    ("end",), ("end",),
])

SEQ["UC-10"] = ("Look Up Published Results", [
    A1, ("ui", "LookupUI", "user interaction"), ("co", "LookupCoordinator", "coordinator"),
    ("rt", "Ranking", "entity"), EXPORT,
], [
    ("note", "a1", "A4 Viewer shares messages 1–9 with A1. Only A1 can download (10–13)."),
    ("m", "a1", "ui", "1: Select event and ranking kind"),
    ("m", "ui", "co", "2: find(criteria: LookupCriteria)"),
    ("m", "co", "rt", "3: findPublished(criteria): RankingRef[*]"),
    ("frag", "alt", "no published version matches"),
    ("r", "co", "ui", "4: none"),
    ("else", "published versions available"),
    ("r", "co", "ui", "5: RankingRef[*] with publication times"),
    ("m", "a1", "ui", "6: Select ranking version"),
    ("m", "ui", "co", "7: detail(version)"),
    ("m", "co", "rt", "8: readSnapshot(version): rows, status-only entries, placing basis"),
    ("r", "co", "ui", "9: RankingView; no recalculation"),
    ("frag", "opt", "signed-in Results Manager (A1) requests download"),
    ("m", "a1", "ui", "10: Choose PDF or CSV"),
    ("m", "ui", "co", "11: export(version, format)"),
    ("m", "co", "writer", "12: write(snapshot, format): FileRef"),
    ("r", "co", "ui", "13: FileRef labelled with version and publication time"),
    ("end",), ("end",),
])

SEQ["UC-11"] = ("View Live Scores", [
    A4, ("ui", "ScoreboardUI", "user interaction"), ("co", "LiveScoreCoordinator", "coordinator"),
    ("sctl", "ScorecardControl", "state dependent control"), ("sc", "Scorecard", "entity"),
    ("board", "LiveScoreboard", "algorithm"),
], [
    ("m", "a4", "ui", "1: Select event and round"),
    ("frag", "loop", "on opening the board or reconnecting after a disconnect"),
    ("m", "ui", "co", "2: subscribe(event, round)"),
    ("m", "co", "sc", "3: readLive(event, round): saved values, statuses"),
    ("m", "co", "board", "4: build(cards): ScoreRow[*] (BR-21)"),
    ("r", "co", "ui", "5: ScoreFeed: replace all rows, labelled Unofficial"),
    ("frag", "loop", "while connected and the board is open"),
    ("frag", "opt", "a card of this round changes after commit (any card write; a UC-08 correction is signalled by CorrectionCoordinator)"),
    ("a", "sctl", "co", "6: cardChanged(card, revision)"),
    ("m", "co", "sc", "7: readLive(event, round): saved values, statuses"),
    ("m", "co", "board", "8: build(cards): ScoreRow[*]"),
    ("a", "co", "ui", "9: push(changedRows)"),
    ("end",), ("end",),
    ("frag", "opt", "connection lost while the board is open"),
    ("a", "ui", "a4", "9.1: Show reconnecting notice"),
    ("end",), ("end",),
    ("m", "a4", "ui", "10: Close the board"),
    ("m", "ui", "co", "11: unsubscribe(feed)"),
])


SLUG = {uc: title.lower().replace(" ", "-") for uc, (title, _, _) in SEQ.items()}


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
        'UC-05': ('', 'If the Judge did not enter this scorecard', 'After evidence review'),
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
