# Analysis model

Use case traceability across documents: [00 · Use case traceability](00-brief-traceability.md#use-case-traceability).

## 1. Object structuring

Boundary objects receive requests. Control objects coordinate a use case. Entity objects hold persistent data.

The table classifies nouns from business requirements and use case steps as classes, attributes or exclusions.

| Noun | Result | Reason |
|---|---|---|
| Tournament, event, round | Classes | Each has its own settings and lifetime. A tournament contains events, each with its own rounds. |
| Athlete, Member Association | Classes | An athlete number identifies a competitor across events. The association supplies the code shown in results. |
| Entry, team | Entry | A team needs only its members. One Entry holds one, two or three athletes ([DD-22](04-architecture-design.md#2-design-decisions-and-transformations)). |
| Match, bracket | Match | The committee supplies the bracket. ARS records matches and outcomes, including byes and forfeits. |
| Scorecard, end, arrow | Classes | Each level has a status or value. A scorecard also carries a monotonic `revision` used for stale-write and recovery reconciliation checks. A forfeited arrow retains its value but counts as M (F-02). |
| Score, total, set points, 10s, Xs | Attributes | They are derived from arrows or written on the card. |
| Target, target butt, position | Attributes of Scorecard | They place a card; nothing else refers to them. |
| Shoot-off | End with kind `ShootOff` | Its arrows are recorded like any end but kept out of the regulation total. |
| Correction | Class | A change to a verified arrow must keep the old value, the reason and the approving Judge. |
| Ranking, results list | Ranking and RankingEntry | A ranking has versions and a publication state; a list is a published version. |
| Judge, scorer, results manager | User with `role` | The three differ only in permissions. |
| PDF, CSV file | Dropped | Output formats of a published ranking, produced by a boundary class. |
| Venue | Attribute of Tournament | Printed in the results heading; nothing else refers to it. |
| Signals, timers, target faces | Dropped | Field equipment outside scope ([01 Scope](01-business-requirements.md#scope)). |
| Team Manager, coaches, Technical Delegate, director of shooting | Dropped | ARS stores no data about them; see [02 §2.2](02-software-requirements.md#22-user-classes-and-permissions). |
| Viewer, spectator | Dropped | A4 has no account, so ARS stores nothing about a viewer. |
| Live scoreboard, provisional place | LiveScoreboard (algorithm) | Each scorecard change triggers a fresh calculation. ARS never saves the rows ([DD-24](04-architecture-design.md#2-design-decisions-and-transformations)). |

## 2. Static model

### Context and external boundaries

Only A1 (Results Manager), A2 (Scorer) and A3 (Judge) change records. A4 (Viewer) reads live scores and published results without an account. A venue screen runs the Viewer interface in a browser. A1 imports entry lists and exports published results. Operators receive signed scorecards from athletes and written notices from Team Managers. ARS exchanges no results with external systems.

![Software system context](../diagrams/analysis/context.png)

Figure 1. Software system context. [Open image](../diagrams/analysis/context.png).

Role-specific screens collect requests. EntryFileReader parses uploads. ResultExportWriter prepares downloads. Neither determines official results.

![External and boundary classes](../diagrams/analysis/external-boundary-classes.png)

Figure 2. External and boundary classes. [Open image](../diagrams/analysis/external-boundary-classes.png).

### Actor-facing clients

Each actor's views form one user-interaction client. `LoginUI` and the signed session are a shared precondition for A1, A2 and A3; sign-in is not a separate use case in this analysis. A4 reaches every lookup, cache and live feed through the public-read access path and cannot download a file.

| Actor | Views | Client subsystem | Client contents |
|---|---|---|---|
| A1 Results Manager | `EventConfigUI`, `EntryListUI`, `ScorecardSetupUI`, `RecoveryCheckUI`, `PublicationUI`, `LookupUI` | ResultsManagerClient | Views, session/current-card state and a proxy to ARSService |
| A2 Scorer | `ScoreEntryUI` | ScorerClient | Views, session/current-card state and a proxy to ARSService |
| A3 Judge | `VerificationUI`, `RankingUI`, `MatchResultUI`, `CorrectionUI` | JudgeClient | Views, session/current-card state and a proxy to ARSService |
| A4 Viewer | `ScoreboardUI`, read-only `LookupUI` | ViewerClient | Public session/feed state and read-only proxies; no download proxy |

`LookupUI` is a shared read view used by A1 and A4; the client still enforces the role-specific download rule. The integrated communication page below is the analysis evidence from which these boundaries are grouped; the design adds the gateway, repositories and transaction boundary.

### Entity classes

![Connected entity class diagram](../diagrams/analysis/entity-classes.png)

Figure 3. Entity classes, attributes and relationships. [Open image](../diagrams/analysis/entity-classes.png).

Read associations from source to target (▶ right or down, ◀ left or up). A filled diamond marks the composition owner. A slash marks a derived attribute. For a substitute, `noticeReceivedAt` belongs to the link between Entry and Athlete. It records receipt of the written notice, not the event deadline.

`is assigned` identifies the current Scorer. `enters` identifies the user who submitted the scores, so moving a card cannot erase the evidence needed for independent verification. Before submission a card has no recorded enterer.

`{xor}` connects the two compositions that own End. Each end belongs to exactly one scorecard or, for a cutoff shoot-off, one ranking row. A scorecard can have no ends, for example if the Judge declares a forfeit before scoring starts.

| Class | Purpose | Key attributes |
|---|---|---|
| Tournament | Provides the heading and dates for the competition. | name, venue, startDate, endDate |
| Event | Groups entries and rounds for one competition category. | division, gender, ageClass, type, status, substitutionDeadline |
| Round | Specifies what the entrants shoot. | kind, stage, distanceM, endCount, arrowsPerEnd |
| MemberAssociation | Identifies the association that registers an athlete. | code, name |
| Athlete | Identifies a competitor on the roster. | athleteNo, name, gender |
| Entry | Registers one athlete, two Mixed Team members or three team members in an event. | entryNo, status, statusNote |
| Match | Identifies the contestants and, once resolved, the winner. | matchNo, status, outcome, byeNotice, reviewRequired |
| Scorecard | Records one entry’s arrows for a round and, in match play, a match. Only a Void card has a reason for closure. | cardNo, targetButt, position, detail, cardPair, status, revision, voidReason, writtenTotal, written10s, writtenXs, written9s, athleteSigned, scorerSigned, /total, /tens, /xs, /nines |
| End | Groups regular or shoot-off arrows; a regular end in the set system earns set points. | endNo, kind, /endTotal, /setPoints |
| Arrow | Keeps the recorded value even if its score is lost. | seq, value, forfeited, judgeInitials, closestRank |
| Correction | Records who approved a change to a verified arrow and why. | reason, oldValue, newValue, correctedAt |
| Ranking | Tracks each Qualification or Final version, its publication status and cutoff resolution. | kind, status, version, publishedAt, /cutoffResolved |
| RankingEntry | Lists the entry's place and counted cards, or the reason it has no place. | rank, total, tens, xs, nines, status |
| User | Identifies an operator whose role permits entry, verification or approval of a change. | name, role |

Audit history is an `AuditEntry` design entity, separate from the fourteen domain entities. It records recovery checks, corrections, flags and state-changing decisions ([BR-00](02-software-requirements.md#33-business-rules), [DD-04](04-architecture-design.md#2-design-decisions-and-transformations)).

### Control hierarchy

The tree excludes entities and boundaries. Coordinators run individual use cases. State-dependent controls guard lifecycles. Application logic checks rules (business logic) or computes values (algorithms) without changing state.

![Control class hierarchy](../diagrams/analysis/control-classes.png)

Figure 4. Control class hierarchy. [Open image](../diagrams/analysis/control-classes.png).

### Algorithm specifications

Figure 4's «algorithm» classes calculate scores, ranks and live rows. Only eligible Verified cards count towards official results. A Void card contributes neither a score nor a one-arrow average, even if it contains saved values.

In F-01 to F-14, a denotes an arrow, e an end, c a scorecard and #{…} a count. r3(x) rounds x to three decimal places.

**ScoreCalculator.calculate ([UC-04](02-software-requirements.md#uc-04-enter-scorecard), [UC-05](02-software-requirements.md#uc-05-verify-scorecard)).** Totals one card's arrows. A blank in a played end leaves the card incomplete, without a total.

| No. | Formula or rule | Source |
|---|---|---|
| F-01 | v(a) = 0 for M; v(a) = n for n = 1…10; v(a) = 10 for X. | WA Book 3 Art. 12.2, 12.2.8; [BR-05](02-software-requirements.md#33-business-rules) |
| F-02 | For a forfeiture initialled by the Judge under Art. 13.3, flag the arrow as forfeited but retain its recorded value. Credit M (zero), including for countback. | Art. 13.3; [BR-16](02-software-requirements.md#33-business-rules) |
| F-03 | E(e) = sum of the credited values in e. T(c) = sum of E(e) over played regular ends. Shoot-off ends decide ties but contribute nothing to qualification or regular match totals. | Art. 12.1.2, 12.5.2 |
| F-04 | Count credited regular arrows only. X(c) counts X; Ten(c) counts both 10 and X; Nine(c) counts 9. Compare the applicable counts for the distance with writtenXs, written10s and written9s. | Art. 12.4, 12.5.1 |

**ScoreCalculator.reconcile (UC-05).** Resolves discrepancies between two records. W is the signed paper total. T is the F-03 total.

| No. | Formula or rule | Source |
|---|---|---|
| F-05 | ElectronicAndPaper: use the paper value for each disputed arrow, then recalculate T. Use the electronic total only if the paper card has a writtenTotal. Register calculated 10s and Xs (10s and 9s at short distances) only when the applicable counts appear on paper. A missing count is not zero. | Art. 12.4.1; [BR-13](02-software-requirements.md#33-business-rules), [BR-14](02-software-requirements.md#33-business-rules) |
| F-06 | TwoPaper: take the lower disputed value for each arrow. For 10 versus X, use 10. Recalculate T, then take min(W₁, W₂, T), where W₁ and W₂ are the two written totals. Example: 57, 60 and 58 yield 57. A missing total requires review. Never substitute a calculated value. | Art. 12.4.1; [BR-14](02-software-requirements.md#33-business-rules) |

**RankingCalculator.rank ([UC-06](02-software-requirements.md#uc-06-finalize-qualification-ranking)).** Ranks verified qualification scores ([BR-06](02-software-requirements.md#33-business-rules)). Withdrawn, disqualified and short-team RankingEntry rows show status alone, without rank or total.

| No. | Formula or rule | Source |
|---|---|---|
| F-07 | Sort descending by the key K: (T, X, Ten) at long distances; (T, Ten, Nine) at 18 m and 25 m. T is the reconciled total; the other fields are the credited counts for the shooting distance. | Art. 12.5.1; [BR-07](02-software-requirements.md#33-business-rules) |
| F-08 | Rank(c) = 1 + #{c′ : K(c′) > K(c)}. Entries with equal K share a rank (1, 2, 2, 4). | Art. 12.5.1 |
| F-09 | For elimination cutoff N, let g count entries tied on total and b count entries with strictly higher totals. N includes the top-eight cutoff on the applicable 104- or 24-place chart. If b < N < b + g, the g entries shoot off after the ranking becomes Official. Ignore Xs, 10s and 9s. Store the deciding arrows in shoot-off ends. Apply F-13 to order the group without changing scores or counts. /cutoffResolved is true once every such group has a recorded order. | Art. 12.5.2, 12.5.2.1; [BR-07](02-software-requirements.md#33-business-rules) |

**SeedCalculator.seed (UC-06).** Derives team seeds from individual qualification results.

| No. | Formula or rule | Source |
|---|---|---|
| F-10 | Team: sum the three highest official totals among eligible athletes of the same Member Association, division and gender. Mixed Team: sum the totals of the highest-scoring eligible man and woman from the same Member Association and division. Sum the applicable counts from the same cards. Link those cards to the RankingEntry. If too few members qualify, assign ShortTeam without a seed. Otherwise apply F-07 to F-09. | Art. 11.4.5; [BR-03](02-software-requirements.md#33-business-rules), [BR-04](02-software-requirements.md#33-business-rules) |

**MatchScoringPolicy.decide ([UC-07](02-software-requirements.md#uc-07-finalize-match-result)).** Proposes a result from two verified cards using Book 3 set or cumulative scoring. ShootOffComparator resolves ties. For byes or forfeits, ARS records the winner and outcome without inventing scores.

| No. | Formula or rule | Source |
|---|---|---|
| F-11 | Set system: compare end totals E_A(s) and E_B(s) for each set s. Award p_A(s) = 2 if E_A(s) > E_B(s), 1 if equal, 0 otherwise. Apply the same rule to B. SP_A = Σ p_A(s). The first side to reach 6 (individual) or 5 (team, mixed team) wins. Leave remaining sets unplayed. At 5–5 after five individual sets or 4–4 after four team sets, use a shoot-off (F-13). | Art. 12.1.4.1, 12.1.4.2; [BR-17](02-software-requirements.md#33-business-rules) |
| F-12 | Cumulative: T_A = Σ E_A(e) over 5 ends (individual) or 4 ends (team, mixed team). The higher total wins; equal totals go to a shoot-off (F-13). | Art. 12.1.4.3, 12.1.4.4; [BR-17](02-software-requirements.md#33-business-rules) |

**ShootOffComparator.compare (UC-06, UC-07).** Orders two or more tied sides by shoot-off results for RankingControl (cutoff) or MatchControl (match).

| No. | Formula or rule | Source |
|---|---|---|
| F-13 | Record an End of kind ShootOff for each side that shot. A side absent at the announcement forfeits, ranks last and has no end. The tied RankingEntry owns a cutoff end. The match card owns a match shoot-off end. Compare one arrow per individual or the sum of one arrow per team member. Break equal scores by the Judge's closestRank. Compare individuals' single arrows or teams' arrows in turn, nearest the centre first. Only sides still tied shoot again, including those at equal distance or when all miss. In a match the first side wins. | Art. 12.5.2.2 to 12.5.2.4; [BR-18](02-software-requirements.md#33-business-rules) |

**FinalRankingCalculator.compile ([UC-09](02-software-requirements.md#uc-09-publish-official-results)).** Previews Final places from the event's Official Qualification ranking with its cutoff resolved, finalized contests and recorded byes. On confirmation, UC-09 rechecks these sources. Only publication saves the previewed rows as an Official Final version.

| No. | Formula or rule | Source |
|---|---|---|
| F-14 | Medal matches decide places 1–4. Group other match-play entries by elimination stage, latest first. Within each stage, rank by the losing match's one-arrow average: A = r3(sum of credited regulation arrow scores ÷ number of regulation arrows shot). Exclude shoot-off arrows. Entries without scored arrows, such as forfeits before shooting, have no A and follow those with an average. For equal A, rank shoot-off losers first by unrounded S = sum of credited shoot-off arrow scores ÷ number of shoot-off arrows shot. A shoot-off forfeit without a shot has no S and follows those with one. Remaining ties share a place. Non-qualifiers follow in qualification order. Disqualified entries have no place. | Art. 12.6 (2026-08-15), 13.1, 13.5; [BR-20](02-software-requirements.md#33-business-rules) |

**ImpactAnalyzer.analyze ([UC-08](02-software-requirements.md#uc-08-correct-verified-score)).** Identifies RankingEntry records counting the corrected card. Recomputing team totals for the same Member Association, division and applicable gender catches previously uncounted cards that now affect seeding. The preview identifies finalized matches for review and published Final versions based on changed qualification places or match arrows.

Approval flags those matches without changing outcomes. Each affected Official Qualification Ranking gets a new Provisional version. Published versions remain available unchanged. The next Final publication creates a new version.

**LiveScoreboard.build ([UC-11](02-software-requirements.md#uc-11-view-live-scores)).** Excludes Void cards, withdrawn or disqualified qualification entries and forfeited matches ([BR-21](02-software-requirements.md#33-business-rules)). Qualification rows use F-03 and F-04 on saved arrows only. F-07 orders the remaining rows. Equal keys share a provisional place. Match Play rows show set points (F-11) or running totals (F-12). ARS never stores these rows.

## 3. Dynamic model

Each use case is one connected chain from an actor through its client view and coordinator or lifecycle control to policies and domain entities. Analysis intentionally stops at entities: the web gateway, repositories, SQL and transaction boundary are design additions, not analysis participants. In the design, every command passes Access and every write commits through the gateway and Unit of Work.

Sequence and communication diagrams share chronological message numbers. Each covers one use case, so guarded operands replace Gomaa's scenario letters (A1, B1). Follow the numbers in order. Skip operands with false guards. Loops repeat their numbered messages. In a communication diagram, an asterisk before a guard, as in `*[G2]`, marks a repeated message. In [UC-04](02-software-requirements.md#uc-04-enter-scorecard) and [UC-05](02-software-requirements.md#uc-05-verify-scorecard), each `ref` names the next detail page.

Actor messages describe user actions. A message between objects names a request, such as `submit` or `decide`, or the information sent back, such as the winner or a tie. The [design transformations](04-architecture-design.md#2-design-decisions-and-transformations) specify the receiving class, parameters and result type.

| Use case and discussion | Sequence drawing | Communication drawing |
|---|---|---|
| [UC-01 Configure event](#uc-01-configure-event) | [Sequence](../diagrams/analysis/sequence/UC-01-configure-event.png) | [Communication](../diagrams/analysis/communication/UC-01-configure-event.png) |
| [UC-02 Record entries](#uc-02-record-entries) | [Sequence](../diagrams/analysis/sequence/UC-02-record-entries.png) | [Communication](../diagrams/analysis/communication/UC-02-record-entries.png) |
| [UC-03 Prepare scorecards](#uc-03-prepare-scorecards) | [Sequence](../diagrams/analysis/sequence/UC-03-prepare-scorecards.png) | [Communication](../diagrams/analysis/communication/UC-03-prepare-scorecards.png) |
| [UC-04 Enter scorecard](#uc-04-enter-scorecard) | [Sequence](../diagrams/analysis/sequence/UC-04-enter-scorecard-p1.png) | [Communication](../diagrams/analysis/communication/UC-04-enter-scorecard-p1.png) |
| [UC-05 Verify scorecard](#uc-05-verify-scorecard) | [Sequence](../diagrams/analysis/sequence/UC-05-verify-scorecard-p1.png) | [Communication](../diagrams/analysis/communication/UC-05-verify-scorecard.png) |
| [UC-06 Finalize Qualification Ranking](#uc-06-finalize-qualification-ranking) | [Sequence](../diagrams/analysis/sequence/UC-06-finalize-qualification-ranking.png) | [Communication](../diagrams/analysis/communication/UC-06-finalize-qualification-ranking.png) |
| [UC-07 Finalize match result](#uc-07-finalize-match-result) | [Sequence](../diagrams/analysis/sequence/UC-07-finalize-match-result.png) | [Communication](../diagrams/analysis/communication/UC-07-finalize-match-result.png) |
| [UC-08 Correct Verified Score](#uc-08-correct-verified-score) | [Sequence](../diagrams/analysis/sequence/UC-08-correct-verified-score.png) | [Communication](../diagrams/analysis/communication/UC-08-correct-verified-score.png) |
| [UC-09 Publish official results](#uc-09-publish-official-results) | [Sequence](../diagrams/analysis/sequence/UC-09-publish-official-results.png) | [Communication](../diagrams/analysis/communication/UC-09-publish-official-results.png) |
| [UC-10 Look up published results](#uc-10-look-up-published-results) | [Sequence](../diagrams/analysis/sequence/UC-10-look-up-published-results.png) | [Communication](../diagrams/analysis/communication/UC-10-look-up-published-results.png) |
| [UC-11 View live scores](#uc-11-view-live-scores) | [Sequence](../diagrams/analysis/sequence/UC-11-view-live-scores.png) | [Communication](../diagrams/analysis/communication/UC-11-view-live-scores.png) |

The single [integrated communication page](../diagrams/design/integrated-communication.png) joins all eleven SEQ definitions, as in Gomaa's integrated communication diagram. Each participant appears once. Each link names the messages it carries across all use cases, merged by direction and without sequence numbers. A filled arrowhead (▶) marks a synchronous request and an open one (▷) an asynchronous signal, pointing to the receiver. Replies are omitted, because each synchronous request returns its result to the sender. This page is a cross-check, not a second message source: `tools/build_sequences.py` remains the sole source of truth.

### UC-01 Configure event

The Results Manager configures the event and rounds, taking the Team or Mixed Team substitution deadline from the approved schedule. The coordinator checks the Tournament for duplicate categories. RuleValidator checks division, gender, age class, event type, distance, ends and arrows per end. Missing settings, duplicates or unsupported combinations prevent saving a Draft.

Both checks repeat when the Results Manager revises the Draft. The duplicate search excludes the Draft itself. On confirmation, RuleValidator checks for the required Team or Mixed Team deadline before the coordinator opens the event.

![UC-01 sequence: Configure event](../diagrams/analysis/sequence/UC-01-configure-event.png)

Figure 5. [UC-01](02-software-requirements.md#uc-01-configure-event) sequence: Configure event. [Open image](../diagrams/analysis/sequence/UC-01-configure-event.png).

![UC-01 communication: Configure event](../diagrams/analysis/communication/UC-01-configure-event.png)

Figure 6. UC-01 communication: Configure event. [Open image](../diagrams/analysis/communication/UC-01-configure-event.png).

### UC-02 Record entries

The coordinator retrieves registered Member Associations, existing entries and age classes. Before the Results Manager confirms entries, EntryValidator checks identities, association, duplicates, team eligibility and one age class per athlete. It repeats these checks at save time. Stale previews save nothing.

For a substitution, the Results Manager identifies the team, outgoing member and replacement, then records when the Team Manager's written notice arrived. EntryValidator checks outgoing membership and BR-03 eligibility after the swap. The replacement must have shot qualification for the same Member Association and division. Notice must arrive by the Event deadline (Art. 11.4.5). The team must have no match-play card yet. Refusal leaves membership unchanged. Substitution never changes qualification scores used for seeding.

![UC-02 sequence: Record entries](../diagrams/analysis/sequence/UC-02-record-entries.png)

Figure 7. [UC-02](02-software-requirements.md#uc-02-record-entries) sequence: Record entries. [Open image](../diagrams/analysis/sequence/UC-02-record-entries.png).

![UC-02 communication: Record entries](../diagrams/analysis/communication/UC-02-record-entries.png)

Figure 8. UC-02 communication: Record entries. [Open image](../diagrams/analysis/communication/UC-02-record-entries.png).

### UC-03 Prepare scorecards

For match play, the Results Manager records the committee's pairings. MatchControl creates each match as Paired. A bye requires the committee's notice reference. MatchControl records it and advances the sole entry without a card. Without notice, AssignmentValidator rejects the incomplete pairing.

**Recovery after `ars-restore`.** A1 may open `RecoveryCheckUI` and submit the last acknowledged device receipt voluntarily supplied after reconnecting: card number, revision, state and server time. `ScorecardSetupCoordinator.reviewRecovery` reads the restored card state (`readRecoveryState`) from `Scorecard` and compares the receipt without overwriting the restored record. Missing, different or uncertain evidence is flagged and audited. A1 then classifies every affected card as matched, re-enter, re-verify, correct or unresolved. The round stays held until every affected card is classified; once classified, it is released for the assigned UC-04/05/08 follow-up without waiting for re-entry to finish. Cards classified as unresolved stay flagged, are excluded from live results and block dependent finalization and publication until resolved. A2 and A3 use their normal score-entry and verification flows; A1 does not enter scores.


The Results Manager assigns a target butt, position, detail and Scorer to each eligible entry. AssignmentValidator checks for conflicts in the round. Positions A and B belong to detail AB; C and D belong to CD. ScorecardControl issues numbered NotEntered cards. Once both match cards exist, MatchControl marks the match Ready.

Only cards in the Unverified state can change hands. ScorecardControl checks that the request is current and the replacement is a Scorer. Reassignment keeps the scores, state and recorded enterer. A Void card cannot be reassigned or reissued.

![UC-03 sequence: Prepare scorecards](../diagrams/analysis/sequence/UC-03-prepare-scorecards.png)

Figure 9. [UC-03](02-software-requirements.md#uc-03-prepare-scorecards) sequence: Prepare scorecards. [Open image](../diagrams/analysis/sequence/UC-03-prepare-scorecards.png).

![UC-03 communication: Prepare scorecards](../diagrams/analysis/communication/UC-03-prepare-scorecards.png)

Figure 10. UC-03 communication: Prepare scorecards. [Open image](../diagrams/analysis/communication/UC-03-prepare-scorecards.png).

### UC-04 Enter scorecard

The Scorer records each played end's arrows, Judge-initialled forfeitures, written total and applicable counts. Drafts may be incomplete. `ScorecardControl` calls `ScoreCalculator`; the view never calls the algorithm directly. For a match card, a committed submission sends `cardSubmitted` to MatchControl, which marks the first submitted card's match Scoring. Submission requires complete played ends and both signatures. ARS flags missing written figures for the Judge. If a card becomes Void while open, ARS refuses both `saveDraft` and `submit`.

If the reply to a save or submit is lost, A2 reloads the card and compares its state and revision. A committed state is shown without resending. Only when the reload proves the original revision is still current may A2 retry once with that same expected revision; an unavailable or still-unknown result is reported as unknown and the paper card is retained.


![UC-04 sequence overview](../diagrams/analysis/sequence/UC-04-enter-scorecard-p1.png)

Figure 11. [UC-04](02-software-requirements.md#uc-04-enter-scorecard) sequence overview: identify, enter and submit. [Open image](../diagrams/analysis/sequence/UC-04-enter-scorecard-p1.png).

![UC-04 sequence: Identify card](../diagrams/analysis/sequence/UC-04-enter-scorecard-p2.png)

Figure 12. UC-04 sequence: check the assignment and compare the card with the paper. [Open image](../diagrams/analysis/sequence/UC-04-enter-scorecard-p2.png).

![UC-04 sequence: Enter values and save a draft](../diagrams/analysis/sequence/UC-04-enter-scorecard-p3.png)

Figure 13. UC-04 sequence: enter arrows, save a draft or compare the written figures. [Open image](../diagrams/analysis/sequence/UC-04-enter-scorecard-p3.png).

![UC-04 sequence: Check and submit](../diagrams/analysis/sequence/UC-04-enter-scorecard-p4.png)

Figure 14. UC-04 sequence: check signatures and submit the reviewed revision. [Open image](../diagrams/analysis/sequence/UC-04-enter-scorecard-p4.png).

![Identify card](../diagrams/analysis/communication/UC-04-enter-scorecard-p1.png)

Figure 15. UC-04 communication: identify the card and check it against the paper. [Open image](../diagrams/analysis/communication/UC-04-enter-scorecard-p1.png).

![Save draft](../diagrams/analysis/communication/UC-04-enter-scorecard-p2.png)

Figure 16. UC-04 communication: save a draft or compare the paper and calculated figures. [Open image](../diagrams/analysis/communication/UC-04-enter-scorecard-p2.png).

![Submit scorecard](../diagrams/analysis/communication/UC-04-enter-scorecard-p3.png)

Figure 17. UC-04 communication: check and submit the signed card. [Open image](../diagrams/analysis/communication/UC-04-enter-scorecard-p3.png).

### UC-05 Verify scorecard

An independent Judge re-enters disputed values as decided, reconciles both records under F-05 or F-06, then verifies, returns or holds the Submitted card. A match card that becomes Verified sends `cardVerified` to MatchControl; when both cards are verified, MatchControl marks the match ReadyToFinalize. A card that becomes Void leaves the worklist. An OnHold card is released in a later independent Judge action through `release`; that action is separate from the hold decision. Even a Judge with the review open cannot change or release a Void card. Changes to verified values require [UC-08](02-software-requirements.md#uc-08-correct-verified-score).


![UC-05 sequence overview](../diagrams/analysis/sequence/UC-05-verify-scorecard-p1.png)

Figure 18. [UC-05](02-software-requirements.md#uc-05-verify-scorecard) sequence overview: open, review and decide. [Open image](../diagrams/analysis/sequence/UC-05-verify-scorecard-p1.png).

![UC-05 sequence: Open card](../diagrams/analysis/sequence/UC-05-verify-scorecard-p2.png)

Figure 19. UC-05 sequence: check the Judge’s authorization and open the submitted card. [Open image](../diagrams/analysis/sequence/UC-05-verify-scorecard-p2.png).

![UC-05 sequence: Review signed evidence](../diagrams/analysis/sequence/UC-05-verify-scorecard-p3.png)

Figure 20. UC-05 sequence: inspect the signed evidence and reconcile the recorded values. [Open image](../diagrams/analysis/sequence/UC-05-verify-scorecard-p3.png).

![UC-05 sequence: Record disposition](../diagrams/analysis/sequence/UC-05-verify-scorecard-p4.png)

Figure 21. UC-05 sequence: verify, return or hold the card. [Open image](../diagrams/analysis/sequence/UC-05-verify-scorecard-p4.png).

![UC-05 communication: Verify scorecard](../diagrams/analysis/communication/UC-05-verify-scorecard.png)

Figure 22. UC-05 communication: Verify scorecard. [Open image](../diagrams/analysis/communication/UC-05-verify-scorecard.png).

### UC-06 Finalize qualification ranking

Before Qualification becomes Official, the Judge records a withdrawal or disqualification and its reason. RankingControl changes the entry's status and asks ScorecardControl to void only its outstanding qualification cards. An existing Verified card stays on file, but its score no longer counts towards a place or team seed.

The Judge checks the provisional ranking and confirms it. If equal totals cross the cutoff, the Judge records shoot-off evidence on the Official ranking. Publication waits for the tie to be resolved.

![UC-06 sequence: Finalize Qualification Ranking](../diagrams/analysis/sequence/UC-06-finalize-qualification-ranking.png)

Figure 23. [UC-06](02-software-requirements.md#uc-06-finalize-qualification-ranking) sequence: Finalize Qualification Ranking. [Open image](../diagrams/analysis/sequence/UC-06-finalize-qualification-ranking.png).

![UC-06 communication: Finalize Qualification Ranking](../diagrams/analysis/communication/UC-06-finalize-qualification-ranking.png)

Figure 24. UC-06 communication: Finalize Qualification Ranking. [Open image](../diagrams/analysis/communication/UC-06-finalize-qualification-ranking.png).

### UC-07 Finalize match result

In Ready or Scoring, the Judge can confirm a match forfeit and name the winner. MatchControl records the result and closes both sides' outstanding cards together, moving the match directly to Finalized. A stale or invalid forfeit is refused without changing the match or cards. For example, if one card is Verified and the other OnHold, only the held card becomes Void.


A scored result requires ReadyToFinalize and two Verified cards. Absence at a shoot-off falls under F-13 and leaves both cards Verified. A Bye only displays the advancing entry. A finalized match review flag is informational: UC-08 records it on the historical Match record and it does not block publication or change the winner.


![UC-07 sequence: Finalize match result](../diagrams/analysis/sequence/UC-07-finalize-match-result.png)

Figure 25. [UC-07](02-software-requirements.md#uc-07-finalize-match-result) sequence: Finalize match result. [Open image](../diagrams/analysis/sequence/UC-07-finalize-match-result.png).

![UC-07 communication: Finalize match result](../diagrams/analysis/communication/UC-07-finalize-match-result.png)

Figure 26. UC-07 communication: Finalize match result. [Open image](../diagrams/analysis/communication/UC-07-finalize-match-result.png).

### UC-08 Correct verified score

Only a Verified card can be corrected. The Judge proposes a value with a reason, then reviews affected rankings, team seeds and finalized matches. Cancellation changes nothing. Approval records both values in a Correction. Each affected Official Qualification Ranking gets a new Provisional version. ARS reports outdated published Final versions without changing them. Match review flags neither alter results nor block processing.

![UC-08 sequence: Correct Verified Score](../diagrams/analysis/sequence/UC-08-correct-verified-score.png)

Figure 27. [UC-08](02-software-requirements.md#uc-08-correct-verified-score) sequence: Correct Verified Score. [Open image](../diagrams/analysis/sequence/UC-08-correct-verified-score.png).

![UC-08 communication: Correct Verified Score](../diagrams/analysis/communication/UC-08-correct-verified-score.png)

Figure 28. UC-08 communication: Correct Verified Score. [Open image](../diagrams/analysis/communication/UC-08-correct-verified-score.png).

### UC-09 Publish official results

The Results Manager previews places, their basis and match review flags. Qualification must be Official with its cutoff resolved. Final also requires finalized contests and recorded byes (F-14). A forfeit supplies a winner without using any Void card for an average. ARS rejects stale or repeated confirmations. Publication freezes the reviewed results on the existing Qualification or next Official Final version. Earlier versions stay unchanged.

![UC-09 sequence: Publish official results](../diagrams/analysis/sequence/UC-09-publish-official-results.png)

Figure 29. [UC-09](02-software-requirements.md#uc-09-publish-official-results) sequence: Publish official results. [Open image](../diagrams/analysis/sequence/UC-09-publish-official-results.png).

![UC-09 communication: Publish official results](../diagrams/analysis/communication/UC-09-publish-official-results.png)

Figure 30. UC-09 communication: Publish official results. [Open image](../diagrams/analysis/communication/UC-09-publish-official-results.png).

### UC-10 Look up published results

The Results Manager or Viewer selects an event, ranking kind and published version. Both see the saved rows and placing basis despite later corrections. The Viewer's interaction ends with message 11. Only the Results Manager may download that version as PDF or CSV.

![UC-10 sequence: Look up published results](../diagrams/analysis/sequence/UC-10-look-up-published-results.png)

Figure 31. [UC-10](02-software-requirements.md#uc-10-look-up-published-results) sequence: Look up published results. [Open image](../diagrams/analysis/sequence/UC-10-look-up-published-results.png).

![UC-10 communication: Look up published results](../diagrams/analysis/communication/UC-10-look-up-published-results.png)

Figure 32. UC-10 communication: Look up published results. [Open image](../diagrams/analysis/communication/UC-10-look-up-published-results.png).

### UC-11 View live scores

Opening, reconnecting or detecting a stream gap replaces the board with all current rows. ScorecardControl signals `cardChanged` after a saved change, including Void. RankingControl signals when an entry with a Verified card becomes ineligible. MatchControl signals `cardChanged` after a committed match result or forfeit. CorrectionCoordinator signals after UC-08. These controls are asynchronous sources, not actions started by the Viewer. Nothing is sent on rollback.

LiveScoreCoordinator rebuilds the round and sends changed rows and the keys of removed rows. A withdrawal can remove one row and change several places. A match forfeit removes the whole match row.

![UC-11 sequence: View live scores](../diagrams/analysis/sequence/UC-11-view-live-scores.png)

Figure 33. [UC-11](02-software-requirements.md#uc-11-view-live-scores) sequence: View live scores. [Open image](../diagrams/analysis/sequence/UC-11-view-live-scores.png).

![UC-11 communication: View live scores](../diagrams/analysis/communication/UC-11-view-live-scores.png)

Figure 34. UC-11 communication: View live scores. [Open image](../diagrams/analysis/communication/UC-11-view-live-scores.png).

## 4. State-dependent control

A failed guard leaves the state unchanged. The Message column cites the use case and message number shared by both views in [section 3](#3-dynamic-model).

### ScorecardControl

![ScorecardControl lifecycle](../diagrams/analysis/state/scorecard.png)

Figure 35. ScorecardControl lifecycle. [Open image](../diagrams/analysis/state/scorecard.png).

| From | Trigger and guard | Destination and effect | Message |
|---|---|---|---|
| Initial | `issue` [valid assignment in [UC-03](02-software-requirements.md#uc-03-prepare-scorecards)] / create card | NotEntered; create a numbered blank. | UC-03: 23–24 |
| NotEntered or Draft | `saveDraft` [assigned scorer] | Draft; keep entered values. | UC-04: 12–14 |
| Returned | `saveDraft` [assigned scorer] | Returned; keep the reason visible until resubmission. | UC-04: 12–14 |
| NotEntered, Draft or Returned | `submit` [assigned scorer; all played ends; both signatures] | Submitted; retain the recorded evidence; notify MatchControl after commit. | UC-04: 18–22 |
| Submitted | `enterDecidedValue` [independent judge] | Submitted; recalculate totals and reconcile again. | UC-05: 9–10 |
| Submitted | `verify` [judge ≠ enterer; paper evidence reconciled] | Verified; link the verifier and lock the card against ordinary edits; notify MatchControl after commit. | UC-05: 17–20 |
| Submitted | `returnCard` [judge] or `hold` [judge] | Returned or OnHold; record the reason. | UC-05: 23–24, 27–28 |
| OnHold | `release` [judge] | Submitted; resume review independently of the earlier hold decision. | UC-05: 33–34 |
| Unverified (any substate) | `reassign` [Results Manager; new user holds the Scorer role; revision current] | Stay in the same substate. Change the assigned Scorer and keep the recorded enterer. | UC-03: 32–33 |
| Unverified (any substate) | `voidCard` [Judge confirms withdrawal or disqualification, or a match forfeit] | Void; record the reason and retain all evidence. No further transition is allowed. | UC-06: 6–7; UC-07: 8–9 |
| Verified | `correct` [judge approves [UC-08](02-software-requirements.md#uc-08-correct-verified-score)] | Verified; retain old and new values, increment `revision` once and apply the reviewed impact. | UC-08: 11–15 |

### MatchControl

![MatchControl lifecycle](../diagrams/analysis/state/match.png)

Figure 36. MatchControl lifecycle. [Open image](../diagrams/analysis/state/match.png).

| From | Trigger and guard | Destination and effect | Message |
|---|---|---|---|
| Initial | `recordPairing`: Results Manager records a supplied pairing | Paired; the match exists without cards. | UC-03: 8–9 |
| Paired | `recordBye` [committee bye notice] | Bye; record outcome Bye and the advancing entry, without issuing cards. | UC-03: 15–16 |
| Paired | `markReady` [two entries; both cards issued] | Ready; issue both numbered cards. | UC-03: 25–26 |
| Ready | `cardSubmitted` | Scoring; MatchControl records the submitted-card signal. | UC-04: 21–22 |
| Scoring | `cardVerified` [both cards Verified] | ReadyToFinalize; [UC-07](02-software-requirements.md#uc-07-finalize-match-result) compares the scores with `decide`. | UC-05: 19–20 |
| Ready or Scoring | `recordForfeit` [winner is a contestant] | Finalized directly; void outstanding cards and record the winner and Forfeit outcome in the same action. A stale or invalid request leaves the match unchanged. | UC-07: 7–12 |
| ReadyToFinalize | `recordTieEnds` [tied] | ReadyToFinalize; compare with F-13 and repeat for tied sides. Absence at the announcement counts as a forfeit under F-13, without an invented end. | UC-07: 17–21 |
| ReadyToFinalize | `finalize` [winner known] | Finalized; record outcome and winner. | UC-07: 24–25 |
| Finalized | `flagForReview`: correction impact includes this historical match | Update `Match.reviewRequired` in the audit trail; this is not a state transition and does not block publication. | UC-08: 17 |

**Bye example (C1/C4).** In an 8-slot bracket with 5 entries, the three highest-qualified entries receive byes under the committee's bye notice: each of those three matches is recorded as Bye with the advancing entry, no cards, no score and no opponent. The remaining two entries play a normal contest; winners join the byes in the next round. A forfeit is different: both contestants exist and were paired; the Judge declares the winner while the match is Ready or Scoring, outstanding cards become Void and the match moves directly to Finalized.

### RankingControl

![RankingControl lifecycle](../diagrams/analysis/state/ranking.png)

Figure 37. RankingControl lifecycle. [Open image](../diagrams/analysis/state/ranking.png).

| From | Trigger and guard | Destination and effect | Message |
|---|---|---|---|
| Open or Provisional | `recordStatus` [entry active; reason given] | Same state; set the entry status, void its unverified qualification cards and exclude it from places and seeds. | UC-06: 3–7 |
| Open | `compute` [required card missing or unverified] | Open; list missing verified cards or unresolved entry statuses. No Ranking exists yet. | UC-06: 8–11 |
| Open | `compute` [inputs ready] | Provisional; apply statuses, rank and seed the first Ranking and its RankingEntry records. | UC-06: 8–15 |
| Provisional | `compute` [inputs ready] | Provisional; replace the Provisional version. | UC-06: 8–15 |
| Provisional | `finalize` [inputs changed] | Provisional; confirmation is refused and A3 recomputes the ranking. | UC-06: 18, 28 |
| Provisional | `finalize` [judge; inputs current] | Official; scores and counts are fixed. | UC-06: 18–19 |
| Official | `recordCutoff` [unpublished; not cutoffResolved] | Official; order the tied entries with F-13 without changing scores. | UC-06: 22–27 |
| Official | `publish` [unpublished; cutoffResolved; inputs current] | Official; set publishedAt and freeze the snapshot. | UC-09: 13–16 |
| Official | `nextVersion` [correction affects this ranking] | Provisional for the next version; preserve the prior Official version and its publication time. | UC-08: 16 |

Only Qualification follows this lifecycle. [UC-09](02-software-requirements.md#uc-09-publish-official-results) compiles Final from Official sources; at publication RankingControl saves it as Official, without a Provisional state.

## Appendix A. Replay of Paris 2024, men's individual recurve

This appendix runs the formulas of section 2 on one real event and compares the outcome with the published results. The data come from the Paris 2024 Results Book issued by Ianseo ([BOOK.pdf](https://www.ianseo.net/TourData/2024/19201/BOOK.pdf)): the Qualification Round on pages 19–20 and the Individual Matches Scorecards on pages 34–35. The data and checks are in `tools/test_replay_paris2024.py`, which runs with the other tests.

Source labels:

- **Results Book:** the value is printed in the official results.
- **Broadcast:** seen in a rebroadcast of the final ([thOw7t0E5_E](https://www.youtube.com/watch?v=thOw7t0E5_E)). It is not an official record.
- **Computed:** derived by the replay from values in the Results Book.
- **Inferred:** the model requires the step, but no source shows it, for example score entry, paper signatures and the Judge's verification.
- **Constructed:** test data made for a rule that the event did not exercise.

### Rule version

Paris 2024 used the Book 3 rules of 2024. They agree with the 2026 rules on set points and on the shoot-off. They differ in two places:

- Ordinary ties at long distance. In 2024 they were broken by 10s (including Xs), then Xs. Book 3 2026-01-27, Art. 12.5.1, uses Xs, then 10s ([Judging Newsletter 117](https://extranet.worldarchery.sport/documents/index.php/Judging/Judging_Newsletter/Newsletter117_March2026.pdf) lists the change). F-07 follows the 2026 order.
- Final places below the medals. Paris 2024 ranked places 5–8 by its own rule and shared places 9, 17 and 33. F-14 follows Art. 12.6 (2026-08-15).

The replay therefore checks the Qualification ranking with the 2024 key and reports what F-07 would change, and checks F-14 on constructed data.

### Qualification (UC-06)

| Check | Result | Source |
|---|---|---|
| F-03 on the printed halves: 70m-1 + 70m-2 equals the score | 64 of 64 archers | Computed |
| Ranking by (T, 10s including Xs, Xs) | Reproduces the official places 1 to 64 | Computed |
| Ranking by F-07 (T, Xs, 10s) | 24 archers change place, within 11 groups of equal scores. LEE Wooseok (681, 35 10s, 19 Xs) goes from 5th to 3rd, ahead of UNRUH and BOMMADEVARA (681, 39 10s). | Computed |

The Results Book prints only half totals and counts, not arrow values, so F-04 cannot be checked. The bracket is seeded from this ranking, so F-07 would also change the first-round pairings. A replay of Paris needs the 2024 tie order, but the tie order is fixed by the current Book 3 and is not configured ([SRS §2.4](02-software-requirements.md#24-assumptions-and-limitations)).

### Gold medal match 176: KIM Woojin (KOR) v ELLISON Brady (USA)

| Step | Use case and messages | State and values | Source |
|---|---|---|---|
| 1 | [UC-03](#uc-03-prepare-scorecards): 20 `createCards` issues the two cards, then 25 `markReady` moves match 176 to Ready. | Cards NotEntered; MatchControl Ready. Kim on target 1 (seed 1), Ellison on target 2 (seed 7). Line Judge BROWN Hannah, Target Judge KARLE Friedrich. | Targets, seeds and judges: Results Book. States: Inferred. |
| 2 | UC-04: 12 `saveDraft`, 14 `storeDraft`, once per set | Cards Draft; MatchControl Ready. Kim 27, 28, 27, 29, 30. Ellison 29, 24, 29, 27, 30. | Set totals: Results Book. Entry: Inferred. |
| 3 | UC-11: 8 `cardChanged`, 15 `build`, 16 `push` | After each set: 0–2, 2–2, 2–4, 4–4, 5–5. A match row has no place. | Points: Computed. Board: Inferred. |
| 4 | UC-04: 20 `submit` with both signatures | Cards Submitted; MatchControl Scoring | Inferred |
| 5 | UC-05: 18 `verify`, once per card | Cards Verified; MatchControl ReadyToFinalize | Inferred |
| 6 | UC-07: 14 `decide` (F-11) | 5–5, so a shoot-off is needed | Computed from the printed set points |
| 7 | UC-07: 17 `recordTieEnds`, 20 `compare` (F-13), 24–25 `finalize` | The broadcast showed Ellison's arrow as 9\* before the Judge's call; the Results Book has 10. Only the decided 10 is entered ([BR-15](02-software-requirements.md#33-business-rules)). Both arrows score 10; the Judge's closestRank puts Kim first. Final score 6–5, Kim wins. MatchControl Finalized. | Arrows, "Closest to the center" and 6–5: Results Book. 9\*: Broadcast. Judge's entry and states: Inferred. |
| 8 | UC-09: 6 `compile` (F-14), places 1–4 | 1 KIM Woojin, 2 ELLISON Brady, 3 LEE Wooseok (bronze match 175, 6–0), 4 UNRUH Florian | Results Book, pages 9 and 34 |

The rebroadcast is edited, so its times are positions in that file, not match clock times, and it is not an official source. Set 5 ends at 9:29, with the graphic showing 30–30 and 5–5. Kim's shoot-off arrow appears as 10, 55.8 mm, at 10:48. Ellison's appears as 9\*, 61.2 mm, at 11:00, then 60.7 mm from 11:02. The official replay on Olympics.com could not be opened, so these times are not checked against it.

The Results Book gives no distances in millimetres for the shoot-off, so F-13 uses only the Judge's order. The broadcast figures are not part of the record.

A one-off script also ran over every individual match in the book, 64 men's and 64 women's. In all 128, the arrow values add up to each set total, the set points follow F-11, and the regulation set points agree with the printed match score. In the 17 matches tied at 5–5, the printed extra point comes from the shoot-off. The repository test keeps only matches 173 to 176.

### Final ranking below the medals (F-14, Constructed)

Six of the eight losers of a 1/8 elimination round, which fill places 9–16:

| Entry | Regulation arrows | A | Shoot-off | Place |
|---|---|---|---|---|
| A | 9 arrows, 85 | 9.444 | none | 9 |
| B | 9 arrows, 85 | 9.444 | none | 9 |
| C | 15 arrows, 140 | 9.333 | lost, 9 | 11 |
| D | 15 arrows, 140 | 9.333 | lost, 8 | 12 |
| E | 15 arrows, 140 | 9.333 | none | 13 |
| F | no arrow (forfeit) | none | none | 14 |

Two more cases check that an entry that forfeited its shoot-off follows one that shot it, and that A is rounded to three decimals, halves up ([DD-15](04-architecture-design.md#2-design-decisions-and-transformations)).

## References

- [Software requirements: use cases and business rules](02-software-requirements.md).
- World Archery, Book 3: Target Archery, [version 2026-01-27](https://extranet.worldarchery.sport/documents/index.php/Rules/Rule_Book_versions/2026-01-27/EN-Book_3_-_2026-01-27_Version.pdf), Arts. 10–15, and [differences 2026-08-15](https://extranet.worldarchery.sport/documents/index.php/Rules/Rule_Book_versions/2026-08-15/EN/EN-Book_3_-_Differences_-_2026-08-15_Version.pdf) (Art. 12.6).
- Hassan Gomaa, [Software Modeling and Design: UML, Use Cases, Patterns, and Software Architectures](https://www.cambridge.org/core/books/software-modeling-and-design/DA17C2788FE8B1D60CFE0D9E3E2FF213), Cambridge University Press, 2011.
- Object Management Group, [Unified Modeling Language 2.5.1](https://www.omg.org/spec/UML/2.5.1/).
