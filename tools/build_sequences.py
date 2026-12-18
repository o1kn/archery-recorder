"""Sequence diagrams for the eleven Archery Recorder use cases."""
from pathlib import Path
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
    ("m", "ui", "co", "5: saveEvent"),
    ("m", "co", "tr", "5.1: findEvent"),
    ("m", "co", "val", "6: validate"),
    ("frag", "alt", "settings complete, event not duplicated and combination supported by Book 3"),
    ("c", "co", "ev", "7: createDraft"),
    ("frag", "loop", "each configured round"),
    ("c", "co", "rd", "8: createRound"),
    ("end",),
    ("r", "co", "ui", "9: Draft event"),
    ("frag", "opt", "Results Manager revises the Draft before opening"),
    ("m", "a1", "ui", "9.1: Change event or round settings"),
    ("m", "ui", "co", "9.2: reviseEvent"),
    ("m", "co", "tr", "9.3: findOtherEvent"),
    ("m", "co", "val", "9.4: validate"),
    ("frag", "alt", "revised settings valid and no other event has the category"),
    ("m", "co", "ev", "9.5: revise"),
    ("r", "co", "ui", "9.6: revised Draft event"),
    ("else", "revised settings invalid or category taken by another event"),
    ("r", "co", "ui", "9.7: issues; Draft unchanged"),
    ("end",),
    ("end",),
    ("frag", "opt", "Results Manager confirms the Draft event"),
    ("m", "a1", "ui", "9.8: Confirm and open event"),
    ("m", "ui", "co", "9.9: openEvent"),
    ("m", "co", "ev", "9.9.1: readDetails"),
    ("m", "co", "val", "9.10: checkOpen"),
    ("frag", "alt", "ready to open"),
    ("m", "co", "ev", "9.11: open"),
    ("r", "co", "ui", "9.12: open event"),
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
    ("m", "ui", "co", "2: checkEntries"),
    ("frag", "opt", "file supplied"),
    ("m", "co", "file", "3: readRows"),
    ("r", "file", "co", "4: entry rows"),
    ("end",),
    ("m", "co", "ma", "4.1: identifyAssociations"),
    ("m", "co", "ath", "4.2: findByNumbers"),
    ("m", "co", "val", "5: validate"),
    ("r", "co", "ui", "6: valid entries and errors"),
    ("m", "a1", "ui", "7: Confirm valid entries"),
    ("m", "ui", "co", "8: saveEntries"),
    ("m", "co", "ath", "8.1: findByNumbers"),
    ("m", "co", "val", "8.2: validate"),
    ("frag", "alt", "confirmed rows still valid"),
    ("frag", "loop", "each confirmed entry"),
    ("m", "co", "ath", "10: findOrRegister"),
    ("m", "co", "en", "11: createEntry"),
    ("end",),
    ("r", "co", "ui", "11.1: registered entries"),
    ("else", "checks fail at save"),
    ("r", "co", "ui", "11.2: issues; nothing saved"),
    ("end",),
    ("else", "Substitution"),
    ("m", "a1", "ui", "12: Supply team, outgoing member, replacement and notice time"),
    ("m", "ui", "co", "13: substitute"),
    ("m", "co", "ev", "13.1: readSubstitutionDeadline"),
    ("m", "co", "sc", "14: findCards"),
    ("m", "co", "val", "15: checkSubstitution"),
    ("frag", "alt", "outgoing is a member, team valid after swap, notice by deadline, no match-play card"),
    ("m", "co", "en", "16: replaceMember"),
    ("r", "co", "ui", "16.1: revised team with unchanged seed"),
    ("else", "substitution not permitted"),
    ("r", "co", "ui", "17: refusal reason and original team"),
    ("end",),
    ("end",),
])

