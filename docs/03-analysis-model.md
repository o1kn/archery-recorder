# Analysis model

## 1. Object structuring

Boundary objects take requests, control objects coordinate one use case, and entity objects hold persisted facts.

## 2. Static model

### Context and external boundaries

A1 (Results Officer), A2 (Scorekeeper) and A3 (Judge) are the only concrete external user classes. No other system exchanges data with ARS. A1 uploads the entry file and downloads result files, so files appear as labels on the A1 association. Signed paper is evidence that people inspect, not an actor.

![Software system context](../diagrams/analysis/context.png)

Figure 1. Software system context. [Draw.io source](../diagrams/analysis/context.drawio).

Role-specific screens collect requests. EntryFileReader parses an uploaded list and ResultExportWriter prepares the requested file; neither decides what is official.

![External and boundary classes](../diagrams/analysis/external-boundary-classes.png)

Figure 2. External and boundary classes. [Draw.io source](../diagrams/analysis/external-boundary-classes.drawio).

### Entity classes

![Entity relationship overview](../diagrams/analysis/entity-classes-p1.png)

Figure 3a. Entity relationships by subject. Each row shows one relationship; repeated names denote the same class. [Draw.io source for Figures 3a–3i](../diagrams/analysis/entity-classes.drawio).

![Scorecard ownership detail](../diagrams/analysis/entity-classes-p2.png)

Figure 3b. Each scorecard belongs to one target assignment or one match side, never both. [Draw.io source](../diagrams/analysis/entity-classes.drawio).

![Competition setup entities](../diagrams/analysis/entity-classes-p3.png)

Figure 3c. Events own rule versions and rounds. Each target assignment belongs to one round.

![Participant and entry entities](../diagrams/analysis/entity-classes-p4.png)

Figure 3d. Individual entries represent athletes. Team entries own lineup versions.

![Ranking and publication entities](../diagrams/analysis/entity-classes-p5.png)

Figure 3e. A ranking pins its counted card revisions. Each issued edition keeps its own placings.

![Match play entities](../diagrams/analysis/entity-classes-p6.png)

Figure 3f. A shoot-off belongs to a match. Its arrows can exist before the official match result.

![Scoring entities](../diagrams/analysis/entity-classes-p7.png)

Figure 3g. A scorecard owns its ends, scoring calls, penalties and make-up records.

![Decision and amendment entities](../diagrams/analysis/entity-classes-p8.png)

Figure 3h. A decision identifies one entry or one match side. An amendment corrects a card or revises a decision.

![Access and audit entities](../diagrams/analysis/entity-classes-p9.png)

Figure 3i. Accounts have scoped duties. Audit entries identify the actor, target and change.

| Classes | Persistent fact and relationship |
|---|---|
| Tournament, CompetitionEvent, RuleSet, Round | A tournament contains events; an event owns rule versions and rounds. |
| Athlete, Delegation, Entry, IndividualEntry, TeamEntry | A delegation registers athletes; an event entry is one athlete or a team. |
| TargetAssignment, Match, MatchSide, Lineup | A slot places an athlete at a target and session; a team side uses a versioned lineup. |
| Scorecard, End, Arrow | A card belongs to one slot or one match side; ends own arrow positions. |
| ScoringCall, Penalty, MakeUpRecord | A call records the end, both values, judge and rule; penalties stay separate. |
| RankingTable, RankingRow | Before its first successful computation, an open table has no computation time or rows. A successful computation timestamps the table, populates rows and records the rule and card revisions used; status-only rows carry no rank. |
| MatchSet, MatchResult, ShootOff, ShootOffArrow, Decision | Set scores and tie evidence support the outcome; a decision names its affected side. |
| Amendment, ResultEdition, FinalPlacing | A correction preserves history; an edition records its scope and predecessor. |
| UserAccount, Duty, UserSession, AuditEntry | Identity and duties limit access; audit entries name who changed what. |

### Control hierarchy

Coordinators handle setup, registration, lineup, amendment and lookup. Four lifecycle controls check state; validators and policies return decisions without changing it.

![Control classes by COMET category](../diagrams/analysis/control-classes.png)

Figure 4. Control classes by COMET category. [Draw.io source](../diagrams/analysis/control-classes.drawio).

## 3. Dynamic model

The two views use the same message numbers. Read them in ascending order, skipping any operand whose guard is false. A loop repeats its numbered messages. For UC-04 and UC-05, each `ref` frame names the detail page to read next.

