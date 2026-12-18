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
| Outstanding card / Void | An outstanding card is Unverified: NotEntered, Draft, Returned, Submitted or OnHold. Void permanently closes an outstanding card with a reason. |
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
| A3 Judge | Verify cards, record withdrawals, disqualifications and forfeits, finalize Qualification rankings and matches, approve corrections. | Cannot verify a card they entered or publish results. |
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

For competing scorecard decisions, ARS locks the event, then the match if applicable, then affected cards in a consistent order. It rechecks eligibility, state, assignment and revisions under those locks. Match progress and a forfeit cannot both rely on the same earlier state. A stale or ineligible write changes nothing.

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
| **Description** | A1 issues numbered scorecards, changes the assigned Scorer or reconciles affected cards after a restore. |
| **Trigger** | The committee supplies placements or pairings, another Scorer takes over, or service resumes after a restore. |
| **Preconditions** | Event entries and the relevant round exist for normal setup. Recovery requires a restore report identifying the affected scope. |
| **Postconditions** | Each active qualification entry or contested match side has one assigned card. A bye has none. Reassignment preserves the number, scores, state and recorded enterer. Recovery records each discrepancy and decision. A round stays on hold until every affected card is classified as matched or assigned a remedy; unresolved cards stay flagged, excluded from live results and block dependent finalization and publication until resolved. |
| **Normal flow** | 1. A1 selects the round and either individual qualification entries or entries for each match. For unrecorded match-play pairings, A1 first enters the committee's pairings. ARS checks that each names entries in this event before recording it as a Paired match.<br>2. A1 assigns the target butt, position, detail and Scorer. ARS checks for placement and assignment conflicts. Positions must match the detail: A and B shoot in AB, C and D in CD.<br>3. On confirmation, ARS creates NotEntered cards and matching numbered paper blanks. |
| **Alternative flows** | A1 records a bye with the committee's notice or match chart reference. The single entry advances without a card. Reopening a blank retrieves the same number.<br>To change the Scorer, A1 selects an issued card and a replacement. ARS locks the card, checks its state and revision and verifies the replacement's role. It changes the assignment, increments the revision and records the change. The former Scorer loses access.<br>After a restore, A1 compares the affected cards with device receipts and signed paper in IF-17. For each, record a match or assign re-entry (UC-04), independent review (UC-05) or correction (UC-08). ARS rechecks the evidence under lock, audits decisions and releases each fully classified round for the assigned work once every affected card is classified; unresolved cards remain flagged, are excluded from live results and block dependent finalization and publication until resolved. A1 never edits scores. |
| **Exceptions** | A single match entry needs a bye notice. Inactive entries, missing assignments, conflicting placements or a position outside its detail block issuance. ARS never reissues a Void card. Reassignment fails for Verified or Void cards, stale revisions or a replacement without the Scorer role. Flag missing cards, missing receipts and conflicting evidence. A receipt alone never authorizes recreating a card. Insufficient evidence is classified unresolved and blocks only that card and its dependent finalization; the round stays held until every affected card is classified. If evidence changes during review, confirmation is refused until A1 reviews again. |
| **Priority** | High |
| **Business rules** | BR-00, BR-02, BR-06, BR-12, BR-13, BR-19, BR-23. |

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
| **Exceptions** | ARS rejects saves and submissions on wrong, unassigned or Void cards, even from an open screen. A blank in a played end or missing signature blocks submission. After a stale request or lost reply, A2 reloads and reconciles the card state. Show the committed receipt if available. Resend at most once, only after reload confirms the same assignment, editable state and original revision. If still unknown, keep the paper and do not retry. |
| **Priority** | High |
| **Business rules** | BR-00, BR-05, BR-06, BR-12, BR-13, BR-14, BR-15, BR-16. |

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
| **Normal flow** | 1. A3 checks identity, signatures, final values, written figures and any initialled forfeitures against the originals.<br>2. For an electronic and paper pair, paper controls disputed values ([F-05](03-analysis-model.md#algorithm-specifications)). For two paper cards, use the lower disputed values and cap the total under [F-06](03-analysis-model.md#algorithm-specifications).<br>3. A3 verifies. Under lock, the server checks that A3 did not enter the card and the reviewed revision is still current and Submitted. |
| **Alternative flows** | Before verification, A3 may re-enter a final value and review recalculated figures. A3 returns an incorrect card with a reason or holds it for evidence. An authorized Judge may release a held card to Submitted. |
| **Exceptions** | A missing written total blocks verification. ARS rejects self-verification and stale reviews. Void cards leave the worklist; an open review cannot change or release them. Only UC-08 can change a verified value. |
| **Priority** | High |
| **Business rules** | BR-00, BR-06, BR-09, BR-12, BR-13, BR-14, BR-15, BR-16. |

#### UC-06 Finalize Qualification Ranking

| Field | Specification |
|---|---|
| **Owner** | Quân |
| **Primary actor** | A3 Judge |
| **Secondary actors** | None |
| **Description** | A3 reviews qualification ranks and team seeds, makes the ranking Official, then resolves cutoff ties by shoot-off. |
| **Trigger** | A withdrawal or disqualification is reported, qualification ends or a correction requires recalculation. |
| **Preconditions** | The Qualification Round of the event exists. |
| **Postconditions** | The Official ranking identifies counted cards. Withdrawn, disqualified and short-team entries show status only. Required shoot-offs settle the cutoff order. |
| **Normal flow** | 1. Before qualification is Official, A3 records any withdrawal or disqualification with a reason. In one transaction ARS saves the status and voids only that entry's outstanding qualification cards, if any.<br>2. Once each entry has verified evidence or a status explaining its exclusion, ARS computes Provisional ranks and team seeds ([F-07](03-analysis-model.md#algorithm-specifications) to [F-10](03-analysis-model.md#algorithm-specifications)). A3 checks totals, counts and contributors.<br>3. A3 confirms the ranking as Official, fixing scores and counts.<br>4. For cutoff ties, A3 records shoot-off ends and closest ranks. [F-13](03-analysis-model.md#algorithm-specifications) orders the entries without changing scores. |
| **Alternative flows** | A withdrawn or disqualified entry keeps any Verified cards but contributes nothing to ranks or seeds. Ordinary ties surviving countback share a rank. Absence at the announcement forfeits only the shoot-off. After correction, A3 reviews a new Provisional version and resolves the cutoff again. |
| **Exceptions** | Reject a status without a reason or after confirmation. Missing required scores block confirmation. An unresolved cutoff blocks publication and Final ranking. Published versions cannot accept shoot-offs. |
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
| **Alternative flows** | A3 confirms a forfeit and names the winning side. In one transaction ARS finalizes the match with that winner and outcome Forfeit, and voids all outstanding match cards, including the winner's. Verified cards stay unchanged. F-13 governs shoot-off absences. A Bye shows the entry advanced in UC-03. |
| **Exceptions** | Reject a result before both cards are issued or after finalization. Reject a forfeit if the match has advanced beyond Scoring or the winner is not a contestant. An incomplete played end or unresolved tie blocks a scored result. |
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
| **Exceptions** | A Void card cannot be corrected. Invalid values or a change in source data or eligibility invalidate the proposal. A3 must review a fresh preview. |
| **Priority** | High |
| **Business rules** | BR-00, BR-04, BR-06, BR-09, BR-11, BR-12. |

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
| **Normal flow** | 1. A1 selects the event and ranking kind. For Final places, ARS applies [F-14](03-analysis-model.md#algorithm-specifications) to Official Qualification and completed matches. A forfeit stands even when the loser has no eligible verified arrows for an average.<br>2. ARS checks the sources. A1 previews status-only entries, placing reasons and match review flags.<br>3. A1 confirms. ARS rechecks sources and publication state. Qualification must remain unpublished or, for Final results, the latest Final version must be unchanged. ARS publishes the Qualification version or saves the next Official Final version. ARS renders the PDF from the approved rows first; the rows, PDF and timestamp then commit together. If rendering or the commit fails, nothing is published and the previous version remains. CSV downloads use the saved rows. |
| **Alternative flows** | After correction and renewed Official status, A1 publishes the next version. The version number increases once. Earlier versions stay unchanged. Cancelling the preview saves nothing. |
| **Exceptions** | A Provisional Qualification ranking, an unresolved cutoff tie, open matches in scope, pending recovery work, a stale preview or a repeated confirmation of the same preview block publication. If delivery fails after publication, use UC-10 rather than publishing again. |
| **Priority** | High |
| **Business rules** | BR-00, BR-06, BR-11, BR-12, BR-19, BR-20. |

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
| **Normal flow** | 1. A4 selects the event and round.<br>2. ARS shows the current BR-21 rows labelled Unofficial. Each qualification row shows target and position, athlete name, Member Association code, running total, both BR-07 counts, card status and provisional place. Each match row shows both entries, set points or running score and card statuses.<br>3. After a score, status or visibility change commits, ARS recalculates qualification places and sends only changed rows and removed row keys to every open board for the round. A withdrawal, disqualification or match forfeit removes the row even when a Verified card's revision stays unchanged.<br>4. A4 closes the scoreboard. |
| **Alternative flows** | On disconnect, the board shows a reconnecting notice. The first update on reconnect replaces all rows before changes resume. |
| **Exceptions** | Show blank scores for visible entries without saved values. If all rows are excluded, show an empty board. |
| **Priority** | Medium |
| **Business rules** | BR-06, BR-07, BR-21, BR-22. |

### 3.3 Business rules

| ID | Rule | Source |
|---|---|---|
| BR-00 | Each business write, all resulting changes and their audit entries commit together. Record the operator, server time, target and change. Previews, cancellation and downloads do not alter business history. | Project audit policy; NFR-01 |
| BR-01 | Store division, gender, age class, event type and round settings. Book 3 determines the scoring method, thresholds and tie order. | Approved programme; WA Book 3; WA Book 2 Art. 4.2 |
| BR-02 | Identify athletes by number. An athlete may enter several events but only once per event, and all of an athlete's events in a tournament share one age class. | Approved entry list; WA Book 2 Art. 4.2 |
| BR-03 | A team has three eligible athletes of one Member Association, gender and division. A Mixed Team has one eligible man and one eligible woman of the same Member Association and division. Allow one association team per event. | Tournament entry conditions |
| BR-04 | For a team seed, sum the three highest eligible verified qualification scores from its Member Association. For a Mixed Team use the highest eligible man and woman. Identify counted cards; a short team has no seed. | Tournament seeding rules |
| BR-05 | Accept M, 1–10 or X. Require every arrow of a played end; a blank is not a miss and an unplayed set has no score. | WA Book 3; completeness policy |
| BR-06 | Only eligible Verified cards count. On withdrawal or disqualification, exclude the entry's qualification scores from ranks and seeds, even if Verified. For UC-06 and UC-07, ARS automatically marks affected outstanding cards Void, records the status and note or match forfeit as the reason, and advances each card's revision. Preserve its number, assignment, enterer, values, evidence and audit history. A Void card leaves all pending work and cannot be changed or reissued. Never void a Verified card or substitute zero for a missing score. | Project verification and closure policy |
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
| BR-19 | A bye advances the sole entry without a card. Practice arrows do not count and are not recorded. Only in Ready or Scoring may the Judge confirm a match forfeit and winner. ARS closes both sides' outstanding cards under BR-06 without inventing scores. A forfeited arrow (BR-16) or shoot-off absence (BR-18) does not void a card. | WA Book 3 Arts. 10.2, 11.4.2; project closure policy |
| BR-20 | Medal matches determine ranks 1–4. Within a stage, order eliminated entries by their losing-match regulation one-arrow average, rounded to 0.001. Use only eligible Verified evidence. A Void card yields no average, even with saved arrows. Entries without an average follow those with one. Among equal averages, shoot-off losers rank higher, ordered by shoot-off arrow average; remaining ties share a place. For example, 140 from 15 arrows and 84 from 9 arrows both round to 9.333, so the shoot-off loser ranks higher. Order nonqualifiers by qualification rank. A disqualified entry loses its placing. Status-only rows have no rank or countable total. | WA Book 3 Arts. 12.6 (version 2026-08-15), 13.1, 13.5; BR-06 |
| BR-21 | Live scores are unofficial. Omit Void cards, withdrawn or disqualified qualification entries and forfeited matches. Show each remaining card's latest saved values and status; only Submitted means "awaiting the Judge". Order qualification rows by running total, then BR-07 counts. Recompute provisional places after removals. These places never feed a ranking, seed or publication. Show one row per remaining match with set points or running score and no place. | Committee display policy; BR-06 |
| BR-22 | A Viewer needs no account and only reads. The scoreboard and lookup show names, Member Association codes, target positions, arrow values, totals, statuses and published rows. They never show PINs, signatures, contact fields, internal reasons for closure or an unpublished ranking. Only A1 downloads result files. | Access policy; NFR-05 |
| BR-23 | Hold affected rounds after recovery. Compare the union of restored cards, acknowledged receipts (number, revision, state and server time) and paper records. Flag absent or conflicting evidence. Only A1 can approve the reconciliation plan. Until then block normal writes. After approval allow the assigned remedies under existing role and state rules; exclude unresolved cards from live results and block dependent finalization and publication until remedies are complete. Never overwrite a restored card automatically. | Recovery and reconciliation policy; BR-00 |

### 3.4 External interfaces

| ID | Interface | Input, action and response |
|---|---|---|
| IF-01 | LoginUI: A1, A2, A3 | Accept operator ID and masked PIN; show the active identity and permitted work. |
| IF-02 | EventConfigUI: A1 | Enter event and round settings; show validation errors or the saved event. |
| IF-03 | EntryListUI: A1 | Enter or import athletes and members; preview errors and record eligible substitutions with written notice time. |
| IF-04 | ScorecardSetupUI: A1 | Assign target butt, position, detail (AB or CD) and Scorer; record matches and byes with the committee's bye notice reference; retrieve numbered blanks; reassign only outstanding cards. |
| IF-05 | ScoreEntryUI: A2 | Identify an assigned card; enter arrows, forfeiture flags, signatures and written figures. Save or submit and display the outcome. |
| IF-06 | VerificationUI: A3 | Compare both records and calculated figures; re-enter a final value, verify, hold or return with a reason. |
| IF-07 | RankingUI: A3 | Record Withdrawn or Disqualified with a reason before confirmation. Show eligible verified totals, contributors and status-only rows. Confirm the ranking, then record cutoff shoot-offs. |
| IF-08 | MatchResultUI: A3 | Show the match state. Confirm a forfeit and winner in Ready or Scoring. Offer score comparison, shoot-off and confirmation in ReadyToFinalize. Show a Bye without editing it. |
| IF-09 | CorrectionUI: A3 | Accept the proposed arrow value and reason; preview affected results and allow approval or cancellation. |
| IF-10 | PublicationUI: A1 | Select event and ranking kind. Show blockers or preview the rows and placing basis. On publication, return the version and time. |
| IF-11 | LookupUI: A1, A4 | Choose an event and ranking kind (Qualification or Final), then a published version. Show the saved rows and placing basis. Only A1 can download PDF or CSV. |
| IF-12 | EntryFileReader: entry file | Read athlete number, name, gender, Member Association and event entry from an approved file; preview errors before saving. |
| IF-13 | ResultExportWriter: result files | Render the selected published version as PDF or CSV with its event, ranking kind, version and publication time. No external results API is required. |
| IF-14 | Hardware | Standard browser device with display, keyboard or touch and ordinary upload and download. |
| IF-15 | Communications | HTTPS request and reply, signed in for A1, A2 and A3. Reject stale writes and return the committed state or a reason. If Submit returns an unknown outcome, reload and reconcile first; resend at most once only if the same assigned card remains editable at the original revision. No successful reload means no resend. A4 requests published lookups and the scoreboard through Public Access without sign-in; the scoreboard receives its rows over a one-way server-sent event stream. |
| IF-16 | ScoreboardUI: A4 | Select event and round. Show Unofficial rows, applying changed rows and removing rows by key in stream order. Show a reconnecting notice on disconnect. Replace all rows on reconnect. |
| IF-17 | RecoveryCheckUI: A1 | Show restore time, round, card, restored revision, state and change time beside the last receipt. Record evidence, discrepancies and decisions. Distinguish clearing a round for authorized work from completing that work. |

### 3.5 Non-functional requirements

Integrity comes first: one incorrect score can change an official result. Security & Safety comes next: operators must keep control of the records and be able to resume scoring. Performance ranks third for a regional event of about 100 athletes with limited infrastructure. Public reads may slow down before a valid submission is lost. For the peak test, use about 100 cards of 72 arrows per run, 300 connected boards and 30 distinct Scorers submitting within two minutes. Repeat ten times on reset data. Separately stress the system with 1,000 Viewers; admission and safety still apply, not the board latency target.

**Integrity**

| ID | Requirement threshold | Measure |
|---|---|---|
| NFR-01 | All committed business changes have matching audit records under BR-00. No partial or contradictory decisions survive. | Compare changes with audit history. Race a forfeit against verification of the second card: only one may succeed. Interrupt a transaction before commit: neither the change nor its audit survives. |
| NFR-02 | All test cases distinguish saved draft, committed submission, rejection and unknown outcome. Zero duplicate submissions or silent overwrites; 100% of recovery discrepancies flagged. | Use similar card numbers, lose a reply before and after commit, then reload. Restore older data and compare against a known set of missing, conflicting and matching receipts and originals. |
| NFR-03 | After a server failure, resume service within 30 minutes (RTO) and lose at most the last 5 minutes of committed changes (RPO). | Stop an application instance and the primary database in separate drills. Time outage to the first authorized business write. Compare the recovered commit history with independently recorded acknowledgements. |

**Security & Safety**

| ID | Requirement threshold | Measure |
|---|---|---|
| NFR-04 | Zero reads, downloads or mutations outside the current role, assignment and public permissions, including cached results and live scores. | Exercise the permission matrix with changed roles, former assignments, expired sessions and direct requests. Compare every response and committed change with the expected scope. |
| NFR-05 | No PINs, signatures, private contacts or internal closure reasons in public responses, PDF or CSV. Only A1 downloads result files. | Compare published detail, both exports and live payloads against approved fields. Check download permissions for all roles. |
| NFR-06 | After five failed PIN attempts in 15 minutes, deny further attempts for that identity and source for 15 minutes. Reject no otherwise valid operator submissions because of public traffic at the stress load. | Check failures four and five, the lock interval and expiry across instances. Count valid operator refusals while 1,000 Viewers read or reconnect. |

**Performance**

| ID | Requirement threshold | Measure |
|---|---|---|
| NFR-07 | At peak, p95 from Submit to committed response is at most 2 seconds. | Time 300 valid submissions in the browser; count timeouts as failures. |
| NFR-08 | At peak, at least 95% of authorized worklist reloads finish within 3 seconds and show the in-scope submissions at query start. | Time reload to display and compare rows with records at query start. |
| NFR-09 | With 300 scoreboards open at the peak test, 95% of committed live score, status or visibility changes reach every open board within 5 seconds, while NFR-07 still holds. A 1,000-viewer flood is a stress target, not an SLA. | Compare commit time with each client's update. Withdraw an entry, forfeit a match and reconnect boards; check removals and revised places. |

### 3.6 Data requirements summary

| Records | Required distinction or relationship |
|---|---|
| Tournament, Event, Round | Tournament dates and venue; event division, gender, age class, type and substitution deadline (required for Team and Mixed Team); qualification or match-play round with stage, distance, ends and arrows per end. |
| MemberAssociation, Athlete, Entry | An association registers athletes. Each entry has one to three members and an eligibility status. Retain the Judge's reason for withdrawal or disqualification and the receipt time of each written substitution notice. |
| Match | The round schedules matches recorded from the supplied pairings. Identify the entries, winner and outcome; a bye has one entry, the committee's bye notice reference and no card. A correction can flag a finalized match for review without changing its winner. |
| Scorecard, End, Arrow | A numbered card belongs to one entry and round and optionally a match. Every card has a revision. Only a Void card has a voidReason, which must be nonblank. Retain target butt, position, detail, card pair, written figures and signatures separately from derived totals. Keep the Judge's initials for a forfeited arrow and closest rank for a shoot-off when applicable. |
| Correction, User | Distinguish the assigned Scorer, the user who entered the card, its verifier and the Judge who approved each arrow correction. Keep the reason, old and new values and time. |
| Ranking, RankingEntry | Each ranking has an event, kind, version, status and optional publication time. Preserve counted card revisions and the published basis for each place. Status-only rows have neither rank nor countable total. |

The [entity class diagram](../diagrams/analysis/entity-classes.png) covers all 14 entities. The design specifies audit history (BR-00, NFR-01).

## References

- [SWD392 project brief](brief/project-brief.md) and [Archery Recorder: Business Requirements Document](01-business-requirements.md).
- [ISO/IEC/IEEE 29148:2018, Requirements engineering](https://www.iso.org/standard/72089.html).
- [ISO/IEC 25010:2023, Product quality model](https://www.iso.org/standard/78176.html).
- World Archery, Book 3: Target Archery, [version 2026-01-27](https://extranet.worldarchery.sport/documents/index.php/Rules/Rule_Book_versions/2026-01-27/EN-Book_3_-_2026-01-27_Version.pdf) and [differences 2026-08-15](https://extranet.worldarchery.sport/documents/index.php/Rules/Rule_Book_versions/2026-08-15/EN/EN-Book_3_-_Differences_-_2026-08-15_Version.pdf) (Art. 12.6).
- [World Archery rulebooks, including Book 2 age classes and match charts](https://www.worldarchery.sport/rulebook).