SEQ["UC-03"] = ("Prepare Scorecards", [
    A1, ("ui", "ScorecardSetupUI", "user interaction"), ("recovery", "RecoveryCheckUI", "user interaction"),
    ("co", "ScorecardSetupCoordinator", "coordinator"),
    ("val", "AssignmentValidator", "business logic"), ("rd", "Round", "entity"),
    ("mctl", "MatchControl", "state dependent control"), ("sctl", "ScorecardControl", "state dependent control"),
    ("mt", "Match", "entity"), ("sc", "Scorecard", "entity"),
], [
    ("frag", "alt", "prepare or reassign cards"),
    ("m", "a1", "ui", "1: Select round"),
    ("m", "ui", "co", "2: loadRound"),
    ("m", "co", "rd", "3: readSheet"),
    ("r", "co", "ui", "4: round sheet"),
    ("frag", "opt", "prepare cards or record a bye"),
    ("frag", "opt", "match-play round whose supplied pairings are not yet recorded"),
    ("m", "a1", "ui", "4.1: Enter the committee's supplied pairings"),
    ("m", "ui", "co", "4.2: recordPairings"),
    ("m", "co", "val", "4.3: checkPairings"),
    ("frag", "alt", "each pairing names entries of this event"),
    ("frag", "loop", "each supplied pairing"),
    ("m", "co", "mctl", "4.4: recordPairing"),
    ("c", "mctl", "mt", "4.5: createMatch"),
    ("end",),
    ("r", "co", "ui", "4.6: recorded pairings"),
    ("else", "invalid pairing"),
    ("r", "co", "ui", "4.7: issues; no match recorded"),
    ("end",),
    ("end",),
    ("frag", "alt", "official bye"),
    ("m", "a1", "ui", "5: Identify entry advancing by bye and the committee's bye notice"),
    ("m", "ui", "co", "6: recordBye"),
    ("m", "co", "val", "6.1: checkBye"),
    ("frag", "alt", "Paired match with one supplied entry and a committee bye notice"),
    ("m", "co", "mctl", "7: recordBye"),
    ("m", "mctl", "mt", "7.1: setBye"),
    ("r", "co", "ui", "7.2: bye recorded; entry advances"),
    ("else", "no committee bye notice (incomplete pairing) or cards already issued"),
    ("r", "co", "ui", "7.3: issues; bye refused"),
    ("end",),
    ("else", "qualification or two-entry match"),
    ("m", "a1", "ui", "8: Assign target butt, position, detail and scorer to each entry"),
    ("m", "ui", "co", "9: createCards"),
    ("m", "co", "rd", "9.1: readSheet"),
    ("m", "co", "val", "10: check"),
    ("frag", "alt", "eligible active entries, valid placements and no existing cards"),
    ("frag", "loop", "each qualification entry or each entry in the paired match"),
    ("m", "co", "sctl", "11: issue"),
    ("c", "sctl", "sc", "11.1: createCard"),
    ("end",),
    ("frag", "opt", "individual, team or Mixed Team match"),
    ("m", "co", "mctl", "12: markReady"),
    ("m", "mctl", "mt", "12.1: setReady"),
    ("end",),
    ("r", "co", "ui", "13: new card numbers"),
    ("else", "cards already issued, including Void cards"),
    ("r", "co", "ui", "13.1: existing card numbers only"),
    ("else", "ineligible entry, assignment conflict or position outside its detail"),
    ("r", "co", "ui", "14: conflicts; none issued"),
    ("end",), ("end",), ("end",),
    ("frag", "opt", "Results Manager moves an issued card to another Scorer"),
    ("m", "a1", "ui", "15: Select an issued card and its new Scorer"),
    ("m", "ui", "co", "16: reassignScorer"),
    ("m", "co", "sctl", "17: reassign"),
    ("frag", "alt", "current request, card in Unverified and replacement is a Scorer"),
    ("m", "sctl", "sc", "17.1: setScorer"),
    ("r", "co", "ui", "17.2: new assignment"),
    ("else", "Verified or Void card, stale request or invalid Scorer"),
    ("r", "co", "ui", "17.3: refusal; assignment unchanged"),
    ("end",),
    ("end",),
    ("else", "after restore, including when no device receipt is available"),
    ("m", "a1", "recovery", "18: Open the recovery check for the event"),
    ("m", "recovery", "co", "19: reviewRecovery"),
    ("m", "co", "rd", "20: readAffectedRounds"),
    ("frag", "loop", "each affected round held for review"),
    ("m", "co", "sc", "21: readRecoveryState"),
    ("r", "sc", "co", "22: restored card numbers, revisions, states and server times"),
    ("r", "co", "recovery", "23: comparison with voluntary receipts and flags for missing or uncertain evidence"),
    ("m", "a1", "recovery", "24: Classify each card as matched, re-enter, re-verify, correct or unresolved"),
    ("m", "recovery", "co", "25: confirmRecovery"),
    ("m", "co", "sc", "26: readRecoveryState"),
    ("frag", "alt", "review still current and A1 has classified every affected card"),
    ("m", "co", "rd", "27: releaseRecoveryHold"),
    ("r", "co", "recovery", "28: checks audited and round released for the assigned follow-up actions"),
    ("else", "stale review"),
    ("r", "co", "recovery", "29: checks audited and round held pending a fresh review"),
    ("end",), ("end",), ("end",),
])