| Use case and discussion | Sequence drawing | Communication drawing |
|---|---|---|
| [UC-01 Configure event](#uc-01-configure-event) | [Sequence](../diagrams/analysis/sequence/UC-01-configure-event.drawio) | [Communication](../diagrams/analysis/communication/UC-01-configure-event.drawio) |
| [UC-02 Record entries](#uc-02-record-entries) | [Sequence](../diagrams/analysis/sequence/UC-02-record-entries.drawio) | [Communication](../diagrams/analysis/communication/UC-02-record-entries.drawio) |
| [UC-03 Prepare scorecards](#uc-03-prepare-scorecards) | [Sequence](../diagrams/analysis/sequence/UC-03-prepare-scorecards.drawio) | [Communication](../diagrams/analysis/communication/UC-03-prepare-scorecards.drawio) |
| [UC-04 Enter scorecard](#uc-04-enter-scorecard) | [Sequence](../diagrams/analysis/sequence/UC-04-enter-scorecard.drawio) | [Communication](../diagrams/analysis/communication/UC-04-enter-scorecard.drawio) |
| [UC-05 Verify scorecard](#uc-05-verify-scorecard) | [Sequence](../diagrams/analysis/sequence/UC-05-verify-scorecard.drawio) | [Communication](../diagrams/analysis/communication/UC-05-verify-scorecard.drawio) |
| [UC-06 Finalize qualification result](#uc-06-finalize-qualification-result) | [Sequence](../diagrams/analysis/sequence/UC-06-finalize-qualification-result.drawio) | [Communication](../diagrams/analysis/communication/UC-06-finalize-qualification-result.drawio) |
| [UC-07 Finalize match result](#uc-07-finalize-match-result) | [Sequence](../diagrams/analysis/sequence/UC-07-finalize-match-result.drawio) | [Communication](../diagrams/analysis/communication/UC-07-finalize-match-result.drawio) |
| [UC-08 Amend verified result](#uc-08-amend-verified-result) | [Sequence](../diagrams/analysis/sequence/UC-08-amend-verified-result.drawio) | [Communication](../diagrams/analysis/communication/UC-08-amend-verified-result.drawio) |
| [UC-09 Publish official results](#uc-09-publish-official-results) | [Sequence](../diagrams/analysis/sequence/UC-09-publish-official-results.drawio) | [Communication](../diagrams/analysis/communication/UC-09-publish-official-results.drawio) |
| [UC-10 Look up published results](#uc-10-look-up-published-results) | [Sequence](../diagrams/analysis/sequence/UC-10-look-up-published-results.drawio) | [Communication](../diagrams/analysis/communication/UC-10-look-up-published-results.drawio) |
| [UC-11 Confirm team lineup](#uc-11-confirm-team-lineup) | [Sequence](../diagrams/analysis/sequence/UC-11-confirm-team-lineup.drawio) | [Communication](../diagrams/analysis/communication/UC-11-confirm-team-lineup.drawio) |

### UC-01 Configure event

The coordinator checks new parameters before saving the event or a new rule version; existing results keep their applied rules.

![UC-01 sequence: Configure event](../diagrams/analysis/sequence/UC-01-configure-event.png)

Figure 5. UC-01 sequence: Configure event. [Draw.io source](../diagrams/analysis/sequence/UC-01-configure-event.drawio).

![UC-01 communication: Configure event](../diagrams/analysis/communication/UC-01-configure-event.png)

Figure 6. UC-01 communication: Configure event. [Draw.io source](../diagrams/analysis/communication/UC-01-configure-event.drawio).

### UC-02 Record entries

The validator reports invalid identities, duplicates and eligibility conflicts before A1 confirms the accepted rows.

![UC-02 sequence: Record entries](../diagrams/analysis/sequence/UC-02-record-entries.png)

Figure 7. UC-02 sequence: Record entries. [Draw.io source](../diagrams/analysis/sequence/UC-02-record-entries.drawio).

![UC-02 communication: Record entries](../diagrams/analysis/communication/UC-02-record-entries.png)

Figure 8. UC-02 communication: Record entries. [Draw.io source](../diagrams/analysis/communication/UC-02-record-entries.drawio).

### UC-03 Prepare scorecards

A team match needs both lineups before assigned cards are issued; an explicit bye advances a side without a card.

![UC-03 sequence: Prepare scorecards](../diagrams/analysis/sequence/UC-03-prepare-scorecards.png)

Figure 9. UC-03 sequence: Prepare scorecards. [Draw.io source](../diagrams/analysis/sequence/UC-03-prepare-scorecards.drawio).

![UC-03 communication: Prepare scorecards](../diagrams/analysis/communication/UC-03-prepare-scorecards.png)

Figure 10. UC-03 communication: Prepare scorecards. [Draw.io source](../diagrams/analysis/communication/UC-03-prepare-scorecards.drawio).

### UC-04 Enter scorecard

A partial save keeps a returned card Returned with its reason; submission needs both signatures and every played end. Missing written figures are flagged for review.

![UC-04 sequence overview](../diagrams/analysis/sequence/UC-04-enter-scorecard-p1.png)

Figure 11. UC-04 sequence overview: identify, enter and submit. [Draw.io source](../diagrams/analysis/sequence/UC-04-enter-scorecard.drawio).

![UC-04 sequence: Identify card](../diagrams/analysis/sequence/UC-04-enter-scorecard-p2.png)

Figure 12. UC-04 sequence: check the assignment and compare the card with the paper. [Draw.io source](../diagrams/analysis/sequence/UC-04-enter-scorecard.drawio).

![UC-04 sequence: Enter values and save a draft](../diagrams/analysis/sequence/UC-04-enter-scorecard-p3.png)

Figure 13. UC-04 sequence: enter arrows, save a draft or compare the written figures. [Draw.io source](../diagrams/analysis/sequence/UC-04-enter-scorecard.drawio).

![UC-04 sequence: Check and submit](../diagrams/analysis/sequence/UC-04-enter-scorecard-p4.png)

Figure 14. UC-04 sequence: check signatures and submit the reviewed revision. [Draw.io source](../diagrams/analysis/sequence/UC-04-enter-scorecard.drawio).

![Identify card](../diagrams/analysis/communication/UC-04-enter-scorecard-p1.png)

Figure 15. UC-04 communication: identify the card and check it against the paper. [Draw.io source](../diagrams/analysis/communication/UC-04-enter-scorecard.drawio).

![Save draft](../diagrams/analysis/communication/UC-04-enter-scorecard-p2.png)

Figure 16. UC-04 communication: save a draft or compare the paper and calculated figures. [Draw.io source](../diagrams/analysis/communication/UC-04-enter-scorecard.drawio).

![Submit scorecard](../diagrams/analysis/communication/UC-04-enter-scorecard-p3.png)

Figure 17. UC-04 communication: check and submit the signed card. [Draw.io source](../diagrams/analysis/communication/UC-04-enter-scorecard.drawio).

### UC-05 Verify scorecard

The assigned judge must not be the card’s enterer. For PaperFallback, the screen shows both references and the judge compares the signed originals. The calculator reconciles the recorded figures and caps the sum at the lower written total. A missing written total cannot be supplied by calculation.

![UC-05 sequence overview](../diagrams/analysis/sequence/UC-05-verify-scorecard-p1.png)

Figure 18. UC-05 sequence overview: open, review and decide. [Draw.io source](../diagrams/analysis/sequence/UC-05-verify-scorecard.drawio).

![UC-05 sequence: Open card](../diagrams/analysis/sequence/UC-05-verify-scorecard-p2.png)

Figure 19. UC-05 sequence: check the judge’s duty and open the submitted revision. [Draw.io source](../diagrams/analysis/sequence/UC-05-verify-scorecard.drawio).

![UC-05 sequence: Review signed evidence](../diagrams/analysis/sequence/UC-05-verify-scorecard-p3.png)

Figure 20. UC-05 sequence: inspect the signed evidence and reconcile the recorded values. [Draw.io source](../diagrams/analysis/sequence/UC-05-verify-scorecard.drawio).

![UC-05 sequence: Record disposition](../diagrams/analysis/sequence/UC-05-verify-scorecard-p4.png)

Figure 21. UC-05 sequence: verify, return, rescore or hold the card. [Draw.io source](../diagrams/analysis/sequence/UC-05-verify-scorecard.drawio).

![UC-05 communication: Verify scorecard](../diagrams/analysis/communication/UC-05-verify-scorecard.png)

Figure 22. UC-05 communication: Verify scorecard. [Draw.io source](../diagrams/analysis/communication/UC-05-verify-scorecard.drawio).

### UC-06 Finalize qualification result

Every required entry needs a verified card or an official disposition, including after a correction. Status-only rows have no total, rank or seed. A3 certifies scores, resolves boundary ties and then finalizes.

![UC-06 sequence: Finalize qualification result](../diagrams/analysis/sequence/UC-06-finalize-qualification-result.png)

Figure 23. UC-06 sequence: Finalize qualification result. [Draw.io source](../diagrams/analysis/sequence/UC-06-finalize-qualification-result.drawio).

![UC-06 communication: Finalize qualification result](../diagrams/analysis/communication/UC-06-finalize-qualification-result.png)

Figure 24. UC-06 communication: Finalize qualification result. [Draw.io source](../diagrams/analysis/communication/UC-06-finalize-qualification-result.drawio).

### UC-07 Finalize match result

A numbered forfeit, no-show or DSQ needs no verified card; otherwise both cards must be verified before scoring. A3 resolves any tie and confirms both sides’ outcomes.

![UC-07 sequence: Finalize match result](../diagrams/analysis/sequence/UC-07-finalize-match-result.png)

Figure 25. UC-07 sequence: Finalize match result. [Draw.io source](../diagrams/analysis/sequence/UC-07-finalize-match-result.drawio).

![UC-07 communication: Finalize match result](../diagrams/analysis/communication/UC-07-finalize-match-result.png)

Figure 26. UC-07 communication: Finalize match result. [Draw.io source](../diagrams/analysis/communication/UC-07-finalize-match-result.drawio).

### UC-08 Amend verified result

A3 previews a documented correction before deciding. Cancellation changes nothing. Approval marks affected rankings for recomputation and current editions as under amendment. A finalized match is flagged for review; its result stands.

![UC-08 sequence: Amend verified result](../diagrams/analysis/sequence/UC-08-amend-verified-result.png)

Figure 27. UC-08 sequence: Amend verified result. [Draw.io source](../diagrams/analysis/sequence/UC-08-amend-verified-result.drawio).

![UC-08 communication: Amend verified result](../diagrams/analysis/communication/UC-08-amend-verified-result.png)

Figure 28. UC-08 communication: Amend verified result. [Draw.io source](../diagrams/analysis/communication/UC-08-amend-verified-result.drawio).

### UC-09 Publish official results

At preview and release the server checks that qualification is final, contested matches are Finalized and every bye is recorded. Release locks the scope and replaces the predecessor in one transaction; a failure leaves the old label intact.

![UC-09 sequence: Publish official results](../diagrams/analysis/sequence/UC-09-publish-official-results.png)

Figure 29. UC-09 sequence: Publish official results. [Draw.io source](../diagrams/analysis/sequence/UC-09-publish-official-results.drawio).

![UC-09 communication: Publish official results](../diagrams/analysis/communication/UC-09-publish-official-results.png)

Figure 30. UC-09 communication: Publish official results. [Draw.io source](../diagrams/analysis/communication/UC-09-publish-official-results.drawio).

### UC-10 Look up published results

A1 selects a numbered edition. A download combines its frozen snapshot with its current status, including UnderAmendment or Superseded; it never recalculates results.

![UC-10 sequence: Look up published results](../diagrams/analysis/sequence/UC-10-look-up-published-results.png)

Figure 31. UC-10 sequence: Look up published results. [Draw.io source](../diagrams/analysis/sequence/UC-10-look-up-published-results.drawio).

![UC-10 communication: Look up published results](../diagrams/analysis/communication/UC-10-look-up-published-results.png)

Figure 32. UC-10 communication: Look up published results. [Draw.io source](../diagrams/analysis/communication/UC-10-look-up-published-results.drawio).

### UC-11 Confirm team lineup

The qualification seed and its contributors do not change. A substitution is measured from when the designated official received notice, not when A1 confirmed it.

![UC-11 sequence: Confirm team lineup](../diagrams/analysis/sequence/UC-11-confirm-team-lineup.png)

Figure 33. UC-11 sequence: Confirm team lineup. [Draw.io source](../diagrams/analysis/sequence/UC-11-confirm-team-lineup.drawio).

![UC-11 communication: Confirm team lineup](../diagrams/analysis/communication/UC-11-confirm-team-lineup.png)

Figure 34. UC-11 communication: Confirm team lineup. [Draw.io source](../diagrams/analysis/communication/UC-11-confirm-team-lineup.drawio).

## 4. State-dependent control

A failed guard leaves the state unchanged.

### ScorecardControl

![ScorecardControl lifecycle](../diagrams/analysis/state/scorecard.png)

Figure 35. ScorecardControl lifecycle. [Draw.io source](../diagrams/analysis/state/scorecard.drawio).

| From | Trigger and guard | Destination and effect |
|---|---|---|
| Initial | UC-03 accepts a valid assignment | NotEntered; create a numbered blank. |
| NotEntered or Draft | Assigned A2 saves partial values at the current revision | Draft; keep the saved values. |
| Returned | Assigned A2 saves partial values at the current revision | Returned; retain the return reason. |
| NotEntered, Draft, Returned | A2 submits every played end with both signatures | Submitted; keep paper evidence and flags. |
| Submitted | Independent A3 verifies the card after reconciling the evidence | Verified; record verifier and time, then lock the card. |
| Submitted | A3 returns the card for correction or places it on hold | Returned or OnHold; record the reason and show it to A2 on return. |
| OnHold | A3 releases the hold | Submitted; review resumes. |
| Submitted | A judge records a reasoned rescore | Submitted; recompute totals. |
| Verified | A3 approves a documented amendment | Verified; new revision, old values kept. |

### MatchControl

![MatchControl lifecycle](../diagrams/analysis/state/match.png)

Figure 36. MatchControl lifecycle. [Draw.io source](../diagrams/analysis/state/match.drawio).

| From | Trigger and guard | Destination and effect |
|---|---|---|
| Supplied pairing | A1 records an official bye | Bye; the present side advances without cards. |
| Supplied team pairing | Required lineup missing | AwaitingLineup; UC-11 records confirmations only. |
| Eligible pairing | Individual match, or both lineups confirmed and A1 assigns | Ready; both cards issued. |
| Ready | First submission accepted | Scoring. |
| Scoring | Both cards verified | ReadyToFinalize; propose the outcome from the verified scores. |
| AwaitingLineup, Ready, Scoring | A3 records a numbered decision resolving both sides | ReadyToFinalize; no two verified cards needed. |
| ReadyToFinalize | Tied at match end | ShootOffPending. |
| ShootOffPending | `shootOffRecorded`: A3 records the deciding arrows and closest order | ReadyToFinalize; propose the outcome. |
| ShootOffPending | `decisionRecorded`: A3 records a numbered shoot-off forfeit | ReadyToFinalize; propose the outcome without inventing arrow scores. |
| ReadyToFinalize | A3 finalizes the resolved outcome | Finalized; save the official result once and record eligible placings if this is a medal match. |
| Finalized | `amendmentApproved`: A3 approves a correction affecting the match | Internal transition: mark affected editions. The match stays Finalized; its official result stands. |

### RankingControl

![RankingControl lifecycle](../diagrams/analysis/state/qualification-ranking.png)

Figure 37. RankingControl lifecycle. [Draw.io source](../diagrams/analysis/state/qualification-ranking.drawio).

| From | Trigger and guard | Destination and effect |
|---|---|---|
| Open or NeedsRecompute | A required entry has neither a verified card nor an official disposition | No advance; list missing evidence and compute nothing. |
| Open or NeedsRecompute | A3 requests computation; every required entry has a verified card or an official disposition | Computed; keep counted revisions. |
| Computed | A3 certifies scores | ScoresOfficial; name unresolved boundary ties. |
| ScoresOfficial | Equal totals straddle a configured boundary | TiePending; no final positions. |
| TiePending | A3 records the official tie resolution | ScoresOfficial; check remaining boundaries. |
| ScoresOfficial | No unresolved boundary; A3 finalizes | Finalized; positions and seeds available. |
| Any active state | Approved correction changes inputs | NeedsRecompute; the old table is history. |

### EditionControl

![EditionControl lifecycle](../diagrams/analysis/state/result-edition.png)

Figure 38. EditionControl lifecycle. [Draw.io source](../diagrams/analysis/state/result-edition.drawio).

| From | Trigger and guard | Destination and effect |
|---|---|---|
| Initial | No trigger | Unissued; no edition has been issued for this request. |
| Unissued | A1 requests publication; qualification and all contested matches in scope are finalized, and all byes are recorded | Preview; build the preview without issuing an edition. |
| Unissued | A1 requests publication but a scope check fails | Unissued; list the blockers. |
| Preview | A1 cancels | End; nothing saved. |
| Preview | A1 approves; file ready; eligibility, sources and base edition rechecked under lock | Published; supersede the predecessor and insert in one transaction. |
| Preview | Source changed or release fails | Unissued; discard the preview. The prior edition stays valid. |
| Published | A3 approves a UC-08 correction to this edition | UnderAmendment; keep snapshot and PDF; no new approval. |
| Published or UnderAmendment | Replacement released for the same scope | Superseded; keep for lookup. |
| Any released state | A1 looks up or exports the edition | Unchanged; return contents and current label. |

## References

- [Software requirements: use cases and business rules](02-software-requirements.md).
- Hassan Gomaa, *Software Modeling and Design: UML, Use Cases, Patterns, and Software Architectures*, Cambridge University Press, 2011.
- Object Management Group, [Unified Modeling Language 2.5.1](https://www.omg.org/spec/UML/2.5.1/).
