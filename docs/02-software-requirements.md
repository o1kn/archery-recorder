# Archery Recorder: Software Requirements Specification

Use case traceability across documents: [00 · Use case traceability](00-brief-traceability.md#use-case-traceability).

## 1. Introduction

### 1.1 Purpose and scope

The results office records scores for about 100 athletes. Only officials make field rulings. ARS records their final arrow values and outcomes, reconciles signed scorecards, calculates rankings and publishes official results.

### 1.2 Definitions and acronyms

| Term | Meaning |
|---|---|
| WA / division / age class | World Archery. The division identifies Recurve, Compound or Barebow. The age class (Open, U21, U18, U15 or 50+) follows WA Book 2 Art. 4.2. |
| WA Book 2 / Book 3 | World Archery Rulebook: Book 2 Organisation of Events, Book 3 Target Archery (versions in References). |
| Member Association / Team Manager | The association registers athletes. Its Team Manager supplies written notice of a substitution. |
| Qualification Round / Match Play Round | Qualification determines rank and seeding. Match play comprises the Elimination Round and Finals Round. |
| Target butt / position / detail | The butt holds the target face. A–D identifies an athlete's position; AB and CD are details that shoot in turn. |
| End / set | A group of arrows scored together. In the set system an end is a set and earns set points. |
| M / X | A miss scores zero; an inner ten scores ten and counts as an X. A blank is neither. |
| Electronic and paper scorecard / two paper scorecards | The two independently kept records reconciled for one entry in a round or match. |
| Written total and counts | The signed paper total and number of 10s and Xs (or 9s), distinguished from the calculated figures. |
| Forfeited arrow | An arrow whose recorded value is retained but counts as M under Article 13.3; the judge initials the change on paper. |
| Seed / cutoff | A seed is the Qualification standing used for pairing. The approved match chart sets the cutoff for admission to the Match Play Round or, where applicable, the top eight. Equal totals across the cutoff require a shoot-off. |
| Shoot-off | Additional arrows used to break a tie between two or more sides. If scores remain equal, the arrow closest to the centre is compared under Book 3. |
| Forfeit / bye | A judge-declared forfeited match / advancement without an opponent. Neither requires invented scores. |
| Withdrawn / disqualified | Entry statuses; neither is a score of zero. |
| Correction | A judge-approved change to an arrow on a verified scorecard. |
| Official results / published results | The Judge's confirmation makes a Qualification ranking Official. Release requires a resolved cutoff order. ARS compiles a Final ranking from Official sources but saves it only at publication. Each published ranking is an Official version with a publication time. |
| One-arrow average | Score per regulation arrow in the losing match, rounded to three decimal places for final ranking. A shoot-off average uses the shoot-off arrows of that match only. |
| PDF / CSV | Portable Document Format / comma-separated values. |

## 2. Overall description

### 2.1 Product perspective

Three operator roles and read-only viewers share one browser application. The server enforces access controls and Book 3 scoring rules. The database holds authoritative records. The Judge makes Qualification rankings Official; the Results Manager publishes them separately. ARS derives Final rankings from Official sources and saves them at publication without further approval.

### 2.2 User classes and permissions

| Actor | Permitted work | Restriction |
|---|---|---|
| A1 Results Manager | Configure events, record entries and substitutions, issue and reassign cards, publish and retrieve results. | Cannot enter, verify or correct scores. |
| A2 Scorer | Enter, save or submit assigned cards. | Cannot verify a card, publish results or download result files. |
| A3 Judge | Verify cards, finalize Qualification rankings and matches, approve corrections. | Cannot verify a card they entered or publish results. |
| A4 Viewer | Follow the live scores of a round; view published ranking versions. | No account. Reads only; cannot download files or see an unpublished ranking. |

Operators sign in individually. The server checks each request against the operator's role and, for Scorers, the card assignment. A4 has anonymous read-only access ([BR-22](#33-business-rules)). Athletes, the Team Manager and the director of shooting supply evidence without operator accounts. They follow scores as A4.

#### Tournament roles and ARS actors

| Role or group | ARS actor | Reason |
|---|---|---|
| Organizers | A1 Results Manager | The organizers' results office keeps entries and publishes results lists. |
| Judges | A3 Judge | Judges rule on arrow values and signed cards. |
| Individual archers, team squads | A4 Viewer | Athletes call arrow values and sign the paper cards; a Scorer types what they sign. In ARS they only read scores. |
| Scorers | A2 Scorer | Each target needs a scorer; scorers who are not athletes work under officials appointed by the organizers (Book 2 Art. 3.13). |
| Team Manager | A4 Viewer when following scores | Submits substitution notices on paper ([BR-08](#33-business-rules)); A1 records them. |
| Director of shooting, Technical Delegate, coaches | A4 Viewer when following scores | They control shooting, supervise the event or advise athletes; none records or approves a score in ARS. |
| Spectators, media, venue screen | A4 Viewer | They follow the scoreboard. A venue screen is a browser showing the same scoreboard. |

### 2.3 Operating environment and constraints

Reads and saves require a server connection. Paper blank numbers identify electronic cards. The server timestamps transactions; the committee controls download distribution and retention.

### 2.4 Assumptions and limitations

- The committee supplies the programme, pairings and official byes. ARS does not schedule shooting.
- Book 3 fixes scoring methods, set thresholds and tie order by event and distance. Operators cannot override them.
- The Judge checks signed originals and supplies final values, forfeits and closest-to-centre order. Transcription cannot prove independent recordkeeping.
- Correction flags alert the Judge and Results Manager to review finalized matches without reopening them, reversing outcomes or blocking later steps.
- Operators have accounts before the tournament. Each account holds one role at a time. One judges' panel covers all events without event-specific access limits.
- ARS records each athlete's committee-approved age class without checking birth dates.
- Supplied pairings reflect the disk toss for equal entries (Art. 12.5.1). ARS retains the shared rank without recording the toss.

## 3. Specific requirements

### 3.1 Use case diagram and owners

![Four actors and eleven Archery Recorder use cases](../diagrams/requirements/use-case.png)

Figure 1. Actor participation in Archery Recorder. [Open image](../diagrams/requirements/use-case.png)

Only primary actors initiate interactions. Arrows point from each actor to the use case.

Owner identifies the team member [assigned to review the use case](00-brief-traceability.md#use-case-ownership). The actor's role determines system permissions.

The diagram uses neither «include» nor «extend». Substitution is an alternative flow in UC-02 because the same actor checks the revised entry. UC-06 and UC-07 record shoot-offs on different records in different states. They share the ShootOffComparator class (DD-11).

| ID | Use case | Actor | Owner |
|---|---|---|---|
| UC-01 | Configure Event | A1 | Khắc Trung |
| UC-02 | Record Entries | A1 | Khắc Trung |
| UC-03 | Prepare Scorecards | A1 | Khắc Trung |
| UC-04 | Enter Scorecard | A2 | Văn Hiến |
| UC-05 | Verify Scorecard | A3 | Văn Hiến |
| UC-06 | Finalize Qualification Ranking | A3 | Quân |
| UC-07 | Finalize Match Result | A3 | Đình Phong |
| UC-08 | Correct Verified Score | A3 | Đình Phong |
| UC-09 | Publish Official Results | A1 | Tuấn Anh |
| UC-10 | Look Up Published Results | A1, A4 | Tuấn Anh |
| UC-11 | View Live Scores | A4 | Quân |

### 3.2 Use case specifications

A1, A2 and A3 sign in. Scorers use only assigned cards. A4 has read-only access ([BR-22](#33-business-rules)). Every write requires BR-00 and BR-12. Rejections preserve official records.

#### UC-01 Configure Event

| Field | Specification |
|---|---|
| **Owner** | Khắc Trung |
| **Primary actor** | A1 Results Manager |
| **Secondary actors** | None |
| **Description** | A1 configures a tournament event and its rounds. |
| **Trigger** | The committee approves the programme. |
| **Preconditions** | The tournament and approved programme are available. |
| **Postconditions** | The event is Open with validated round settings. |
| **Normal flow** | 1. A1 selects the tournament and enters division, gender, age class and event type. For Team or Mixed Team events, A1 enters the Article 11.4.5 substitution deadline from the committee's approved schedule.<br>2. A1 specifies each round's kind, distance, number of ends and arrows per end, plus the stage for match play.<br>3. ARS checks the combination against Book 3 and saves the event as Draft.<br>4. A1 confirms the Draft. ARS checks for the required Team or Mixed Team substitution deadline before opening the event. |
| **Alternative flows** | A1 may revise a Draft before opening it. ARS revalidates the settings and checks the revised category against all other events in the tournament. |
| **Exceptions** | Missing settings, a duplicate event or an unsupported combination block saving. A Team or Mixed Team event without a substitution deadline stays Draft. |
| **Priority** | High |
| **Business rules** | BR-00, BR-01, BR-10, BR-12, BR-17. |

#### UC-02 Record Entries

| Field | Specification |
|---|---|
| **Owner** | Khắc Trung |
| **Primary actor** | A1 Results Manager |
| **Secondary actors** | None |
| **Description** | A1 records approved athletes, their Member Associations and each event entry's members. |
| **Trigger** | An approved entry list or substitution notice arrives. |
| **Preconditions** | The event is Open. |
| **Postconditions** | Confirmed entries belong to the event; a valid substitution changes team membership, not the qualification seed. |
| **Normal flow** | 1. A1 selects the event, then enters rows or uploads the approved entry file.<br>2. ARS checks athlete numbers, Member Associations, event eligibility, duplicates and team composition. It enforces one age class per athlete per tournament and previews errors before saving.<br>3. A1 confirms valid entries and members. At save time, ARS repeats the checks before creating one entry per confirmed row or team. |
| **Alternative flows** | For a substitution at step 2, A1 identifies the team, outgoing member and replacement, then records when the Team Manager's written notice arrived. Receipt must be by the Article 11.4.5 deadline recorded in UC-01 from the committee's approved schedule. The outgoing athlete must be a current member. The replacement must have shot the Qualification Round for the same Member Association and division. The revised team must meet BR-03 and have no match-play scorecard. ARS holds the same event lock as UC-03 throughout validation and substitution to prevent intervening card issuance. |
| **Exceptions** | Correct or exclude invalid rows. If changed data fails validation at save time, ARS saves nothing. A1 reviews a fresh preview. A late notice, an ineligible replacement or an existing first match-play card blocks substitution and leaves the team unchanged. |
| **Priority** | High |
| **Business rules** | BR-00, BR-02, BR-03, BR-04, BR-08, BR-12. |

#### UC-03 Prepare Scorecards

| Field | Specification |
|---|---|
| **Owner** | Khắc Trung |
| **Primary actor** | A1 Results Manager |
| **Secondary actors** | None |
| **Description** | A1 issues numbered scorecards or changes the Scorer responsible for an unverified card. |
| **Trigger** | The committee supplies placements or pairings, or another Scorer takes over. |
| **Preconditions** | Event entries and the relevant round exist. |
| **Postconditions** | Each qualification athlete or contested match entry has one numbered card assigned to a Scorer. A bye has no card. Reassignment keeps the same card number, scores, state and recorded enterer. |
| **Normal flow** | 1. A1 selects the round and either individual qualification entries or entries for each match. For unrecorded match-play pairings, A1 first enters the committee's pairings. ARS checks that each names entries in this event before recording it as a Paired match.<br>2. A1 assigns the target butt, position, detail and Scorer. ARS checks for placement and assignment conflicts. Positions must match the detail: A and B shoot in AB, C and D in CD.<br>3. On confirmation, ARS creates NotEntered cards and matching numbered paper blanks. |
| **Alternative flows** | A1 records a bye with the committee's notice or match chart reference. The single entry advances without a card. Reopening a blank retrieves the same number.<br>To change the Scorer, A1 selects an issued card and a replacement. ARS locks the card, checks its state and revision and verifies the replacement's role. It changes the assignment, increments the revision and records the change. The former Scorer loses access. |
| **Exceptions** | A single entry without a bye notice is incomplete. Missing assignments, conflicting placements or a position outside its detail block creation. ARS refuses reassignment if the card is Verified, the revision is stale or the replacement is not a Scorer. The assignment stays unchanged. |
| **Priority** | High |
| **Business rules** | BR-00, BR-02, BR-12, BR-13, BR-19. |

#### UC-04 Enter Scorecard

| Field | Specification |
|---|---|
| **Owner** | Văn Hiến |
| **Primary actor** | A2 Scorer |
| **Secondary actors** | None |
| **Description** | A2 records final arrow values and signed paper figures on an assigned card. |
| **Trigger** | A numbered card is ready for entry or has been returned. |
| **Preconditions** | The card is assigned to A2 and is NotEntered, Draft or Returned. |
| **Postconditions** | Submission sets the card to Submitted for Judge review. Saving a draft does not submit it. |
| **Normal flow** | 1. A2 matches the card number, entry, round and target butt to the paper record.<br>2. A2 enters final values for each played end. For a forfeited arrow, A2 keeps the recorded value and marks the judge-initialled forfeiture. ARS counts it as M.<br>3. A2 identifies the card pair and transcribes the written total plus counts of 10s and Xs or 9s. A2 confirms both athlete and Scorer signatures.<br>4. A2 submits. The server checks assignment, card state, played ends, signatures and revision, then reports the committed state. |
| **Alternative flows** | A2 may save an incomplete draft. For two paper scorecards A2 compares the originals and transcribes the lower disputed values and lower written total. Missing paper figures stay blank for review. |
| **Exceptions** | A wrong or unassigned card is not entered. A blank in a played end or missing signature blocks submission. After a stale submission or lost reply, A2 reloads before retrying. |
| **Priority** | High |
| **Business rules** | BR-00, BR-05, BR-12, BR-13, BR-14, BR-15, BR-16. |

#### UC-05 Verify Scorecard

| Field | Specification |
|---|---|
| **Owner** | Văn Hiến |
| **Primary actor** | A3 Judge |
| **Secondary actors** | None |
| **Description** | A3 reconciles both records, then verifies, returns or holds the submitted card. |
| **Trigger** | A submitted card appears in the event worklist. |
| **Preconditions** | The card is Submitted. A3 did not enter it. |
| **Postconditions** | A verified card is locked and identifies its verifier. A Returned or OnHold card counts no score. |
| **Normal flow** | 1. A3 checks identity, signatures, final values, written figures and any initialled forfeitures against the originals.<br>2. For an electronic and paper pair, paper controls disputed values ([F-05](03-analysis-model.md#algorithm-specifications)). For two paper cards, use the lower disputed values and cap the total under [F-06](03-analysis-model.md#algorithm-specifications).<br>3. A3 verifies. Before locking the card, the server checks that A3 did not enter it and the reviewed revision is current. |
| **Alternative flows** | Before verification, A3 may re-enter a final value and review recalculated figures. A3 returns an incorrect card with a reason or holds it for evidence. An authorized Judge may release a held card to Submitted. |
| **Exceptions** | A missing written total blocks verification. Self-verification or a stale review is rejected. A verified value can change only through UC-08. |
| **Priority** | High |
| **Business rules** | BR-00, BR-06, BR-09, BR-12, BR-13, BR-14, BR-15, BR-16. |

#### UC-06 Finalize Qualification Ranking

| Field | Specification |
|---|---|
| **Owner** | Quân |
| **Primary actor** | A3 Judge |
| **Secondary actors** | None |
| **Description** | A3 reviews qualification ranks and team seeds, makes the ranking Official, then resolves cutoff ties by shoot-off. |
| **Trigger** | Qualification ends or a correction requires recalculation. |
| **Preconditions** | The Qualification Round of the event exists. |
| **Postconditions** | The unpublished Official Qualification ranking identifies ranked entries and counted cards. Recording all required shoot-offs resolves the cutoff order. |
| **Normal flow** | 1. A3 records withdrawals or disqualifications with an explanatory note as appropriate.<br>2. Each entry in scope needs verified qualification evidence or a recorded status explaining why it cannot rank. Once complete, ARS builds the Provisional ranking and eligible team seeds using [F-07](03-analysis-model.md#algorithm-specifications) to [F-10](03-analysis-model.md#algorithm-specifications). A3 checks totals, counts and contributors.<br>3. A3 confirms the ranking as Official, fixing scores and counts.<br>4. If equal totals cross the cutoff, A3 records shoot-off ends and closest ranks. [F-13](03-analysis-model.md#algorithm-specifications) orders tied entries without changing scores. |
| **Alternative flows** | Ordinary ties surviving countback share a rank. Withdrawn, disqualified and short-team rows show status instead of rank. A tied entry absent at the Official results announcement forfeits the shoot-off. After correction, A3 reviews a new Provisional version and resolves its cutoff order again. |
| **Exceptions** | An unverified required score blocks official status. A shoot-off cannot be recorded on a published version. Until the cutoff order is resolved, the ranking cannot be published or used for a Final ranking. |
| **Priority** | High |
| **Business rules** | BR-00, BR-01, BR-04, BR-06, BR-07, BR-12, BR-18, BR-20. |

#### UC-07 Finalize Match Result

| Field | Specification |
|---|---|
| **Owner** | Đình Phong |
| **Primary actor** | A3 Judge |
| **Secondary actors** | None |
| **Description** | A3 confirms the winner and the basis for the decision. |
| **Trigger** | The match ends or the Judge declares a forfeit. |
| **Preconditions** | A scored result requires ReadyToFinalize and two verified cards. A3 may declare a forfeit only in Ready or Scoring. A recorded Bye is read-only. |
| **Postconditions** | A finalized contested match identifies its winner and outcome. An official bye identifies the advancing entry without scores. |
| **Normal flow** | 1. A3 selects the match and reviews both verified cards.<br>2. ARS applies set points or cumulative scoring under [F-11](03-analysis-model.md#algorithm-specifications) to [F-12](03-analysis-model.md#algorithm-specifications). For ties, A3 records shoot-off ends and closest ranks. [F-13](03-analysis-model.md#algorithm-specifications) compares scores, then closeness, repeating as needed.<br>3. A3 confirms. ARS records the winner and outcome (score or shoot-off), then marks the match Finalized. |
| **Alternative flows** | A3 confirms a forfeit and winner without scoring unplayed ends. F-13 governs shoot-off absences. For a Bye, ARS shows the entry advanced in UC-03 without finalizing again. |
| **Exceptions** | Reject a result before both cards are issued or after finalization. An incomplete played end or unresolved tie blocks a scored result. |
| **Priority** | High |
| **Business rules** | BR-00, BR-01, BR-06, BR-10, BR-12, BR-17, BR-18, BR-19. |

#### UC-08 Correct Verified Score

| Field | Specification |
|---|---|
| **Owner** | Đình Phong |
| **Primary actor** | A3 Judge |
| **Secondary actors** | None |
| **Description** | A3 reviews the evidence and impact before approving a verified arrow correction. |
| **Trigger** | Official evidence identifies an incorrect verified value. |
| **Preconditions** | The scorecard is Verified. |
| **Postconditions** | Each approved arrow change has a Correction. Each affected Official Qualification ranking gets a new Provisional version. Published versions and finalized match outcomes stand. ARS reports any published Final ranking that used the changed values as outdated. The next publication compiles a new version. |
| **Normal flow** | 1. A3 selects one or more arrows, gives a reason and proposes replacement values.<br>2. ImpactAnalyzer previews affected rankings, seeds and finalized matches. It considers all eligible qualification contributors, including members entering or leaving the counted group.<br>3. A3 approves the preview. For each change, the server records old and new values, reason, approving Judge and time. It recalculates affected scores and flags affected finalized matches for review. Flags are informational only. |
| **Alternative flows** | A3 cancels before approval. No score, ranking version or review flag changes. |
| **Exceptions** | Invalid values or a changed source invalidate the proposal. A3 must review a fresh preview. |
| **Priority** | High |
| **Business rules** | BR-00, BR-04, BR-09, BR-11, BR-12. |

#### UC-09 Publish Official Results

| Field | Specification |
|---|---|
| **Owner** | Tuấn Anh |
| **Primary actor** | A1 Results Manager |
| **Secondary actors** | None |
| **Description** | A1 publishes an event's Official Qualification ranking or compiles and publishes its Final ranking. |
| **Trigger** | The committee requests publication or republication after a correction. |
| **Preconditions** | The Qualification ranking is Official and its cutoff order is resolved. For final results all contested matches are finalized and official byes recorded. |
| **Postconditions** | The published version preserves its rows, placing basis and publication time. Earlier versions remain available unchanged. |
| **Normal flow** | 1. A1 selects the event and ranking kind. For Final placings, ARS applies [F-14](03-analysis-model.md#algorithm-specifications) to the Official Qualification ranking and finalized matches.<br>2. ARS checks the sources. A1 previews the ranking, including status-only entries, the placing basis and any matches flagged for review.<br>3. A1 confirms. ARS rechecks the preview's sources and publication state. The Qualification version must remain unpublished or, for Final results, the latest Final version must be unchanged. ARS publishes the Qualification version or saves the Final rows as the next Official version. Publication and its timestamp commit together or nothing changes. PDF and CSV use that version's saved rows. |
| **Alternative flows** | After correction and renewed Official status, A1 publishes the next version. The version number increases once. Earlier versions stay unchanged. Cancelling the preview saves nothing. |
| **Exceptions** | A Provisional Qualification ranking, an unresolved cutoff tie, open matches in scope, a stale preview or a repeated confirmation of the same preview block publication. If delivery fails after publication, use UC-10 rather than publishing again. |
| **Priority** | High |
| **Business rules** | BR-00, BR-11, BR-12, BR-20. |

#### UC-10 Look Up Published Results

| Field | Specification |
|---|---|
| **Owner** | Tuấn Anh |
| **Primary actor** | A1 Results Manager or A4 Viewer |
| **Secondary actors** | None |
| **Description** | A1 or A4 retrieves a published ranking version without recalculation. Only A1 downloads files. |
| **Trigger** | An authorized recipient or a viewer requests published results. |
| **Preconditions** | The event exists. |
| **Postconditions** | Lookup and download leave all versions unchanged. |
| **Normal flow** | 1. The actor selects the event and ranking kind. The system lists published versions and their publication times.<br>2. The actor selects a version and reviews its saved rows, status-only entries and placing basis.<br>3. A1 downloads the same version as PDF or CSV. |
| **Alternative flows** | An older version remains retrievable after republication. A4 stops at step 2 and cannot download files. |
| **Exceptions** | If no publication matches the event and kind, show an empty list. Unknown and unpublished versions are unavailable. The server rejects downloads without an A1 session. |
| **Priority** | Medium |
| **Business rules** | BR-11, BR-12, BR-20, BR-22. |

#### UC-11 View Live Scores

| Field | Specification |
|---|---|
| **Owner** | Quân |
| **Primary actor** | A4 Viewer |
| **Secondary actors** | None |
| **Description** | A4 follows a round's running scores during entry. The board always reads Unofficial. Each row shows card verification status. |
| **Trigger** | A viewer, or the committee for a venue screen, opens the scoreboard. |
| **Preconditions** | The event and round exist and the round has issued scorecards. |
| **Postconditions** | No record changes. |
| **Normal flow** | 1. A4 selects the event and round.<br>2. ARS labels BR-21 rows Unofficial. Each Qualification Round card has one row: target and position, athlete name, Member Association code, running total, both BR-07 counts for the distance, card status and provisional place. Each Match Play match has one row showing both entries, set points or running score and card status.<br>3. ARS sends changed rows to every open scoreboard for the round after a card is saved, submitted, verified, returned, held, released, given a decided value or corrected.<br>4. A4 closes the scoreboard. |
| **Alternative flows** | If the connection drops at step 3, the scoreboard displays a reconnecting notice, replaces all rows with current data and resumes updates. |
| **Exceptions** | If no card of the round has a saved value, the system shows the entries with empty scores. |
| **Priority** | Medium |
| **Business rules** | BR-07, BR-21, BR-22. |

### 3.3 Business rules

| ID | Rule | Source |
|---|---|---|
| BR-00 | Each business write commits with its audit entry: operator, server time, target and change. Previews, cancellation and downloads do not alter business history. | Project audit policy; NFR-05 |
| BR-01 | Store division, gender, age class, event type and round settings. Book 3 determines the scoring method, thresholds and tie order. | Approved programme; WA Book 3; WA Book 2 Art. 4.2 |
| BR-02 | Identify athletes by number. An athlete may enter several events but only once per event, and all of an athlete's events in a tournament share one age class. | Approved entry list; WA Book 2 Art. 4.2 |
| BR-03 | A team has three eligible athletes of one Member Association, gender and division. A Mixed Team has one eligible man and one eligible woman of the same Member Association and division. Allow one association team per event. | Tournament entry conditions |
| BR-04 | For a team seed, sum the three highest eligible verified qualification scores from its Member Association. For a Mixed Team use the highest eligible man and woman. Identify counted cards; a short team has no seed. | Tournament seeding rules |
| BR-05 | Accept M, 1–10 or X. Require every arrow of a played end; a blank is not a miss and an unplayed set has no score. | WA Book 3; completeness policy |
| BR-06 | Only verified cards contribute to official scores. Status-only entries do not contribute zero scores. | Verification policy |
| BR-07 | For ordinary ties compare Xs then 10s at long distance, or 10s then 9s at 18/25 m. Remaining ties share a rank. Equal totals across the cutoff require a shoot-off, not countback; it is shot after the Qualification ranking is Official. Use the approved match chart for the cutoff. | WA Book 3 Arts. 12.5.1, 12.5.2.1; Book 2 Appendix 3 |
| BR-08 | Before the team's first match-play card exists, accept an eligible substitute who shot qualification for the same Member Association and division. Check the receipt time of the Team Manager's written notice against the Article 11.4.5 deadline. | WA Book 3 Art. 11.4.5 |
| BR-09 | A verified arrow value changes only through a Correction approved by a Judge after impact review. | Correction policy |
| BR-10 | Recurve and Barebow use the set system; Compound uses cumulative scoring. | WA Book 3 Art. 12.1.4 |
| BR-11 | Publish only an Official ranking whose cutoff order is resolved. Compile a Final ranking only from such a Qualification ranking, finalized contested matches and recorded byes. Preserve each published version; republication after correction uses a higher version. | Committee publication policy |
| BR-12 | The server checks the account's current role and, for a Scorer, the card assignment. Reassignment keeps the recorded enterer. A Judge cannot verify a card they entered, even if they entered it before changing roles. | Access policy |
| BR-13 | Keep an electronic and paper scorecard or two independently kept paper scorecards. The athlete and Scorer sign; another athlete on the same butt signs the Scorer's own card. | WA Book 3 Arts. 12.1.1, 12.4 |
| BR-14 | For an electronic and paper scorecard use paper for disputed arrows. A written total is required for verification; unwritten counts are not registered. For two paper scorecards use lower disputed values and the lesser of the lower written total and reconciled arrow sum. Missing evidence is not zero. | WA Book 3 Art. 12.4.1 |
| BR-15 | Record only the final arrow value. A value decided by a Judge is entered as decided. | WA Book 3 Arts. 12.1–12.2 |
| BR-16 | Keep the value of a forfeited arrow, flag it and count it as M. The Judge initials the forfeiture on paper. | WA Book 3 Art. 13.3 |
| BR-17 | A won set earns 2 points; a tied set earns 1 per entry. First to 6 points wins an individual match; first to 5 wins a team or Mixed Team match. For cumulative scoring compare totals after 5 individual or 4 team ends. | WA Book 3 Art. 12.1.4 |
| BR-18 | For a shoot-off between two or more sides compare one arrow per individual or one per team member. Compare scores, then closest arrows in order; repeat for sides still tied. A side absent at the announcement forfeits. | WA Book 3 Art. 12.5.2 |
| BR-19 | A bye advances the entry without scoring. Arrows shot during a bye are practice and are not recorded. Record a forfeit declared by a Judge as the match outcome without fabricating scores. | WA Book 3 Arts. 10.2, 11.4.2 |
| BR-20 | Medal matches determine ranks 1–4. Within the same elimination stage order eligible losing entries by their losing-match one-arrow average of regulation arrows, rounded to 0.001. Among equal averages, entries that lost in a shoot-off rank higher, ordered by their shoot-off arrow average; entries still equal share a place. Entries without an average, such as a forfeit before shooting, follow them in that stage. Order nonqualifiers by qualification ranking. A disqualified entry loses its placing. Status-only rows have no rank or countable total. | WA Book 3 Arts. 12.6 (version 2026-08-15), 13.1, 13.5 |
| BR-21 | Live scores are unofficial. Show the latest saved values of each card in the round with its status; "awaiting the Judge" is shown only for a Submitted card. In the Qualification Round order rows by running total, then the BR-07 counts; the provisional place is for display only and never feeds a ranking, seed or publication. In a Match Play round show each match with its set points or running score and no place. | Committee display policy; BR-06 |
| BR-22 | A Viewer needs no account and only reads. The scoreboard and lookup show names, Member Association codes, target positions, arrow values, totals, statuses and published rows. They never show PINs, signatures, contact fields or an unpublished ranking. Only A1 downloads result files. | Access policy; NFR-07 |

### 3.4 External interfaces

| ID | Interface | Input, action and response |
|---|---|---|
| IF-01 | LoginUI: A1, A2, A3 | Accept operator ID and masked PIN; show the active identity and permitted work. |
| IF-02 | EventConfigUI: A1 | Enter event and round settings; show validation errors or the saved event. |
| IF-03 | EntryListUI: A1 | Enter or import athletes and members; preview errors and record eligible substitutions with written notice time. |
| IF-04 | ScorecardSetupUI: A1 | Assign target butt, position, detail (AB or CD) and Scorer; record matches and byes with the committee's bye notice reference; retrieve numbered blanks; reassign an unverified card to another Scorer. |
| IF-05 | ScoreEntryUI: A2 | Identify an assigned card; enter arrows, forfeiture flags, signatures and written figures. Save or submit and display the outcome. |
| IF-06 | VerificationUI: A3 | Compare both records and calculated figures; re-enter a final value, verify, hold or return with a reason. |
| IF-07 | RankingUI: A3 | Show verified totals, contributors and entry statuses; confirm the ranking; then show cutoff ties and record their shoot-off ends. |
| IF-08 | MatchResultUI: A3 | Show the match state. Offer a forfeit in Ready or Scoring, and score comparison, shoot-off and confirmation in ReadyToFinalize. Show a Bye without editing it. |
| IF-09 | CorrectionUI: A3 | Accept the proposed arrow value and reason; preview affected results and allow approval or cancellation. |
| IF-10 | PublicationUI: A1 | Select event and ranking kind. Show blockers or preview the rows and placing basis. On publication, return the version and time. |
| IF-11 | LookupUI: A1, A4 | Choose an event and ranking kind (Qualification or Final), then a published version. Show the saved rows and placing basis. Only A1 can download PDF or CSV. |
| IF-12 | EntryFileReader: entry file | Read athlete number, name, gender, Member Association and event entry from an approved file; preview errors before saving. |
| IF-13 | ResultExportWriter: result files | Render the selected published version as PDF or CSV with its event, ranking kind, version and publication time. No external results API is required. |
| IF-14 | Hardware | Standard browser device with display, keyboard or touch and ordinary upload and download. |
| IF-15 | Communications | HTTPS request and reply, signed in for A1, A2 and A3. Reject stale writes and return the committed state or a reason. A4 reads published lookups and the scoreboard without sign-in; the scoreboard receives its rows over a one-way server-sent event stream. |
| IF-16 | ScoreboardUI: A4 | Select event and round; show rows labelled Unofficial, apply the changes in the order received and show when the stream is reconnecting. |

### 3.5 Non-functional requirements

Score accuracy, independent verification and attributable changes outweigh response time. Timing tests use about 100 cards of 72 arrows. In each of ten runs, 30 distinct Scorers submit eligible cards within two minutes. All targets remain unmeasured.

| ID | Acceptance criterion | How to measure |
|---|---|---|
| NFR-01 | Match the Judge-approved answer sheet for ordinary and cutoff ties, a short team, substitution, a forfeited arrow, a match forfeit, a bye, two-paper reconciliation, final-ranking ties and a post-publication correction. | Compare winners, seed contributors and published ranks. With written totals of 57 and 60, a reconciled sum of 58 yields 57. A missing written total blocks verification. In the same stage, A scores 140 from 15 arrows and loses a shoot-off. B scores 84 from 9 arrows and loses without one. Both average 9.333, but A ranks higher. On a Recurve bye, three practice arrows in each of the first three sets must leave advancement and Final place unchanged. Record neither a card nor arrows. |
| NFR-02 | At peak, p95 from Submit to committed response is at most 2 seconds. | Time 300 valid submissions in the browser. Count timeouts as failures. |
| NFR-03 | At peak, at least 95% of authorized worklist reloads finish within 3 seconds. Each successful reload includes all in-scope submissions awaiting verification at query start. | Time reload to display, excluding operator delay. Compare rows with records at query start. |
| NFR-04 | Zero unauthorized reads or writes across roles and card assignments. | After reassignment, try the former Scorer's open screen and a direct request. Switch the enterer to Judge and try to verify the same card. Test publication and downloads by role. Attempt every write and download without an account (A4). |
| NFR-05 | Every tested business write meets BR-00 with no unmatched audit entries. | Compare committed drafts, substitutions, corrections, publications and other changes with audit history. Force a failure before commit. Neither the change nor its audit entry may survive. |
| NFR-06 | All five operators independently select the correct assigned card and distinguish a saved draft, committed submission, rejection and unknown outcome. | Present similar paper codes and each outcome, including a lost reply. Observe card identification and recovery by reload. |
| NFR-07 | PDF, CSV and scoreboard rows exclude PINs, signature images and private contact fields. Each rehearsal file recipient has a designated custodian. | Inspect both formats and the stream payload. Check recipients against the approved distribution list. |
| NFR-08 | Substitution eligibility depends on documented notice receipt time, never the browser clock or later confirmation time. | Without a match-play card, test receipt one second before, exactly at and one second after the deadline. Accept only the first two. An existing match-play card blocks all three. |
| NFR-09 | With 300 scoreboards open at the NFR-02 peak, 95% of committed card changes appear on every open scoreboard for the round within 5 seconds. NFR-02 must still hold. | Have 300 clients log when they apply each change. Compare the last client's application time with commit time. After a stream drops, verify recovery to the current rows. |
| NFR-10 | After an application or database server failure, restore service within 30 minutes (RTO) and lose at most the last 5 minutes of committed changes (RPO). | In separate rehearsals, stop each server mid-round. Restart the application or restore the database on a standby machine from the base backup and archived write-ahead log (WAL). Time the first successful write. Compare the restored audit history with an independent log of acknowledged writes and check cards against paper. |

### 3.6 Data requirements summary

| Records | Required distinction or relationship |
|---|---|
| Tournament, Event, Round | Tournament dates and venue; event division, gender, age class, type and substitution deadline (required for Team and Mixed Team); qualification or match-play round with stage, distance, ends and arrows per end. |
| MemberAssociation, Athlete, Entry | An association registers athletes. Each entry has one to three members and an eligibility status. For each replacement, keep the time the committee received the Team Manager's written notice. |
| Match | The round schedules matches recorded from the supplied pairings. Identify the entries, winner and outcome; a bye has one entry, the committee's bye notice reference and no card. A correction can flag a finalized match for review without changing its winner. |
| Scorecard, End, Arrow | A numbered card belongs to one entry and round and optionally a match. Keep target butt, position, detail, card pair, written figures and signatures apart from derived totals. Keep the Judge's initials for a forfeited arrow and the closest rank for a shoot-off when applicable. |
| Correction, User | Distinguish the assigned Scorer, the user who entered the card, its verifier and the Judge who approved each arrow correction. Keep the reason, old and new values and time. |
| Ranking, RankingEntry | Each ranking has an event, kind, version, status and optional publication time. Preserve counted card revisions and the published basis for each place. Status-only rows have neither rank nor countable total. |

The [entity class diagram](../diagrams/analysis/entity-classes.png) covers all 14 entities. The design specifies audit history (BR-00, NFR-05).

## References

- [SWD392 project brief](brief/project-brief.md) and [Archery Recorder: Business Requirements Document](01-business-requirements.md).
- [ISO/IEC/IEEE 29148:2018, Requirements engineering](https://www.iso.org/standard/72089.html).
- [ISO/IEC 25010:2023, Product quality model](https://www.iso.org/standard/78176.html).
- World Archery, Book 3: Target Archery, [version 2026-01-27](https://extranet.worldarchery.sport/documents/index.php/Rules/Rule_Book_versions/2026-01-27/EN-Book_3_-_2026-01-27_Version.pdf) and [differences 2026-08-15](https://extranet.worldarchery.sport/documents/index.php/Rules/Rule_Book_versions/2026-08-15/EN/EN-Book_3_-_Differences_-_2026-08-15_Version.pdf) (Art. 12.6).
- [World Archery rulebooks, including Book 2 age classes and match charts](https://www.worldarchery.sport/rulebook).