SEQ["UC-04"] = ("Enter Scorecard", [
    A2, ("ui", "ScoreEntryUI", "user interaction"), ("ctl", "ScorecardControl", "state dependent control"),
    ("sc", "Scorecard", "entity"), ("calc", "ScoreCalculator", "algorithm"),
    ("mctl", "MatchControl", "state dependent control"), ("mt", "Match", "entity"),
], [
    ("m", "a2", "ui", "1: Select assigned card or type paper card number"),
    ("m", "ui", "ctl", "2: open"),
    ("m", "ctl", "sc", "3: findAssigned"),
    ("frag", "alt", "round held for recovery, unknown, unassigned or non-editable card, including Void"),
    ("r", "ctl", "ui", "4: card unavailable"),
    ("else", "assigned card in NotEntered, Draft or Returned"),
    ("r", "ctl", "ui", "4.0: assigned card, saved revision and current values"),
    ("frag", "opt", "returned card"),
    ("r", "ctl", "ui", "4.1: return reason and previous values"),
    ("end",),
    ("r", "ui", "a2", "4.2: Check entry and number against paper scorecard"),
    ("frag", "opt", "identity matches the paper card"),
    ("m", "a2", "ui", "5: Enter arrow values in descending order for each end; M for a miss"),
    ("frag", "opt", "arrow score lost under Art. 13.3"),
    ("m", "a2", "ui", "5.1: Keep arrow value and mark forfeited as initialled by the judge"),
    ("end",),
    ("m", "a2", "ui", "6: Record card pair, written total and number of 10s and Xs or 9s"),
    ("frag", "loop", "first attempt; repeat the same command at most once after a successful reload and A2 confirmation"),
    ("frag", "alt", "save for later"),
    ("m", "a2", "ui", "7.1: Save draft"),
    ("m", "ui", "ctl", "7.2: saveDraft"),
    ("frag", "alt", "round released and assigned card still current and editable"),
    ("m", "ctl", "calc", "7.2.1: calculate"),
    ("m", "ctl", "sc", "7.3: storeDraft"),
    ("r", "ctl", "ui", "7.3.1: saved draft receipt and available totals"),
    ("else", "round held, stale, reassigned or Void card"),
    ("r", "ctl", "ui", "7.4: draft refused"),
    ("end",),
    ("else", "prepare to submit"),
    ("m", "a2", "ui", "8: Confirm athlete and scorer signatures"),
    ("m", "ui", "ctl", "9: submit"),
    ("m", "ctl", "calc", "10: calculate"),
    ("frag", "alt", "round released; assigned card current and editable, played ends complete, both signatures present"),
    ("m", "ctl", "sc", "11: submit"),
    ("frag", "opt", "match card"),
    ("m", "ctl", "mctl", "11.1: cardSubmitted"),
    ("frag", "opt", "first submitted card of a Ready match"),
    ("m", "mctl", "mt", "11.2: markScoring"),
    ("end",), ("end",),
    ("r", "ctl", "ui", "12: submitted card receipt"),
    ("else", "round held, invalid values, missing signature, stale, reassigned or Void card"),
    ("r", "ctl", "ui", "13: submission errors"),
    ("end",), ("end",),
    ("frag", "opt", "no reply received or stale revision reported on save or submit"),
    ("m", "ui", "ctl", "14: open"),
    ("m", "ctl", "sc", "15: findAssigned"),
    ("frag", "alt", "reload shows the submitted or saved values at the committed revision"),
    ("r", "ctl", "ui", "16: committed state and receipt; do not resend"),
    ("else", "first reply lost; reload confirms same expected revision, assignment and editable state"),
    ("r", "ctl", "ui", "17: original revision unchanged and no committed change found"),
    ("frag", "opt", "A2 elects to retry"),
    ("m", "a2", "ui", "18: Resend the same command once with the original revision"),
    ("end",),
    ("else", "conflict, stale card, recovery hold or no longer assigned"),
    ("r", "ctl", "ui", "19: stop and reconcile; do not resend"),
    ("else", "reload unavailable or second outcome still unknown"),
    ("a", "ui", "a2", "20: Outcome unknown; keep the paper card and do not resend"),
    ("end",), ("end",), ("end",), ("end",), ("end",),
])

