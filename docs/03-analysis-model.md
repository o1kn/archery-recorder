# Analysis model

Use case traceability across documents: [00 · Use case traceability](00-brief-traceability.md#use-case-traceability).

## 1. Object structuring

Boundary objects take requests, control objects coordinate one use case, and entity objects hold persisted facts.

Candidate entity classes come from the nouns in the business requirements and the use case steps. Each noun was kept as a class, folded into another class as an attribute, or dropped.

| Noun | Result | Reason |
|---|---|---|
| Tournament, event, round | Classes | Each has its own settings and lifetime; one tournament holds many events, one event many rounds. |
| Athlete, Member Association | Classes | An athlete is identified by number and may enter several events; the association owns the code shown in results. |
| Entry, team | Entry | A team has no data of its own beyond its members, so one Entry holds one, two or three athletes ([DD-22](04-architecture-design.md#2-design-decisions-and-transformations)). |
| Match, bracket | Match | The committee supplies the bracket; ARS records the supplied matches and their outcomes, including byes and forfeits. |
| Scorecard, end, arrow | Classes | Each level carries its own status or value; a forfeited arrow keeps its recorded value but counts as M (F-02). |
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
| Live scoreboard, provisional place | LiveScoreboard (algorithm) | Rows are calculated from the current scorecards on each change and are never saved ([DD-24](04-architecture-design.md#2-design-decisions-and-transformations)). |

## 2. Static model

### Context and external boundaries

A1 (Results Manager), A2 (Scorer) and A3 (Judge) are the only external users who change records. A4 (Viewer) reads live scores and published results without an account; a venue screen is a browser used by A4, not a separate device. The Results Manager imports entry lists and exports published results. Athletes and Team Managers supply signed scorecards and written notices through the operators. No external system exchanges results with ARS.

![Software system context](../diagrams/analysis/context.png)

Figure 1. Software system context. [Open image](../diagrams/analysis/context.png).

Role-specific screens collect requests. EntryFileReader parses an uploaded list and ResultExportWriter prepares the requested file; neither decides what is official.

![External and boundary classes](../diagrams/analysis/external-boundary-classes.png)

Figure 2. External and boundary classes. [Open image](../diagrams/analysis/external-boundary-classes.png).

### Entity classes

![Connected entity class diagram](../diagrams/analysis/entity-classes.png)

Figure 3. Entity classes, attributes and relationships. [Open image](../diagrams/analysis/entity-classes.png).

Read each association name from source to target: the triangle points along the reading direction (▶ for right or down, ◀ for left or up). A filled diamond marks the owner in a composition. A slash marks a derived attribute.

| Class | Purpose | Key attributes |
|---|---|---|
| Tournament | Provides the heading and dates for the competition. | name, venue, startDate, endDate |
| Event | Groups entries and rounds for one competition category. | division, gender, ageClass, type, status, substitutionDeadline |
| Round | Specifies what the entrants shoot. | kind, stage, distanceM, endCount, arrowsPerEnd |
| MemberAssociation | Identifies the association that registers an athlete. | code, name |
| Athlete | Identifies a competitor on the roster. | athleteNo, name, gender |
| Entry | Registers one athlete, two Mixed Team members or three team members in an event. | entryNo, status, statusNote |
| Match | Identifies the contestants and, once resolved, the winner. | matchNo, status, outcome, byeNotice |
| Scorecard | Records one entry’s arrows for a round and, in match play, a match. | cardNo, targetButt, position, detail, cardPair, status, writtenTotal, written10s, writtenXs, written9s, athleteSigned, scorerSigned, /total, /tens, /xs, /nines |
| End | Groups regular or shoot-off arrows; a regular end in the set system earns set points. | endNo, kind, /endTotal, /setPoints |
| Arrow | Keeps the recorded value even if its score is lost. | seq, value, forfeited, closestRank |
| Correction | Records who approved a change to a verified arrow and why. | reason, oldValue, newValue, correctedAt |
| Ranking | Identifies a qualification or final ranking version, including whether it has been published and whether its cutoff ties are settled. | kind, status, version, publishedAt, /cutoffResolved |
| RankingEntry | Gives an entry’s placing and counted cards, or its reason for having no place. | rank, total, tens, xs, nines, status |
| User | Identifies an operator who can enter, verify or approve a change according to role. | name, role |

Audit history belongs to the design ([BR-00](02-software-requirements.md#33-business-rules), [NFR-08](02-software-requirements.md#35-non-functional-requirements)), so it has no entity here.

### Control hierarchy

The tree classifies every non-entity, non-boundary class from the interactions. Control classes split into coordinators, which run one use case, and state-dependent controls, which guard a lifecycle. Application-logic classes split into business logic, which checks rules, and algorithms, which calculate. None of the application-logic classes changes state.

![Control class hierarchy](../diagrams/analysis/control-classes.png)

Figure 4. Control class hierarchy. [Open image](../diagrams/analysis/control-classes.png).

### Algorithm specifications

Each «algorithm» class in Figure 4 returns a value without changing state; the calling class stores it or, for LiveScoreboard, sends it. Calculations during entry and verification can use draft values. Rankings and scored match outcomes use verified cards. In F-01 to F-14, a is an arrow, e an end, c a scorecard, #{…} a count, and r3(x) means x rounded to three decimal places.

**ScoreCalculator.calculate ([UC-04](02-software-requirements.md#uc-04-enter-scorecard), [UC-05](02-software-requirements.md#uc-05-verify-scorecard)).** Turns the recorded arrow values of one card into totals. An empty cell in a played end is not a value: the card is incomplete and has no total.

| No. | Formula or rule | Source |
|---|---|---|
| F-01 | v(a) = 0 for M; v(a) = n for n = 1…10; v(a) = 10 for X. | WA Book 3 Art. 12.2, 12.2.8; [BR-05](02-software-requirements.md#33-business-rules) |
| F-02 | For an arrow whose score is lost under Art. 13.3, retain its recorded value and mark it forfeited as initialled by the judge. Its credited value is M (zero), including for countback. | Art. 13.3; [BR-16](02-software-requirements.md#33-business-rules) |
| F-03 | E(e) = sum of the credited values in e. T(c) = sum of E(e) over played regular ends. Keep shoot-off ends separate: they decide a tie but do not add to the qualification or regular match total. | Art. 12.1.2, 12.5.2 |
| F-04 | Among credited regular arrows, X(c) counts X, Ten(c) counts 10 and X, and Nine(c) counts 9. Compare with writtenXs, written10s and written9s as applicable to the distance. | Art. 12.4, 12.5.1 |

**ScoreCalculator.reconcile (UC-05).** Decides which figures become official when the two records of a card disagree. W is a total written on paper and signed; T is the total calculated by F-03.

| No. | Formula or rule | Source |
|---|---|---|
| F-05 | ElectronicAndPaper: take the paper value where arrow values differ, then recalculate T. Use the electronic total only if the paper card carries a writtenTotal. Register the calculated 10s and Xs (9s at short distances) only when the applicable counts are written on paper. A missing written count is not a recorded zero. | Art. 12.4.1; [BR-13](02-software-requirements.md#33-business-rules), [BR-14](02-software-requirements.md#33-business-rules) |
| F-06 | TwoPaper: take the lower value for each disputed arrow. If 10 and X differ, use 10 rather than crediting an inner 10. Recalculate T and take min(W₁, W₂, T), where W₁ and W₂ are the two written totals. Example: 57, 60 and 58 yield 57. A missing total requires review, not substitution of a calculated value. | Art. 12.4.1; [NFR-01](02-software-requirements.md#35-non-functional-requirements) |

**RankingCalculator.rank ([UC-06](02-software-requirements.md#uc-06-finalize-qualification-ranking)).** Builds a Qualification Ranking from verified scores ([BR-06](02-software-requirements.md#33-business-rules)). A RankingEntry for a withdrawn or disqualified entry or a short team carries its status, without rank or total.

| No. | Formula or rule | Source |
|---|---|---|
| F-07 | Sort descending by the key K: (T, X, Ten) at long distances; (T, Ten, Nine) at 18 m and 25 m. T is the reconciled total; the other fields are the credited counts for the shooting distance. | Art. 12.5.1; [BR-07](02-software-requirements.md#33-business-rules) |
| F-08 | Rank(c) = 1 + #{c′ : K(c′) > K(c)}. Entries with equal K share a rank (1, 2, 2, 4). | Art. 12.5.1 |
| F-09 | At an elimination cutoff N (including the top eight on the applicable 104- or 24-place chart), let b be the number with strictly higher totals and g the size of the equal-total group. If b < N < b + g, the g entries shoot off after the ranking is Official; do not use Xs, 10s or 9s. Store the deciding arrows in shoot-off ends and order the group with F-13. Scores and counts do not change. /cutoffResolved is true when no such group lacks a recorded order. | Art. 12.5.2, 12.5.2.1; [BR-07](02-software-requirements.md#33-business-rules) |

**SeedCalculator.seed (UC-06).** Gives each team its qualification score from its members' individual results.

| No. | Formula or rule | Source |
|---|---|---|
| F-10 | Team: sum the three highest official totals of eligible athletes of the same Member Association, division and gender. Mixed Team: use the highest eligible man and woman of the same Member Association and division. Sum the applicable counts from those same cards and link the cards to the RankingEntry. Insufficient eligible members gives ShortTeam and no seed; otherwise apply F-07 to F-09. | Art. 11.4.5; [BR-03](02-software-requirements.md#33-business-rules), [BR-04](02-software-requirements.md#33-business-rules) |

**MatchScoringPolicy.decide ([UC-07](02-software-requirements.md#uc-07-finalize-match-result)).** Proposes a scored outcome from two verified cards. The Book 3 format for the event determines set points or cumulative score. A forfeit or bye records the outcome and winner without inventing arrow values. A tie goes to ShootOffComparator.

| No. | Formula or rule | Source |
|---|---|---|
| F-11 | Set system: for each set s, with end totals E_A(s) and E_B(s), set points p_A(s) = 2 if E_A(s) > E_B(s), 1 if equal, 0 otherwise (and the same for B). SP_A = Σ p_A(s). The first side to reach 6 (individual) or 5 (team, mixed team) wins; the remaining sets are not shot. At 5–5 after five sets, or 4–4 after four team sets, a shoot-off decides (F-13). | Art. 12.1.4.1, 12.1.4.2; [BR-17](02-software-requirements.md#33-business-rules) |
| F-12 | Cumulative: T_A = Σ E_A(e) over 5 ends (individual) or 4 ends (team, mixed team). The higher total wins; equal totals go to a shoot-off (F-13). | Art. 12.1.4.3, 12.1.4.4; [BR-17](02-software-requirements.md#33-business-rules) |

**ShootOffComparator.compare (UC-06, UC-07).** Orders two or more tied sides from their shoot-off ends. RankingControl uses it for a cutoff tie and MatchControl for a match tie, so both apply one rule.

| No. | Formula or rule | Source |
|---|---|---|
| F-13 | Record an End of kind ShootOff for each side that shot; a side absent at the announcement is recorded as a forfeit with no end. A cutoff shoot-off end belongs to the tied RankingEntry, a match shoot-off end to the match card. An individual shoots one arrow; a team shoots one arrow per member and compares the sum. Order the sides by score. Within equal scores, order by the judge's closestRank: for an individual its one arrow; for a team its arrows nearest the centre in turn. Sides still equal, including equal distance or misses by all, shoot again; only they continue. A forfeiting side is placed last. For a match the first side wins. | Art. 12.5.2.2 to 12.5.2.4; [BR-18](02-software-requirements.md#33-business-rules) |

**FinalRankingCalculator.compile ([UC-09](02-software-requirements.md#uc-09-publish-official-results)).** Builds the Final Ranking for one event from the Official Qualification ranking, with its cutoff resolved, and the finalized matches. It runs at preview. On confirmation, UC-09 rechecks the sources and saves the previewed rows as an Official Final version, so a Final version is saved only when it is published.

| No. | Formula or rule | Source |
|---|---|---|
| F-14 | Places 1–4 come from the medal matches. Group the other match-play entries by the stage in which they lost; later stages rank higher. Within a group, compare the one-arrow averages from the losing match: A = r3(sum of credited regulation arrow scores ÷ number of regulation arrows shot); shoot-off arrows are excluded. Among entries with equal A, those that lost in a shoot-off rank higher, ordered by S = sum of credited shoot-off arrow scores ÷ number of shoot-off arrows shot, not rounded. An entry that forfeited the shoot-off without shooting has no S and follows those with one. Entries still equal share a place. An entry without any scored arrow in that match, such as a forfeit before shooting, has no average and follows the entries with one. Non-qualifiers follow in qualification order. Disqualified entries have no place. | Art. 12.6 (2026-08-15), 13.1, 13.5; [BR-20](02-software-requirements.md#33-business-rules) |

**ImpactAnalyzer.analyze ([UC-08](02-software-requirements.md#uc-08-correct-verified-score)).** Preview which RankingEntry records count the corrected card. Recompute candidate team totals for the same Member Association, division and applicable gender so a change to a previously uncounted card can also change the seed. Report published Final versions that used the changed qualification positions or match arrows; they stay unchanged, and the next publication compiles a new version. Flag affected finalized matches for review without replacing their outcomes. On approval, start a new Provisional version for each affected Official Qualification Ranking; its published predecessor remains available unchanged.

**LiveScoreboard.build ([UC-11](02-software-requirements.md#uc-11-view-live-scores)).** Builds the scoreboard rows of one round from the latest saved values and statuses of its cards, under [BR-21](02-software-requirements.md#33-business-rules). In the Qualification Round each card's total and counts come from F-03 and F-04 over the arrows saved so far, and rows are ordered by the F-07 key; equal keys share a provisional place. In a Match Play round each match row shows the set points of F-11 or the running total of F-12. Nothing is stored.

## 3. Dynamic model

The two views use the same message numbers. Messages are numbered with integers in time order. Gomaa adds a letter per scenario (A1, B1); each diagram here covers one use case and shows its alternatives as guarded operands, so the letter is not needed. Read the numbers in ascending order, skipping any operand whose guard is false. A loop repeats its numbered messages. For [UC-04](02-software-requirements.md#uc-04-enter-scorecard) and [UC-05](02-software-requirements.md#uc-05-verify-scorecard), each `ref` frame names the detail page to read next.

A message between two software objects is written as an operation with its arguments and, where useful, its result, for example `submit(card, values, expectedVersion)` or `decide(cardA, cardB): Outcome`. The names match the operations of the design classes in the [architecture and detailed design](04-architecture-design.md#5-detailed-class-specifications). Messages from an actor describe what the user does.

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

### UC-01 Configure event

The Results Manager configures an event and its rounds, including, for a Team or Mixed Team event, the substitution deadline from the approved schedule. The coordinator asks the Tournament whether the category already has an event, and RuleValidator checks division, gender, age class, event type, distance, ends and arrows per end before the coordinator saves them as a Draft event. Missing settings, a duplicate event or an unsupported combination saves nothing. The Results Manager may revise the Draft: the coordinator asks the Tournament again for another event with the revised category, excluding the Draft itself, and RuleValidator validates the settings again. When the Results Manager confirms the Draft, RuleValidator checks that a Team or Mixed Team event has its substitution deadline, and only then does the coordinator open the event.

![UC-01 sequence: Configure event](../diagrams/analysis/sequence/UC-01-configure-event.png)

Figure 5. [UC-01](02-software-requirements.md#uc-01-configure-event) sequence: Configure event. [Open image](../diagrams/analysis/sequence/UC-01-configure-event.png).

![UC-01 communication: Configure event](../diagrams/analysis/communication/UC-01-configure-event.png)

Figure 6. UC-01 communication: Configure event. [Open image](../diagrams/analysis/communication/UC-01-configure-event.png).

### UC-02 Record entries

The coordinator reads the registered Member Associations and the athletes' existing entries and age classes, and EntryValidator checks identities, Member Association, duplicates, team eligibility and that each athlete keeps one age class before the Results Manager accepts the entries, and checks them again when they are saved, so a preview that has become stale saves nothing. In the Substitution flow, the Results Manager names the team, the outgoing member and the replacement and records when the Team Manager’s written notice was received. The coordinator takes the event lock, which card creation also takes, and reads the deadline and the team's cards under it. The validator checks that the outgoing athlete is a member and that the team still meets BR-03 after the swap. Before the team’s first match-play card exists, the validator permits a replacement who shot the Qualification Round for the same Member Association and division, if the notice arrived by the substitution deadline read from the Event (Art. 11.4.5). An accepted substitution returns a receipt; a refused one leaves the members unchanged. The qualification scores used for seeding do not change.

![UC-02 sequence: Record entries](../diagrams/analysis/sequence/UC-02-record-entries.png)

Figure 7. [UC-02](02-software-requirements.md#uc-02-record-entries) sequence: Record entries. [Open image](../diagrams/analysis/sequence/UC-02-record-entries.png).

![UC-02 communication: Record entries](../diagrams/analysis/communication/UC-02-record-entries.png)

Figure 8. UC-02 communication: Record entries. [Open image](../diagrams/analysis/communication/UC-02-record-entries.png).

### UC-03 Prepare scorecards

For a match-play round, the Results Manager first records the committee's supplied pairings; MatchControl creates each as a Paired match. The Results Manager then assigns a target butt, position, detail and scorer to each entry; under the event lock, AssignmentValidator compares them with the placements already issued in the round and checks that each position belongs to its detail (A and B in AB, C and D in CD), and ScorecardControl issues each numbered card as NotEntered. Qualification cards name an entry and round; match cards also name the match, and MatchControl moves a match with both cards to Ready. A recorded bye carries the reference of the committee's bye notice and advances the sole entry without a card through MatchControl; AssignmentValidator rejects a bye without that notice, because a pairing with one entry is otherwise incomplete. Every outcome, including a refusal, is returned to the screen.

![UC-03 sequence: Prepare scorecards](../diagrams/analysis/sequence/UC-03-prepare-scorecards.png)

Figure 9. [UC-03](02-software-requirements.md#uc-03-prepare-scorecards) sequence: Prepare scorecards. [Open image](../diagrams/analysis/sequence/UC-03-prepare-scorecards.png).

![UC-03 communication: Prepare scorecards](../diagrams/analysis/communication/UC-03-prepare-scorecards.png)

Figure 10. UC-03 communication: Prepare scorecards. [Open image](../diagrams/analysis/communication/UC-03-prepare-scorecards.png).

### UC-04 Enter scorecard

The Scorer enters arrow values for each played end, marks any judge-initialled forfeited arrow, and transcribes the written total and applicable 10s, Xs or 9s. A draft can be incomplete. Submission requires all played ends and both signatures; missing written figures are flagged for the judge.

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

The Judge must be independent of the Scorer. The Judge compares the two records under F-05 or F-06 and verifies, returns or holds the card. Before verification, a judge-decided arrow value is re-entered as decided. After verification, the value may change only through [UC-08](02-software-requirements.md#uc-08-correct-verified-score).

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

### UC-06 Finalize Qualification Ranking

The Judge records withdrawals or disqualifications, checks the required verified cards, computes the Qualification Ranking and makes it Official. Scores are then fixed. If equal totals cross the cutoff, the Judge records the shoot-off and ShootOffComparator orders the tied entries. The ranking cannot be published until that order is recorded.

![UC-06 sequence: Finalize Qualification Ranking](../diagrams/analysis/sequence/UC-06-finalize-qualification-ranking.png)

Figure 23. [UC-06](02-software-requirements.md#uc-06-finalize-qualification-ranking) sequence: Finalize Qualification Ranking. [Open image](../diagrams/analysis/sequence/UC-06-finalize-qualification-ranking.png).

![UC-06 communication: Finalize Qualification Ranking](../diagrams/analysis/communication/UC-06-finalize-qualification-ranking.png)

Figure 24. UC-06 communication: Finalize Qualification Ranking. [Open image](../diagrams/analysis/communication/UC-06-finalize-qualification-ranking.png).

### UC-07 Finalize match result

The Judge can declare a forfeit in Ready or Scoring. For a scored result, MatchControl requires ReadyToFinalize and two verified cards. If the scores tie, ShootOffComparator uses the shoot-off evidence, including any absence at the announcement. A Bye only displays the advancing entry. No other state permits a result.

![UC-07 sequence: Finalize match result](../diagrams/analysis/sequence/UC-07-finalize-match-result.png)

Figure 25. [UC-07](02-software-requirements.md#uc-07-finalize-match-result) sequence: Finalize match result. [Open image](../diagrams/analysis/sequence/UC-07-finalize-match-result.png).

![UC-07 communication: Finalize match result](../diagrams/analysis/communication/UC-07-finalize-match-result.png)

Figure 26. UC-07 communication: Finalize match result. [Open image](../diagrams/analysis/communication/UC-07-finalize-match-result.png).

### UC-08 Correct Verified Score

The Judge proposes a replacement arrow value and reason, then reviews the affected cards, rankings, team seeds and finalized matches. Cancellation changes nothing. Approval records the Correction, keeps both values and starts a new Provisional version of each affected Official Qualification Ranking. Published Final versions remain as published and are reported as outdated. Finalized matches are flagged for review; their results stand and the flag blocks nothing.

![UC-08 sequence: Correct Verified Score](../diagrams/analysis/sequence/UC-08-correct-verified-score.png)

Figure 27. [UC-08](02-software-requirements.md#uc-08-correct-verified-score) sequence: Correct Verified Score. [Open image](../diagrams/analysis/sequence/UC-08-correct-verified-score.png).

![UC-08 communication: Correct Verified Score](../diagrams/analysis/communication/UC-08-correct-verified-score.png)

Figure 28. UC-08 communication: Correct Verified Score. [Open image](../diagrams/analysis/communication/UC-08-correct-verified-score.png).

### UC-09 Publish official results

The Results Manager previews the rows, the basis for each place and any match flagged for review. Qualification must be Official with its cutoff resolved. Final also requires finalized contests and recorded byes (F-14). Under the event lock the server rechecks source versions and publication state, rejecting stale or repeated confirmations. It freezes the reviewed snapshot and publication time on the existing Qualification version or the next Official Final version. Earlier versions remain unchanged.

![UC-09 sequence: Publish official results](../diagrams/analysis/sequence/UC-09-publish-official-results.png)

Figure 29. [UC-09](02-software-requirements.md#uc-09-publish-official-results) sequence: Publish official results. [Open image](../diagrams/analysis/sequence/UC-09-publish-official-results.png).

![UC-09 communication: Publish official results](../diagrams/analysis/communication/UC-09-publish-official-results.png)

Figure 30. UC-09 communication: Publish official results. [Open image](../diagrams/analysis/communication/UC-09-publish-official-results.png).

### UC-10 Look up published results

The Results Manager and Viewer select an event, ranking kind and published version. Both see the saved rows and placing basis, even after a correction changes a later version. The Viewer stops at message 9. Only the Results Manager may request a PDF or CSV of that version.

![UC-10 sequence: Look up published results](../diagrams/analysis/sequence/UC-10-look-up-published-results.png)

Figure 31. [UC-10](02-software-requirements.md#uc-10-look-up-published-results) sequence: Look up published results. [Open image](../diagrams/analysis/sequence/UC-10-look-up-published-results.png).

![UC-10 communication: Look up published results](../diagrams/analysis/communication/UC-10-look-up-published-results.png)

Figure 32. UC-10 communication: Look up published results. [Open image](../diagrams/analysis/communication/UC-10-look-up-published-results.png).

### UC-11 View live scores

The Viewer opens the scoreboard of a round. LiveScoreCoordinator reads the latest saved values and statuses of the round's cards, and LiveScoreboard builds the rows under BR-21. After that, the coordinator does not wait for the Viewer: every committed change to a card of the round reaches it as an asynchronous `cardChanged` signal from ScorecardControl, or from CorrectionCoordinator after a UC-08 correction. The coordinator reads the round again and rebuilds its rows, because one changed total can move other entries' places, then pushes the rows that differ. The signal is sent after commit, so a rolled-back write never appears.

![UC-11 sequence: View live scores](../diagrams/analysis/sequence/UC-11-view-live-scores.png)

Figure 33. [UC-11](02-software-requirements.md#uc-11-view-live-scores) sequence: View live scores. [Open image](../diagrams/analysis/sequence/UC-11-view-live-scores.png).

![UC-11 communication: View live scores](../diagrams/analysis/communication/UC-11-view-live-scores.png)

Figure 34. UC-11 communication: View live scores. [Open image](../diagrams/analysis/communication/UC-11-view-live-scores.png).

## 4. State-dependent control

A failed guard leaves the state unchanged. The Message column identifies the use case and the numbered message in the communication diagrams in [section 3](#3-dynamic-model). The sequence diagrams use the same numbers.

### ScorecardControl

![ScorecardControl lifecycle](../diagrams/analysis/state/scorecard.png)

Figure 35. ScorecardControl lifecycle. [Open image](../diagrams/analysis/state/scorecard.png).

| From | Trigger and guard | Destination and effect | Message |
|---|---|---|---|
| Initial | [UC-03](02-software-requirements.md#uc-03-prepare-scorecards) accepts a valid assignment | NotEntered; create a numbered blank. | UC-03: 24 |
| NotEntered or Draft | Assigned Scorer saves partial values | Draft; keep entered values. | UC-04: 13 |
| Returned | Assigned Scorer saves partial values | Returned; keep the reason visible until resubmission. | UC-04: 13 |
| NotEntered, Draft or Returned | Scorer submits all played ends with both signatures | Submitted; retain the recorded evidence. | UC-04: 17 |
| Submitted | Judge re-enters a decided arrow value before verification | Submitted; recalculate totals and reconcile again. | UC-05: 9 |
| Submitted | Independent Judge reconciles both records and accepts | Verified; link the verifier and lock the card against ordinary edits. | UC-05: 16 |
| Submitted | Judge requests a change or pauses verification | Returned or OnHold; record the reason. | UC-05: 19, 22 |
| OnHold | Judge releases the hold | Submitted; resume review. | UC-05: 25 |
| Verified | Judge approves a Correction in [UC-08](02-software-requirements.md#uc-08-correct-verified-score) | Verified; retain old and new values and apply the reviewed impact. | UC-08: 12 |

### MatchControl

![MatchControl lifecycle](../diagrams/analysis/state/match.png)

Figure 36. MatchControl lifecycle. [Open image](../diagrams/analysis/state/match.png).

| From | Trigger and guard | Destination and effect | Message |
|---|---|---|---|
| Initial | Results Manager records a supplied pairing | Paired; the match exists without cards. | UC-03: 9 |
| Paired | Results Manager records a bye | Bye; record outcome Bye and the advancing entry, without issuing cards. | UC-03: 16 |
| Paired | Two eligible entries are assigned cards | Ready; issue both numbered cards. | UC-03: 26 |
| Ready | First card submitted | Scoring. | UC-04: 17 |
| Scoring | Both cards verified | ReadyToFinalize; compare their scores. | UC-05: 16 |
| Ready or Scoring | Judge records a forfeit | ReadyToFinalize; identify the winning entry without requiring two verified cards. | UC-07: 5–6 |
| ReadyToFinalize | Regular scores tie | ReadyToFinalize; repeat tied shoot-offs. Absence at the announcement counts as a forfeit under F-13, without an invented end. | UC-07: 11–16 |
| ReadyToFinalize | Judge confirms the resolved outcome | Finalized; record outcome and winner. | UC-07: 7 (forfeit), 18–20 |
| Finalized | Judge approves a correction affecting this match | Finalized; flag it for review without changing its result. | UC-08: 14 |

### RankingControl

![RankingControl lifecycle](../diagrams/analysis/state/ranking.png)

Figure 37. RankingControl lifecycle. [Open image](../diagrams/analysis/state/ranking.png).

| From | Trigger and guard | Destination and effect | Message |
|---|---|---|---|
| Open | Required evidence missing | Open; list missing verified cards or unresolved entry statuses. No Ranking exists yet. | UC-06: 8 |
| Open | Required evidence available | Provisional; compute the first Ranking and its RankingEntry records. | UC-06: 11 |
| Provisional | Judge confirms but the inputs changed after computation | Provisional; confirmation is refused and A3 recomputes the ranking. | UC-06: 24 |
| Provisional | Judge confirms the ranking and its inputs are current | Official; scores and counts are fixed. | UC-06: 16 |
| Official | Judge records a cutoff shoot-off [tie pending; not published] | Official; order the tied entries with F-13 without changing scores. | UC-06: 17–23 |
| Official | Results Manager publishes this version [unpublished; cutoff resolved; inputs current] | Official; set publishedAt. | UC-09: 15 |
| Official | Judge approves a correction that affects this ranking | Provisional for the next version; preserve the prior Official version and its publication time. | UC-08: 13 |

The lifecycle applies to Qualification rankings. A Final ranking is compiled from Official sources and saved as Official when it is published ([UC-09](02-software-requirements.md#uc-09-publish-official-results)), so it has no Provisional state.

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
| 1 | [UC-03](#uc-03-prepare-scorecards): `createCards` issues the two cards, then `markReady` moves match 176 to Ready. | Cards NotEntered; MatchControl Ready. Kim on target 1 (seed 1), Ellison on target 2 (seed 7). Line Judge BROWN Hannah, Target Judge KARLE Friedrich. | Targets, seeds and judges: Results Book. States: Inferred. |
| 2 | UC-04: 12 `saveDraft(card, values, expectedVersion)`, once per set | Cards Draft; MatchControl Ready. Kim 27, 28, 27, 29, 30. Ellison 29, 24, 29, 27, 30. | Set totals: Results Book. Entry: Inferred. |
| 3 | UC-11: 6 `cardChanged(card, revision)`, 8 `build(cards)`, 9 `push(changedRows)` | After each set: 0–2, 2–2, 2–4, 4–4, 5–5. A match row has no place. | Points: Computed. Board: Inferred. |
| 4 | UC-04: 15 `submit(card, values, expectedVersion)` with both signatures | Cards Submitted; MatchControl Scoring | Inferred |
| 5 | UC-05: 15 `verify(card, expectedVersion)`, once per card | Cards Verified; MatchControl ReadyToFinalize | Inferred |
| 6 | UC-07: 9 `decide(cardA, cardB)` (F-11) | 5–5, so a shoot-off is needed | Computed from the printed set points |
| 7 | UC-07: 12 `recordTieEnds(match, sides)`, 15 `compare(sides)` (F-13), 19 `finalize(match)` | The broadcast showed Ellison's arrow as 9\* before the Judge's call; the Results Book has 10. Only the decided 10 is entered ([BR-15](02-software-requirements.md#33-business-rules)). Both arrows score 10; the Judge's closestRank puts Kim first. Final score 6–5, Kim wins. MatchControl Finalized. | Arrows, "Closest to the center" and 6–5: Results Book. 9\*: Broadcast. Judge's entry and states: Inferred. |
| 8 | UC-09: 6 `compile(qualification, matches)` (F-14), places 1–4 | 1 KIM Woojin, 2 ELLISON Brady, 3 LEE Wooseok (bronze match 175, 6–0), 4 UNRUH Florian | Results Book, pages 9 and 34 |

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
