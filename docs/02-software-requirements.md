# Archery Recorder: Software Requirements Specification

Use case traceability across documents: [00 · Use case traceability](00-brief-traceability.md#use-case-traceability).

## 1. Introduction

### 1.1 Purpose and scope

The results office records scores for about 100 athletes. The application makes no field rulings. It records final arrow values and outcomes supplied by officials, reconciles signed scorecards, calculates rankings and publishes official results.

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
| Seed / cutoff | Qualification standing used for pairing / an advancement boundary on the approved match chart: admission to the Match Play Round or, where the chart applies it, entry to the top eight. Equal totals across the cutoff require a shoot-off. |
| Shoot-off | Additional arrows used to break a tie between two or more sides. If scores remain equal, the arrow closest to the centre is compared under Book 3. |
| Forfeit / bye | A judge-declared forfeited match / advancement without an opponent. Neither requires invented scores. |
| Withdrawn / disqualified | Entry statuses; neither is a score of zero. |
| Correction | A judge-approved change to an arrow on a verified scorecard. |
| Official results / published results | A Qualification ranking becomes Official when the Judge confirms it, and it can be released only after its cutoff order is resolved. A Final ranking is compiled from Official sources and is saved only when published. A published ranking is a saved Official version with a publication time. |
| One-arrow average | Score per regulation arrow in the losing match, rounded to three decimal places for final ranking. A shoot-off average uses the shoot-off arrows of that match only. |
| PDF / CSV | Portable Document Format / comma-separated values. |

## 2. Overall description

### 2.1 Product perspective

One browser application serves three operator roles and read-only viewers. The application server checks access and applies Book 3 scoring rules. The database holds the authoritative records. The Judge makes a Qualification ranking Official; the Results Manager publishes it in a separate action. A Final ranking is calculated from Official sources and saved when published, so no one approves it a second time.

### 2.2 User classes and permissions

| Actor | Permitted work | Restriction |
|---|---|---|
| A1 Results Manager | Configure events, record entries and substitutions, prepare cards, publish and retrieve results. | Cannot enter, verify or correct scores. |
| A2 Scorer | Enter, save or submit assigned cards. | Cannot verify a card, publish results or download result files. |
| A3 Judge | Verify cards, finalize Qualification rankings and matches, approve corrections. | Cannot verify a card they entered or publish results. |
| A4 Viewer | Follow the live scores of a round; view published ranking versions. | No account. Reads only; cannot download files or see an unpublished ranking. |

Operators sign in individually. Each request is checked against the operator's role; a Scorer's request is also checked against the card assignment. A4 does not sign in and has no write request ([BR-22](#33-business-rules)). Athletes, the Team Manager and the director of shooting supply evidence but have no operator account; when they follow scores they do so as A4.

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

The browser needs a server connection to read or save records. Numbered paper blanks identify their electronic counterparts. The server timestamps transactions; the committee controls the distribution and retention of downloads.

### 2.4 Assumptions and limitations

- The committee supplies the event programme, pairings and official byes; the application does not schedule shooting.
- Book 3 determines the scoring method, set thresholds and tie order from the event and distance; operators do not configure them.
- The Judge checks signed originals and supplies final values, forfeits and closest-to-centre order. Transcription alone cannot prove that the two records were kept independently.
- A correction can flag a finalized match for review but cannot reopen or reverse it. The flag informs the Judge and the Results Manager; it blocks no later step.
- Operator accounts and roles exist before the tournament. One judges' panel serves every event, so access is not limited by event.
- The committee approves each athlete's age class. ARS records the class but does not check birth dates.
- Supplied pairings already apply the disk toss for entries declared equal (Art. 12.5.1). ARS keeps their shared rank and does not record the toss.

## 3. Specific requirements

### 3.1 Use case diagram and owners

![Four actors and eleven Archery Recorder use cases](../diagrams/requirements/use-case.png)

Figure 1. Actor participation in Archery Recorder. [Open image](../diagrams/requirements/use-case.png)

Each arrow points from the primary actor that starts the use case; no use case starts an interaction with an actor.

The Owner column names the responsible member or original allocation slot; it is not a software permission. M1 (Khắc Trung) maintains UC-01 to UC-03, and M3 (Quân) maintains UC-04 to UC-11.

The diagram has no «include» or «extend» relationships. The main optional behaviour, substitution, is alternative flow A2.1 of UC-02 because it has the same actor, the same entry checks and no goal of its own. Shoot-off recording occurs in UC-06 and UC-07, but on different records and in different states, so the shared part is the ShootOffComparator class (DD-11), not an included use case.

| ID | Use case | Actor | Owner |
|---|---|---|---|
| UC-01 | Configure Event | A1 | Khắc Trung |
| UC-02 | Record Entries | A1 | Khắc Trung |
| UC-03 | Prepare Scorecards | A1 | Khắc Trung |
| UC-04 | Enter Scorecard | A2 | M2 |
| UC-05 | Verify Scorecard | A3 | M2 |
| UC-06 | Finalize Qualification Ranking | A3 | Quân |
| UC-07 | Finalize Match Result | A3 | M4 |
| UC-08 | Correct Verified Score | A3 | M4 |
| UC-09 | Publish Official Results | A1 | Tuấn |
| UC-10 | Look Up Published Results | A1, A4 | Tuấn |
| UC-11 | View Live Scores | A4 | Quân |

### 3.2 Use case specifications

A1, A2 and A3 are signed in; a Scorer acts on assigned cards only. A4 only reads ([BR-22](#33-business-rules)). BR-00 and BR-12 apply to every write. Rejected commands leave official records unchanged.

#### UC-01 Configure Event

| Field | Specification |
|---|---|
| **Owner** | Khắc Trung |
| **Primary actor** | A1 Results Manager |
| **Secondary actors** | None |
| **Description** | A1 sets up an event and its rounds in the tournament. |
| **Trigger** | The committee approves the programme. |
| **Preconditions** | The tournament and approved programme are available. |
| **Postconditions** | The event is Open with validated round settings. |
| **Normal flow** | 1. A1 selects the tournament and enters division, gender, age class, event type and, for a Team or Mixed Team event, the Article 11.4.5 substitution deadline from the committee's approved schedule.<br>2. A1 specifies the kind, distance, number of ends and arrows per end for each round, including the stage for match play.<br>3. The system checks the combination against Book 3 and saves the event as Draft.<br>4. A1 confirms the Draft. The system checks that a Team or Mixed Team event has its substitution deadline and opens the event. |
| **Alternative flows** | A1 revises a Draft event before opening it. The system checks the revised category for a duplicate again, excluding the event being revised, and validates the settings again. |
| **Exceptions** | Missing settings, a duplicate event or an unsupported combination block saving. A Team or Mixed Team event without a substitution deadline stays Draft. |
| **Priority** | High |
| **Business rules** | BR-00, BR-01, BR-10, BR-12, BR-17. |

#### UC-02 Record Entries

| Field | Specification |
|---|---|
| **Owner** | Khắc Trung |
| **Primary actor** | A1 Results Manager |
| **Secondary actors** | None |
| **Description** | A1 records approved athletes, their Member Associations and the members of each event entry. |
| **Trigger** | An approved entry list or substitution notice arrives. |
| **Preconditions** | The event is Open. |
| **Postconditions** | Confirmed entries belong to the event; a valid substitution changes team membership, not the qualification seed. |
| **Normal flow** | 1. A1 chooses the event and enters rows or uploads the approved entry file.<br>2. The system checks athlete numbers, Member Associations, event eligibility, duplicates, one age class per athlete in the tournament and team composition. It previews errors before saving.<br>3. A1 confirms the valid entries and their members. The system repeats the checks when it saves them and creates one entry per confirmed row or team. |
| **Alternative flows** | **A2.1 Substitution (Step 2):** A1 identifies the team, outgoing member and replacement and records the receipt time of the Team Manager's written notice. The system compares that time with the event's substitution deadline (Article 11.4.5), recorded in UC-01 from the committee's approved schedule, checks that the outgoing athlete is a current member and that the team still meets BR-03 after the swap, that the replacement shot the Qualification Round for the same Member Association and division, and that the team has no match-play scorecard. The checks run under the event lock that card creation in UC-03 also takes, so a card cannot be issued for the team between the check and the change. |
| **Exceptions** | Invalid rows are corrected or excluded. If the checks fail at save because the data changed after the preview, nothing is saved and A1 reviews a fresh preview. A late notice, ineligible replacement or existing first match-play card blocks a substitution without changing the team. |
| **Priority** | High |
| **Business rules** | BR-00, BR-02, BR-03, BR-04, BR-08, BR-12. |

#### UC-03 Prepare Scorecards

| Field | Specification |
|---|---|
| **Owner** | Khắc Trung |
| **Primary actor** | A1 Results Manager |
| **Secondary actors** | None |
| **Description** | A1 prepares numbered scorecards from the supplied placements and pairings. |
| **Trigger** | The committee releases the session plan or match pairings. |
| **Preconditions** | Event entries and the relevant round exist. |
| **Postconditions** | Each qualification athlete or contested match entry has one numbered blank assigned to a Scorer. A bye has no card. |
| **Normal flow** | 1. A1 selects the round and the individual qualification entries or the entries in each match. For a match-play round whose pairings are not yet recorded, A1 first enters the committee's supplied pairings; the system checks that each names entries of the event and records it as a Paired match.<br>2. A1 assigns the target butt, position, detail and Scorer. The system checks for conflicting placements and assignments and that the position belongs to the detail: A and B shoot in AB, C and D in CD.<br>3. On confirmation the system creates NotEntered cards and matching numbered paper blanks. |
| **Alternative flows** | A1 records an official bye with the reference of the committee's bye notice or match chart. The single entry advances without a scorecard. Reopening an existing blank retrieves the same number. |
| **Exceptions** | A pairing with one entry and no committee bye notice is incomplete, not a bye. Missing assignments, conflicting placements and a position outside its detail block card creation. |
| **Priority** | High |
| **Business rules** | BR-00, BR-02, BR-12, BR-13, BR-19. |

#### UC-04 Enter Scorecard

| Field | Specification |
|---|---|
| **Owner** | M2 |
| **Primary actor** | A2 Scorer |
| **Secondary actors** | None |
| **Description** | A2 records final arrow values and signed paper figures on an assigned card. |
| **Trigger** | A numbered card is ready for entry or has been returned. |
| **Preconditions** | The card is assigned to A2 and is NotEntered, Draft or Returned. |
| **Postconditions** | Submission makes the card Submitted and available to the Judge; saving a draft does not submit it. |
| **Normal flow** | 1. A2 matches the card number, entry, round and target butt to the paper record.<br>2. A2 enters the final values for each played end. For a forfeited arrow A2 retains the recorded value and marks the judge-initialled forfeiture; the system counts it as M.<br>3. A2 identifies the card pair, transcribes the written total and counts of 10s and Xs or 9s, and confirms the athlete and Scorer signatures.<br>4. A2 submits. The server checks assignment, card state, played ends, signatures and revision, then reports the committed state. |
| **Alternative flows** | A2 may save an incomplete draft. For two paper scorecards A2 compares the originals and transcribes the lower disputed values and lower written total. Missing paper figures stay blank for review. |
| **Exceptions** | A wrong or unassigned card is not entered. A blank in a played end or missing signature blocks submission. After a stale submission or lost reply, A2 reloads before retrying. |
| **Priority** | High |
| **Business rules** | BR-00, BR-05, BR-12, BR-13, BR-14, BR-15, BR-16. |

#### UC-05 Verify Scorecard

| Field | Specification |
|---|---|
| **Owner** | M2 |
| **Primary actor** | A3 Judge |
| **Secondary actors** | None |
| **Description** | A3 reconciles a submitted card with the two records and verifies, returns or holds it. |
| **Trigger** | A submitted card appears in the event worklist. |
| **Preconditions** | The card is Submitted. A3 did not enter it. |
| **Postconditions** | A verified card is locked and identifies its verifier. A Returned or OnHold card counts no score. |
| **Normal flow** | 1. A3 checks identity, signatures, final values, written figures and any initialled forfeitures against the originals.<br>2. For an electronic and paper scorecard, paper controls disputed values ([F-05](03-analysis-model.md#algorithm-specifications)). For two paper scorecards, take lower disputed values and cap the total under [F-06](03-analysis-model.md#algorithm-specifications).<br>3. A3 verifies. The server checks that A3 did not enter the card and that the reviewed revision is current before locking it. |
| **Alternative flows** | A Judge may re-enter a final value before verification and review the recalculated figures. A3 returns an incorrect card with a reason or holds it for evidence. An authorized Judge can release a held card to Submitted. |
| **Exceptions** | A missing written total blocks verification. Self-verification or a stale review is rejected. A verified value can change only through UC-08. |
| **Priority** | High |
| **Business rules** | BR-00, BR-06, BR-09, BR-12, BR-13, BR-14, BR-15, BR-16. |

#### UC-06 Finalize Qualification Ranking

| Field | Specification |
|---|---|
| **Owner** | Quân |
| **Primary actor** | A3 Judge |
| **Secondary actors** | None |
| **Description** | A3 reviews qualification ranks and team seeds, makes the ranking Official, then resolves any tie at the cutoff by shoot-off. |
| **Trigger** | Qualification ends or a correction requires recalculation. |
| **Preconditions** | The Qualification Round of the event exists. |
| **Postconditions** | An Official Qualification ranking identifies its ranked entries and counted cards. Its cutoff order is resolved once every shoot-off is recorded. It has not been published by this use case. |
| **Normal flow** | 1. A3 records withdrawn or disqualified entries and an explanatory note as appropriate.<br>2. When each entry in scope has verified qualification evidence or a recorded status explaining why it cannot rank, the system builds the Provisional ranking and eligible team seeds using [F-07](03-analysis-model.md#algorithm-specifications)–[F-10](03-analysis-model.md#algorithm-specifications). A3 checks totals, counts and contributors.<br>3. A3 confirms and the ranking becomes Official. Scores and counts are now fixed.<br>4. If equal totals cross the cutoff, A3 records the shoot-off ends and closest ranks. [F-13](03-analysis-model.md#algorithm-specifications) orders the tied entries; their scores do not change. |
| **Alternative flows** | Ordinary ties surviving countback share a rank. Withdrawn, disqualified and short-team rows have status instead of a rank. A tied entry absent when the Official results are announced forfeits the shoot-off. A corrected ranking is reviewed as a new Provisional version, and its cutoff order is resolved again. |
| **Exceptions** | An unverified required score blocks official status. A shoot-off cannot be recorded on a published version. Until the cutoff order is resolved, the ranking cannot be published or used for a Final ranking. |
| **Priority** | High |
| **Business rules** | BR-00, BR-01, BR-04, BR-06, BR-07, BR-12, BR-18, BR-20. |

#### UC-07 Finalize Match Result

| Field | Specification |
|---|---|
| **Owner** | M4 |
| **Primary actor** | A3 Judge |
| **Secondary actors** | None |
| **Description** | A3 confirms the match winner and how the match was decided. |
| **Trigger** | The match ends or the Judge declares a forfeit. |
| **Preconditions** | A scored result requires ReadyToFinalize and two verified cards. A3 may declare a forfeit only in Ready or Scoring. A recorded Bye is read-only. |
| **Postconditions** | A finalized contested match identifies its winner and outcome. An official bye identifies the advancing entry without scores. |
| **Normal flow** | 1. A3 selects the match and reviews both verified cards.<br>2. The system applies set points or cumulative scoring under [F-11](03-analysis-model.md#algorithm-specifications)–[F-12](03-analysis-model.md#algorithm-specifications). If tied, A3 records shoot-off ends and closest ranks; [F-13](03-analysis-model.md#algorithm-specifications) compares scores, then closeness, repeating if needed.<br>3. A3 confirms. The system records the winner and outcome (score or shoot-off) and marks the match Finalized. |
| **Alternative flows** | A3 confirms a forfeit and the winning entry without supplying scores for unplayed ends. Absence at a shoot-off is decided under F-13. For a Bye, the system shows the entry advanced in UC-03 without finalizing again. |
| **Exceptions** | Reject a result before both cards are issued or after finalization. An incomplete played end or unresolved tie blocks a scored result. |
| **Priority** | High |
| **Business rules** | BR-00, BR-01, BR-06, BR-10, BR-12, BR-17, BR-18, BR-19. |

#### UC-08 Correct Verified Score

| Field | Specification |
|---|---|
| **Owner** | M4 |
| **Primary actor** | A3 Judge |
| **Secondary actors** | None |
| **Description** | A3 approves an evidenced change to an arrow on a verified scorecard after reviewing its impact. |
| **Trigger** | Official evidence identifies an incorrect verified value. |
| **Preconditions** | The scorecard is Verified. |
| **Postconditions** | Each approved arrow change has a Correction. Each affected Official Qualification ranking has a new Provisional version. Published versions and finalized match outcomes stand. A published Final ranking that used the changed values is reported as outdated; the next publication compiles a new version. |
| **Normal flow** | 1. A3 selects the arrow or arrows, supplies the reason and proposes replacement values.<br>2. ImpactAnalyzer previews affected rankings, seeds and finalized matches. It considers all eligible qualification contributors, including members entering or leaving the counted group.<br>3. A3 approves the preview. The server records each old and new value, reason, approving Judge and time, recalculates affected scores and flags affected finalized matches for review. The flag is informational. |
| **Alternative flows** | A3 cancels before approval. No score, ranking version or review flag changes. |
| **Exceptions** | Invalid values or a changed source invalidate the proposal. A3 must review a fresh preview. |
| **Priority** | High |
| **Business rules** | BR-00, BR-04, BR-09, BR-11, BR-12. |

#### UC-09 Publish Official Results

| Field | Specification |
|---|---|
| **Owner** | Tuấn |
| **Primary actor** | A1 Results Manager |
| **Secondary actors** | None |
| **Description** | A1 publishes the Official Qualification ranking or compiles and publishes the Final ranking for an event. |
| **Trigger** | The committee requests publication or republication after a correction. |
| **Preconditions** | The Qualification ranking is Official and its cutoff order is resolved. For final results all contested matches are finalized and official byes recorded. |
| **Postconditions** | The published version preserves its rows, placing basis and publication time. Earlier versions remain available unchanged. |
| **Normal flow** | 1. A1 chooses the event and ranking kind. For a Final ranking, the system compiles placings from the Official Qualification ranking and the finalized matches using [F-14](03-analysis-model.md#algorithm-specifications).<br>2. The system checks the sources and shows the ranking, including status-only entries, the placing basis and any match flagged for review. A1 reviews the preview.<br>3. A1 confirms. The system checks that the sources and the publication state are still those the preview showed: the Qualification version is still unpublished, or the latest Final version is unchanged. It then publishes the Qualification version, or saves the Final rows as the next Official version, with the publication time. Either the whole publication is recorded or nothing changes. PDF and CSV use that version's saved rows. |
| **Alternative flows** | After a correction and renewed Official status, A1 publishes the next version. The published version number increases once; the earlier version is unchanged. Cancelling the preview saves nothing. |
| **Exceptions** | A Provisional Qualification ranking, an unresolved cutoff tie, open matches in scope, a stale preview or a repeated confirmation of the same preview block publication. If delivery fails after publication, use UC-10 rather than publishing again. |
| **Priority** | High |
| **Business rules** | BR-00, BR-11, BR-12, BR-20. |

#### UC-10 Look Up Published Results

| Field | Specification |
|---|---|
| **Owner** | Tuấn |
| **Primary actor** | A1 Results Manager or A4 Viewer |
| **Secondary actors** | None |
| **Description** | The actor retrieves a selected published ranking version, without recalculating scores. Only A1 downloads files. |
| **Trigger** | An authorized recipient or a viewer requests published results. |
| **Preconditions** | The event exists. |
| **Postconditions** | Lookup and download leave all versions unchanged. |
| **Normal flow** | 1. The actor selects the event and ranking kind. The system lists published versions and their publication times.<br>2. The actor selects a version and reviews its saved rows, status-only entries and placing basis.<br>3. A1 downloads the same version as PDF or CSV. |
| **Alternative flows** | Selecting an older version returns that version even when a newer one has been published. A4 has no download, so the flow ends at step 2. |
| **Exceptions** | If no publication matches the event and kind, show an empty list. Unknown and unpublished versions are unavailable. The server rejects downloads without an A1 session. |
| **Priority** | Medium |
| **Business rules** | BR-11, BR-12, BR-20, BR-22. |

#### UC-11 View Live Scores

| Field | Specification |
|---|---|
| **Owner** | Quân |
| **Primary actor** | A4 Viewer |
| **Secondary actors** | None |
| **Description** | A4 follows the running scores of a round while the cards are being entered. The board is always labelled Unofficial; each row shows whether its card is verified. |
| **Trigger** | A viewer, or the committee for a venue screen, opens the scoreboard. |
| **Preconditions** | The event and round exist and the round has issued scorecards. |
| **Postconditions** | No record changes. |
| **Normal flow** | 1. A4 selects the event and round.<br>2. The system shows the rows of BR-21 under the label Unofficial. In the Qualification Round there is one row per card: target and position, athlete name, Member Association code, running total, the two BR-07 counts for the distance, card status and a provisional place. In a Match Play round there is one row per match: both entries, set points or running score, and card status.<br>3. When a card of the round is saved, submitted, verified, returned, held, released, given a decided value or corrected, the system sends the changed rows to every open scoreboard of that round.<br>4. A4 closes the scoreboard. |
| **Alternative flows** | **A11.1 Reconnect (Step 3):** If the connection drops, the scoreboard shows that it is reconnecting, receives all current rows again, replacing what it showed, and continues. |
| **Exceptions** | If no card of the round has a saved value, the system shows the entries with empty scores. |
| **Priority** | Medium |
| **Business rules** | BR-07, BR-21, BR-22. |

### 3.3 Business rules

| ID | Rule | Source |
|---|---|---|
| BR-00 | Each business write commits with its audit entry: operator, server time, target and change. Previews, cancellation and downloads do not alter business history. | Project audit policy; NFR-08 |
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
| BR-12 | Check role on the server, and the card assignment for a Scorer. Preserve actual entry provenance after reassignment. A Judge must not verify a card they entered. | Access policy |
| BR-13 | Keep an electronic and paper scorecard or two independently kept paper scorecards. The athlete and Scorer sign; another athlete on the same butt signs the Scorer's own card. | WA Book 3 Arts. 12.1.1, 12.4 |
| BR-14 | For an electronic and paper scorecard use paper for disputed arrows. A written total is required for verification; unwritten counts are not registered. For two paper scorecards use lower disputed values and the lesser of the lower written total and reconciled arrow sum. Missing evidence is not zero. | WA Book 3 Art. 12.4.1 |
| BR-15 | Record only the final arrow value. A value decided by a Judge is entered as decided. | WA Book 3 Arts. 12.1–12.2 |
| BR-16 | Keep the value of a forfeited arrow, flag it and count it as M. The Judge initials the forfeiture on paper. | WA Book 3 Art. 13.3 |
| BR-17 | A won set earns 2 points; a tied set earns 1 per entry. First to 6 points wins an individual match; first to 5 wins a team or Mixed Team match. For cumulative scoring compare totals after 5 individual or 4 team ends. | WA Book 3 Art. 12.1.4 |
| BR-18 | For a shoot-off between two or more sides compare one arrow per individual or one per team member. Compare scores, then closest arrows in order; repeat for sides still tied. A side absent at the announcement forfeits. | WA Book 3 Art. 12.5.2 |
| BR-19 | A bye advances the entry without scoring. Arrows shot during a bye are practice and are not recorded. Record a forfeit declared by a Judge as the match outcome without fabricating scores. | WA Book 3 Arts. 10.2, 11.4.2 |
| BR-20 | Medal matches determine ranks 1–4. Within the same elimination stage order eligible losing entries by their losing-match one-arrow average of regulation arrows, rounded to 0.001. Among equal averages, entries that lost in a shoot-off rank higher, ordered by their shoot-off arrow average; entries still equal share a place. Entries without an average, such as a forfeit before shooting, follow them in that stage. Order nonqualifiers by qualification ranking. A disqualified entry loses its placing. Status-only rows have no rank or countable total. | WA Book 3 Arts. 12.6 (version 2026-08-15), 13.1, 13.5 |
| BR-21 | Live scores are unofficial. Show the latest saved values of each card in the round with its status; "awaiting the Judge" is shown only for a Submitted card. In the Qualification Round order rows by running total, then the BR-07 counts; the provisional place is for display only and never feeds a ranking, seed or publication. In a Match Play round show each match with its set points or running score and no place. | Committee display policy; BR-06 |
| BR-22 | A Viewer needs no account and only reads. The scoreboard and lookup show names, Member Association codes, target positions, arrow values, totals, statuses and published rows. They never show PINs, signatures, contact fields or an unpublished ranking. Only A1 downloads result files. | Access policy; NFR-11 |

### 3.4 External interfaces

| ID | Interface | Input, action and response |
|---|---|---|
| IF-01 | LoginUI: A1, A2, A3 | Accept operator ID and masked PIN; show the active identity and permitted work. |
| IF-02 | EventConfigUI: A1 | Enter event and round settings; show validation errors or the saved event. |
| IF-03 | EntryListUI: A1 | Enter or import athletes and members; preview errors and record eligible substitutions with written notice time. |
| IF-04 | ScorecardSetupUI: A1 | Assign target butt, position, detail (AB or CD) and Scorer; record supplied matches, and byes with the committee's bye notice reference; retrieve numbered blanks. |
| IF-05 | ScoreEntryUI: A2 | Identify an assigned card; enter arrows, forfeiture flags, signatures and written figures. Save or submit and display the outcome. |
| IF-06 | VerificationUI: A3 | Compare both records and calculated figures; re-enter a final value, verify, hold or return with a reason. |
| IF-07 | RankingUI: A3 | Show verified totals, contributors and entry statuses; confirm the ranking; then show cutoff ties and record their shoot-off ends. |
| IF-08 | MatchResultUI: A3 | Show the match state. Offer a forfeit in Ready or Scoring, and score comparison, shoot-off and confirmation in ReadyToFinalize. Show a Bye without editing it. |
| IF-09 | CorrectionUI: A3 | Accept the proposed arrow value and reason; preview affected results and allow approval or cancellation. |
| IF-10 | PublicationUI: A1 | Select event and ranking kind. Show blockers or preview the rows and placing basis. On publication, return the version and time. |
| IF-11 | LookupUI: A1, A4 | Choose an event and ranking kind (Qualification or Final), then a published version. Show the saved rows and placing basis. Only A1 can download PDF or CSV. |
| IF-13 | EntryFileReader: entry file | Read athlete number, name, gender, Member Association and event entry from an approved file; preview errors before saving. |
| IF-14 | ResultExportWriter: result files | Render the selected published version as PDF or CSV with its event, ranking kind, version and publication time. No external results API is required. |
| IF-15 | Hardware | Standard browser device with display, keyboard or touch and ordinary upload and download. |
| IF-16 | Communications | HTTPS request and reply, signed in for A1, A2 and A3. Reject stale writes and return the committed state or a reason. A4 reads published lookups and the scoreboard without sign-in; the scoreboard receives its rows over a one-way server-sent event stream. |
| IF-17 | ScoreboardUI: A4 | Select event and round; show rows labelled Unofficial, apply the changes in the order received and show when the stream is reconnecting. |

IF-12 is retired and has not been reassigned.

### 3.5 Non-functional requirements

Correct scores, independent verification and attributable changes take priority over response time. Timing tests use about 100 cards of 72 arrows, with 30 distinct Scorers submitting within two minutes, repeated ten times with eligible cards. The figures below are targets; nothing has been measured yet.

| ID | Acceptance criterion | How to measure |
|---|---|---|
| NFR-01 | Match the Judge-approved answer sheet for ordinary and cutoff ties, a short team, substitution, forfeited arrow, forfeit, bye, two-paper reconciliation, final-ranking ties and a correction after publication. | Compare winners, seed contributors and published ranks. For written totals 57 and 60 and reconciled sum 58, accept 57. A missing written total blocks verification. Entry A scores 140 with 15 arrows and loses a shoot-off; entry B scores 84 with 9 arrows and loses without one, in the same stage. Both averages are 9.333, and A ranks above B. A recurve entry with a bye that shoots three practice arrows in each of the first three sets advances with no scorecard or recorded arrows and gets the same Final place as without the practice. |
| NFR-02 | At peak, p95 from Submit to committed response is at most 2 seconds. | Time 300 valid submissions at the browser; count timeouts as failures. |
| NFR-03 | At least 95% of authorized worklist reloads at peak finish within 3 seconds; each successful load contains all in-scope submissions awaiting verification at query start. | Time from reload to display and compare rows with records at query start. Exclude operator delay. |
| NFR-07 | Zero unauthorized reads or writes across roles and card assignments. | Exercise direct requests and screens for card reassignment, self-verification, publication and downloads. Send every write request and every download without an account, as A4 would. |
| NFR-08 | Every tested business write meets BR-00 with no unmatched audit entries. | Compare committed changes with audit history, including drafts, substitutions, corrections and publication. Force a failure before commit; neither change may survive. |
| NFR-09 | Five of five operators pick the correct assigned card and distinguish saved draft, committed submission, rejection and unknown outcome without help. | Present similar paper codes and each outcome, including a lost reply. Observe identification and recovery by reload. |
| NFR-11 | No PINs, signature images or private contact fields appear in PDF, CSV or scoreboard rows; each rehearsal recipient of a file has a designated custodian. | Inspect both formats and the stream payload, and reconcile recipients with the approved distribution list. |
| NFR-12 | Substitution eligibility uses documented notice receipt time, not the browser clock or later confirmation time. | With no match-play card, test receipt one second before, at and one second after the deadline; accept the first two only. An existing match-play card blocks all three. |
| NFR-13 | With 300 open scoreboards during the peak in NFR-02, 95% of committed card changes appear on every open scoreboard of the round within 5 seconds, and NFR-02 still holds. | Open 300 test clients that log, for each change, the time it is applied. Compare the last client's time with the commit time. A dropped stream must recover to the current rows. |

NFR-04 through NFR-06 and NFR-10 are retired identifiers and have not been reassigned.

### 3.6 Data requirements summary

| Records | Required distinction or relationship |
|---|---|
| Tournament, Event, Round | Tournament dates and venue; event division, gender, age class, type and substitution deadline (required for Team and Mixed Team); qualification or match-play round with stage, distance, ends and arrows per end. |
| MemberAssociation, Athlete, Entry | An association registers athletes. Each event entry has one to three members and an eligibility status distinct from a score. |
| Match | The round schedules matches recorded from the supplied pairings. Identify the entries, winner and outcome; a bye has one entry, the committee's bye notice reference and no card. |
| Scorecard, End, Arrow | A numbered card belongs to one entry and round and optionally a match. Keep target butt, position, detail, card pair, written figures and signatures apart from derived totals. Ends contain arrows; shoot-off arrows can carry closest ranks. |
| Correction, User | Identify the Scorer assigned to a card, its verifier and the Judge who approved each arrow correction, including reason, old and new values and time. |
| Ranking, RankingEntry | Each ranking has an event, kind, version, status and optional publication time. Preserve counted card revisions and the published basis for each place. Status-only rows have neither rank nor countable total. |

The [entity class diagram](../diagrams/analysis/entity-classes.png) shows all 14 entities. Audit history is specified in the design (BR-00, NFR-08).

## References

- [SWD392 project brief](brief/project-brief.md) and [business requirements](01-business-requirements.md).
- [ISO/IEC/IEEE 29148:2018, Requirements engineering](https://www.iso.org/standard/72089.html).
- [ISO/IEC 25010:2023, Product quality model](https://www.iso.org/standard/78176.html).
- World Archery, Book 3: Target Archery, [version 2026-01-27](https://extranet.worldarchery.sport/documents/index.php/Rules/Rule_Book_versions/2026-01-27/EN-Book_3_-_2026-01-27_Version.pdf) and [differences 2026-08-15](https://extranet.worldarchery.sport/documents/index.php/Rules/Rule_Book_versions/2026-08-15/EN/EN-Book_3_-_Differences_-_2026-08-15_Version.pdf) (Art. 12.6).
- [World Archery rulebooks, including Book 2 age classes and match charts](https://www.worldarchery.sport/rulebook).