SEQ["UC-05"] = ("Verify Scorecard", [
    A3, ("ui", "VerificationUI", "user interaction"), ("ctl", "ScorecardControl", "state dependent control"),
    ("auth", "AuthorizationPolicy", "business logic"), ("calc", "ScoreCalculator", "algorithm"),
    ("sc", "Scorecard", "entity"),
    ("mctl", "MatchControl", "state dependent control"), ("mt", "Match", "entity"),
], [
    ("m", "a3", "ui", "1: Select submitted or held scorecard"),
    ("m", "ui", "ctl", "2: openForVerification"),
    ("m", "ctl", "auth", "3: mayVerify"),
    ("frag", "alt", "round held for recovery, wrong role, own entry or card neither Submitted nor OnHold"),
    ("r", "ctl", "ui", "4: review denied"),
    ("else", "Submitted card and independent Judge"),
    ("m", "ctl", "sc", "5: readEvidence"),
    ("r", "ctl", "ui", "5.1: submitted values and signed evidence"),
    ("r", "ui", "a3", "9.1: Compare both signed scorecards"),
    ("frag", "opt", "card still Submitted and an arrow needs changing"),
    ("m", "a3", "ui", "9.2: Re-enter final arrow value as decided"),
    ("m", "ui", "ctl", "9.3: enterDecidedValue"),
    ("m", "ctl", "sc", "9.4: setArrowValue"),
    ("r", "ctl", "ui", "9.4.1: decided value receipt"),
    ("end",),
    ("m", "ui", "ctl", "10: reconcile"),
    ("frag", "alt", "electronic and paper scorecard, F-05"),
    ("m", "ctl", "calc", "10.1: reconcile"),
    ("else", "two paper scorecards, F-06"),
    ("m", "ctl", "calc", "10.2: reconcile"),
    ("end",),
    ("r", "ctl", "ui", "10.3: totals and missing figures"),
    ("frag", "alt", "round released, review still current and card still Submitted"),
    ("frag", "alt", "complete signed evidence including written total"),
    ("m", "a3", "ui", "11: Verify reviewed values"),
    ("m", "ui", "ctl", "12: verify"),
    ("m", "ctl", "sc", "13: verify"),
    ("frag", "opt", "match card"),
    ("m", "ctl", "mctl", "13.0.1: cardVerified"),
    ("frag", "opt", "both cards of the Scoring match are now Verified"),
    ("m", "mctl", "mt", "13.0.2: markReadyToFinalize"),
    ("end",), ("end",),
    ("r", "ctl", "ui", "13.1: verified card receipt"),
    ("else", "return for scorer action"),
    ("m", "a3", "ui", "14: Supply return reason"),
    ("m", "ui", "ctl", "15: returnCard"),
    ("m", "ctl", "sc", "16: setReturned"),
    ("r", "ctl", "ui", "16.1: returned card receipt"),
    ("else", "insufficient evidence"),
    ("m", "a3", "ui", "17: Hold for review"),
    ("m", "ui", "ctl", "18: hold"),
    ("m", "ctl", "sc", "19: setOnHold"),
    ("r", "ctl", "ui", "19.1: held card receipt"),
    ("end",),
    ("else", "stale review, recovery hold or Void card"),
    ("r", "ctl", "ui", "23: review refused"),
    ("end",),
    ("else", "OnHold card and independent Judge"),
    ("r", "ctl", "ui", "19.2: held card and reason"),
    ("m", "a3", "ui", "20: Release held card"),
    ("m", "ui", "ctl", "21: release"),
    ("frag", "alt", "round released, current revision and card still OnHold"),
    ("m", "ctl", "sc", "22: setSubmitted"),
    ("r", "ctl", "ui", "22.1: released card receipt"),
    ("else", "recovery hold, stale, no longer OnHold or Void"),
    ("r", "ctl", "ui", "22.2: release refused"),
    ("end",), ("end",),
])

SEQ["UC-06"] = ("Finalize Qualification Ranking", [
    A3, ("ui", "RankingUI", "user interaction"), ("ctl", "RankingControl", "state dependent control"),
    ("sctl", "ScorecardControl", "state dependent control"),
    ("en", "Entry", "entity"), ("sc", "Scorecard", "entity"), ("end", "End", "entity"),
    ("rank", "RankingCalculator", "algorithm"), ("seed", "SeedCalculator", "algorithm"),
    ("cmp", "ShootOffComparator", "algorithm"),
    ("rt", "Ranking", "entity"), ("row", "RankingEntry", "entity"),
], [
    ("m", "a3", "ui", "1: Select Qualification Round"),
    ("frag", "opt", "withdrawal or disqualification"),
    ("m", "a3", "ui", "2: Supply entry status and reason"),
    ("m", "ui", "ctl", "3: recordStatus"),
    ("frag", "break", "Qualification already Official, entry no longer active or reason missing"),
    ("r", "ctl", "ui", "3.1: status change refused"),
    ("end",),
    ("frag", "critical", "entry status change and card closure"),
    ("m", "ctl", "en", "4: setStatus"),
    ("frag", "loop", "each unverified qualification card of this entry"),
    ("m", "ctl", "sctl", "4.1: voidCard"),
    ("m", "sctl", "sc", "4.2: markVoid"),
    ("end",), ("end",), ("end",),
    ("m", "ui", "ctl", "5: compute"),
    ("m", "ctl", "en", "6: readStatusAndMembers"),
    ("m", "ctl", "sc", "7: findVerified"),
    ("frag", "alt", "required card of an eligible entry missing or unverified"),
    ("r", "ctl", "ui", "8: missing evidence"),
    ("else", "required evidence complete"),
    ("m", "ctl", "rank", "9: rank"),
    ("m", "ctl", "seed", "10: seed"),
    ("m", "ctl", "rt", "11: saveProvisional"),
    ("m", "ctl", "row", "12: link"),
    ("r", "ctl", "ui", "13: provisional places, seeds and cutoff ties"),
    ("m", "a3", "ui", "19: Confirm qualification ranking"),
    ("m", "ui", "ctl", "20: finalize"),
    ("frag", "alt", "reviewed inputs still current"),
    ("m", "ctl", "rt", "21: makeOfficial"),
    ("r", "ctl", "ui", "21.1: Official ranking and any pending cutoff ties"),
    ("frag", "loop", "unpublished Official Qualification has a pending cutoff tie and new evidence"),
    ("m", "a3", "ui", "14: Enter cutoff shoot-off evidence or absence at announcement"),
    ("m", "ui", "ctl", "15: recordCutoff"),
    ("frag", "opt", "arrows were shot"),
    ("m", "ctl", "end", "16: recordShootOff"),
    ("end",),
    ("m", "ctl", "cmp", "17: compare"),
    ("r", "cmp", "ctl", "17.1: shoot-off order and remaining ties"),
    ("m", "ctl", "row", "18: setCutoffPlace"),
    ("r", "ctl", "ui", "18.1: cutoff status"),
    ("end",),
    ("else", "inputs changed"),
    ("r", "ctl", "ui", "22: recomputation required"),
    ("end",), ("end",),
])

SEQ["UC-07"] = ("Finalize Match Result", [
    A3, ("ui", "MatchResultUI", "user interaction"), ("ctl", "MatchControl", "state dependent control"),
    ("sctl", "ScorecardControl", "state dependent control"),
    ("sc", "Scorecard", "entity"), ("pol", "MatchScoringPolicy", "algorithm"),
    ("cmp", "ShootOffComparator", "algorithm"),
    ("end", "End", "entity"), ("arrow", "Arrow", "entity"), ("mt", "Match", "entity"),
], [
    ("m", "a3", "ui", "1: Select match"),
    ("m", "ui", "ctl", "2: open"),
    ("m", "ctl", "mt", "3: readEntriesAndStatus"),
    ("frag", "alt", "Bye: read only"),
    ("m", "ctl", "mt", "4: readBye"),
    ("r", "ctl", "ui", "4.1: advancing entry and bye notice"),
    ("else", "Ready or Scoring; Judge declares a match forfeit"),
    ("m", "a3", "ui", "5: Confirm forfeit and winning entry"),
    ("m", "ui", "ctl", "6: recordForfeit"),
    ("frag", "alt", "match still Ready or Scoring and named winner is a contestant"),
    ("frag", "critical", "close outstanding cards and record the forfeit and winner together"),
    ("frag", "loop", "each unverified card of this match, including the winner's"),
    ("m", "ctl", "sctl", "6.1: voidCard"),
    ("m", "sctl", "sc", "6.2: markVoid"),
    ("end",),
    ("m", "ctl", "mt", "7: finalize"),
    ("end",),
    ("r", "ctl", "ui", "7.1: confirmed forfeit and winner"),
    ("else", "match state changed or named winner is not a contestant"),
    ("r", "ctl", "ui", "7.2: forfeit refused; match and cards unchanged"),
    ("end",),
    ("else", "ReadyToFinalize; scored match"),
    ("m", "ctl", "sc", "8: readMatchCards"),
    ("frag", "alt", "both cards verified"),
    ("m", "ctl", "pol", "9: decide"),
    ("r", "pol", "ctl", "10: winner or tie"),
    ("frag", "loop", "match remains tied"),
    ("m", "a3", "ui", "11: Enter shoot-off arrow values and closest order, or absence at announcement"),
    ("m", "ui", "ctl", "12: recordTieEnds"),
    ("frag", "opt", "arrows were shot"),
    ("m", "ctl", "end", "13: addShootOffEnd"),
    ("m", "ctl", "arrow", "14: record"),
    ("end",),
    ("m", "ctl", "cmp", "15: compare"),
    ("r", "cmp", "ctl", "15.1: shoot-off order and remaining tie"),
    ("end",),
    ("r", "ctl", "ui", "16: winner and basis"),
    ("m", "a3", "ui", "17: Confirm winner"),
    ("m", "ui", "ctl", "18: finalize"),
    ("m", "ctl", "mt", "19: finalize"),
    ("r", "ctl", "ui", "19.1: confirmed result and winner"),
    ("else", "card missing or not verified"),
    ("r", "ctl", "ui", "20: missing verified card"),
    ("end",),
    ("else", "otherwise"),
    ("r", "ctl", "ui", "21: action refused"),
    ("end",),
])

SEQ["UC-08"] = ("Correct Verified Score", [
    A3, ("ui", "CorrectionUI", "user interaction"), ("co", "CorrectionCoordinator", "coordinator"),
    ("imp", "ImpactAnalyzer", "algorithm"), ("sctl", "ScorecardControl", "state dependent control"),
    ("sc", "Scorecard", "entity"), ("arrow", "Arrow", "entity"), ("corr", "Correction", "entity"),
    ("rctl", "RankingControl", "state dependent control"), ("mctl", "MatchControl", "state dependent control"),
], [
    ("m", "a3", "ui", "1: Select verified scorecard and identify arrows, new values and reason"),
    ("m", "ui", "co", "2: preview"),
    ("m", "co", "sc", "3: readEvidence"),
    ("m", "co", "imp", "4: analyze"),
    ("r", "imp", "co", "5: affected rankings and matches"),
    ("m", "co", "mctl", "5.1: readOutcomes"),
    ("r", "co", "ui", "6: impact preview and review flags"),
    ("frag", "alt", "judge approves reviewed correction"),
    ("m", "a3", "ui", "7: Approve correction"),
    ("m", "ui", "co", "8: apply"),
    ("m", "co", "imp", "8.1: recheck"),
    ("frag", "alt", "round released, card still Verified, values valid and reviewed sources unchanged"),
    ("frag", "critical", "correct the card, audit each change and update its reviewed impact together"),
    ("m", "co", "sctl", "8.2: correct"),
    ("frag", "loop", "each changed arrow of this card"),
    ("c", "sctl", "corr", "9: createCorrection"),
    ("m", "sctl", "arrow", "10: setValue"),
    ("end",),
    ("m", "sctl", "sc", "10.1: incrementRevision"),
    ("r", "sctl", "co", "10.2: corrected card and new revision"),
    ("frag", "opt", "Official Qualification affected"),
    ("m", "co", "rctl", "11: nextVersion"),
    ("end",),
    ("frag", "opt", "finalized match affected"),
    ("m", "co", "mctl", "11.1: flagForReview"),
    ("end",),
    ("end",),
    ("r", "co", "ui", "11.1.1: correction receipt and affected results"),
    ("else", "recovery hold, not Verified, value invalid or source changed"),
    ("r", "co", "ui", "11.2: fresh preview required"),
    ("end",),
    ("else", "judge cancels"),
    ("m", "a3", "ui", "13: Discard preview without changing scores or results"),
    ("end",),
])

SEQ["UC-09"] = ("Publish Official Results", [
    A1, ("ui", "PublicationUI", "user interaction"), ("co", "PublicationCoordinator", "coordinator"),
    ("rctl", "RankingControl", "state dependent control"), ("rt", "Ranking", "entity"), ("mt", "Match", "entity"),
    ("final", "FinalRankingCalculator", "algorithm"), EXPORT,
], [
    ("m", "a1", "ui", "1: Select event and Qualification or Final results"),
    ("m", "ui", "co", "2: preview"),
    ("m", "co", "rt", "3: readState"),
    ("frag", "opt", "Final ranking requested"),
    ("m", "co", "mt", "4: readSources"),
    ("end",),
    ("frag", "alt", "Qualification not Official or cutoff unresolved; for Final also block on unfinished contests or unrecorded byes"),
    ("r", "co", "ui", "5: blockers; no publication"),
    ("else", "Official cutoff-resolved Qualification; for Final every contest Finalized and every bye recorded"),
    ("frag", "opt", "Final ranking requested"),
    ("m", "co", "final", "6: compile"),
    ("r", "final", "co", "7: final places"),
    ("end",),
    ("r", "co", "ui", "8: placing preview and review flags"),
    ("frag", "alt", "Results Manager confirms"),
    ("m", "a1", "ui", "9: Publish reviewed ranking"),
    ("m", "ui", "co", "10: publish"),
    ("m", "co", "writer", "11: write"),
    ("frag", "alt", "export succeeds"),
    ("frag", "critical", "recheck sources and publish the approved version"),
    ("frag", "opt", "Final requested"),
    ("m", "co", "mt", "11.1: recheck"),
    ("end",),
    ("m", "co", "rctl", "11.2: publish"),
    ("m", "rctl", "rt", "11.3: recheck"),
    ("frag", "alt", "sources and publication state unchanged and eligible"),
    ("frag", "alt", "Final requested"),
    ("m", "rctl", "rt", "12: saveOfficialFinal"),
    ("else", "Qualification requested"),
    ("m", "rctl", "rt", "12.1: setPublishedAt"),
    ("end",),
    ("r", "rctl", "co", "12.2: published version"),
    ("r", "co", "ui", "13: published version and download"),
    ("else", "sources or publication state changed (stale or repeated confirmation)"),
    ("r", "rctl", "co", "13.1: publication refused"),
    ("r", "co", "ui", "14: stale or repeated preview"),
    ("end",), ("end",),
    ("else", "export failed"),
    ("r", "co", "ui", "14.1: export failed; previous snapshot remains"),
    ("end",),
    ("else", "Results Manager cancels"),
    ("m", "a1", "ui", "15: Discard preview"),
    ("end",), ("end",),
])

SEQ["UC-10"] = ("Look Up Published Results", [
    A1, A4, ("ui", "LookupUI", "user interaction"), ("co", "LookupCoordinator", "coordinator"),
    ("rt", "Ranking", "entity"), EXPORT,
], [
    ("frag", "alt", "Results Manager lookup"),
    ("m", "a1", "ui", "1: Select event and ranking kind"),
    ("else", "Viewer lookup"),
    ("m", "a4", "ui", "2: Select event and ranking kind"),
    ("end",),
    ("m", "ui", "co", "3: find"),
    ("m", "co", "rt", "4: findPublished"),
    ("frag", "alt", "no published version matches"),
    ("r", "co", "ui", "5: none"),
    ("else", "published versions available"),
    ("r", "co", "ui", "6: published versions and times"),
    ("frag", "alt", "Results Manager selects a published version"),
    ("m", "a1", "ui", "7: Select ranking version"),
    ("else", "Viewer selects a published version"),
    ("m", "a4", "ui", "8: Select ranking version"),
    ("end",),
    ("m", "ui", "co", "9: detail"),
    ("m", "co", "rt", "10: readSnapshot"),
    ("r", "co", "ui", "11: saved rows and placing basis"),
    ("frag", "opt", "signed-in Results Manager (A1) requests download"),
    ("m", "a1", "ui", "12: Choose PDF or CSV"),
    ("m", "ui", "co", "13: export"),
    ("m", "co", "writer", "14: write"),
    ("r", "co", "ui", "15: file with version and publication time"),
    ("end",), ("end",),
])

SEQ["UC-11"] = ("View Live Scores", [
    A4, ("ui", "ScoreboardUI", "user interaction"), ("co", "LiveScoreCoordinator", "coordinator"),
    ("sctl", "ScorecardControl", "state dependent control"),
    ("rctl", "RankingControl", "state dependent control"), ("mctl", "MatchControl", "state dependent control"),
    ("corr", "CorrectionCoordinator", "coordinator"),
    ("sc", "Scorecard", "entity"), ("en", "Entry", "entity"), ("mt", "Match", "entity"),
    ("board", "LiveScoreboard", "algorithm"),
], [
    ("m", "a4", "ui", "1: Select event and round"),
    ("frag", "loop", "on opening, reconnecting or detecting a gap in the stream"),
    ("m", "ui", "co", "2: subscribe"),
    ("m", "co", "sc", "3: readLive"),
    ("m", "co", "en", "3.1: readStatusAndMembers"),
    ("frag", "opt", "match-play round"),
    ("m", "co", "mt", "3.2: readEntriesAndStatus"),
    ("end",),
    ("m", "co", "board", "4: build"),
    ("r", "co", "ui", "5: all current Unofficial rows"),
    ("frag", "loop", "while connected and the board is open"),
    ("frag", "opt", "a change affecting this round has committed"),
    ("frag", "alt", "scorecard recorded or changed, including a transition to Void"),
    ("a", "sctl", "co", "6: cardChanged"),
    ("else", "UC-06 excludes an entry with a Verified card"),
    ("a", "rctl", "co", "6.1: cardChanged"),
    ("else", "match result or forfeit committed"),
    ("a", "mctl", "co", "6.2: cardChanged"),
    ("else", "UC-08 correction"),
    ("a", "corr", "co", "6.3: cardChanged"),
    ("end",),
    ("m", "co", "sc", "7: readLive"),
    ("m", "co", "en", "7.1: readStatusAndMembers"),
    ("frag", "opt", "match-play round"),
    ("m", "co", "mt", "7.2: readEntriesAndStatus"),
    ("end",),
    ("m", "co", "board", "8: build"),
    ("frag", "opt", "rows changed or disappeared"),
    ("a", "co", "ui", "9: push"),
    ("end",),
    ("end",), ("end",),
    ("frag", "opt", "connection lost or sequence gap while the board is open"),
    ("a", "ui", "a4", "9.1: Show reconnecting notice"),
    ("end",), ("end",),
    ("m", "a4", "ui", "10: Close the board"),
    ("m", "ui", "co", "11: unsubscribe"),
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
            rows[i] = (kind, src, dst, f'{number}: {body}')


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
        'UC-04': ('', 'If the assigned identity matches the paper', 'Submit the card or reconcile a missing or stale reply'),
        'UC-05': ('', 'If the card is Submitted and the Judge is independent', 'After review, or independently release an OnHold card'),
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
