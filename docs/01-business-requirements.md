# Archery Recorder: Business Requirements

Use case traceability across documents: [00 · Use case traceability](00-brief-traceability.md#use-case-traceability).

## Purpose and background

The results office must account for the scores of about 100 athletes at a regional tournament. One verified qualification card can contribute to an individual ranking, a team seed and a Mixed Team seed. An eligible substitution changes who shoots for a team, not whose qualification scores seeded it.

## Stakeholders

| Stakeholder | Responsibility |
|---|---|
| Organizing committee and Results Manager (A1) | The committee approves the programme, entries and pairings. A1 records them and publishes official rankings. |
| Scorer (A2) | Records the final arrow values and signed figures on an assigned scorecard. |
| Judge (A3) | Reconciles cards, finalizes qualification rankings and match outcomes, and approves corrections. |
| Athletes and paper scorers | Check and sign the target record. Athletes also follow scores as viewers (A4). |
| Member Association and Team Manager | Identify eligible athletes and submit written substitution notices. |
| Director of shooting and field officials | Conduct shooting and supply official outcomes. |
| Spectators and media (A4 Viewer) | Follow unofficial live scores and published results. |
| Data custodian | Agrees access, recipients, retention and disposal. |

Only A1, A2 and A3 change records. A4 reads without an account.

## Business objectives

| ID | Objective | Rehearsal acceptance criterion |
|---|---|---|
| BO-01 | Account for the qualification field. | A 100-athlete round has one assigned card per athlete; team seeding needs no extra card. |
| BO-02 | Issue results a Judge can substantiate. | Only verified scores count. Every completed match identifies its winner and scoring basis, forfeit or bye. |
| BO-03 | Separate entry, verification and publication. | No operator verifies their own entry, no Results Manager edits scores and no Judge publishes results. |
| BO-04 | Trace the impact of a correction. | A Judge can see affected ranks, seeds and finalized matches before approval. Earlier published results remain retrievable. |
| BO-05 | Prevent premature publication. | A Provisional ranking cannot be published; each published version identifies its event, ranking kind, version and time. |

BO-03 follows how World Archery events divide the work. A scorer may correct an addition but not an arrow value; that needs the agreement of the athletes on the target or a Judge, before the arrows are withdrawn (Judge Guidebook 5.6). Scorers who are not athletes work under officials appointed by the organizers (Book 2 Art. 3.13.1.2), and the Technical Delegate verifies results and the publication of the results lists (Art. 3.4.4.1). Results operations are a separate team: at the 2026 Asian Games the Result Team conducts the qualification target draw under the Technical Delegate's supervision (Team Leaders Guide 3.1.1). In ARS, the Judge verifies the card and the Results Manager publishes the ranking ([DD-06](04-architecture-design.md#2-design-decisions-and-transformations)), so no one approves their own work.

## Scope

**In scope:** Event and round settings, approved entries and team members, substitutions, supplied pairings, target butt and position, numbered scorecards, paper reconciliation, qualification rankings, match outcomes, corrections and publication. The Results Manager can retrieve a published ranking version as PDF or CSV. Viewers can follow unofficial live scores of a round and view published versions.

**Out of scope:** Athlete self-registration, payments, scheduling, bracket generation, field rulings and appeals, shooting signals, electronic target measurement, field infrastructure, offline synchronization and peripheral integration. Broadcast and training data (heart rate, arrow positions on the face, continuous wind readings, athlete profiles) need sensors or editorial staff that the results office does not have. Medal tables are left to the committee, which compiles them from the published Final rankings. Records need ratification by World Archery. Weather is not recorded because it does not change a score.

## Business process

1. The Results Manager records the approved event, rounds and entries. The Manager assigns targets and Scorers from the session plan and releases numbered qualification blanks.
2. The Scorer matches the number to the paper record, enters each played end and submits the signed figures. The Judge compares the two records and verifies, returns or holds the card. Only verified cards count. Meanwhile viewers follow the saved totals on a scoreboard marked Unofficial.
3. The Judge reviews the qualification ranking and team seeds and makes the ranking Official. Equal totals across the cutoff are then shot off, and the Judge records the result. Before a team's first match-play card exists, the Results Manager may record an eligible substitution on written notice from the Team Manager.
4. The Results Manager prepares cards for supplied matches and records byes without cards. The Judge finalizes a scored match from both verified cards or records a declared forfeit. The record identifies the winner, not the incident on the field.

![Competition day across the Results Manager, Scorer and Judge](../diagrams/requirements/business-process-p1.png)

Figure 1. Competition day. [Open image](../diagrams/requirements/business-process-p1.png)

5. The Results Manager previews and publishes an Official qualification ranking whose cutoff ties are resolved. A final ranking is calculated from that ranking and the completed matches when it is published; no second approval is needed. An authorized download retrieves a specified published version without recalculation.
6. If a verified arrow is wrong, the Judge reviews the effect on rankings, team seeds and finalized matches before approving a correction. Affected Official qualification rankings receive new Provisional versions. Finalized matches are flagged for review, but their outcomes stand. After the qualification ranking is Official again, the Results Manager may publish the next version; the next final ranking is calculated from the corrected sources.
7. If electronic entry is unavailable, the field keeps two independent signed paper scorecards. The Scorer transcribes the lower disputed arrow values and lower written total. The Judge checks both records and accepts no more than the reconciled arrow sum.

![Correction, publication, lookup and two-paper reconciliation](../diagrams/requirements/business-process-p2.png)

Figure 2. Correction and publication. [Open image](../diagrams/requirements/business-process-p2.png)

## Business requirements

| ID | Required business outcome | Use cases |
|---|---|---|
| BRQ-01 | Apply Book 3 rules for the event division, type and round distance. | [UC-01](02-software-requirements.md#uc-01-configure-event), [UC-06](02-software-requirements.md#uc-06-finalize-qualification-ranking), [UC-07](02-software-requirements.md#uc-07-finalize-match-result) |
| BRQ-02 | Athlete numbers distinguish same-name entrants; each enters an event at most once and competes in one age class per tournament. | [UC-02](02-software-requirements.md#uc-02-record-entries) |
| BRQ-03 | Each qualification athlete or contested entry has an assigned numbered scorecard. A bye has none. | [UC-03](02-software-requirements.md#uc-03-prepare-scorecards) |
| BRQ-04 | Only the assigned Scorer enters a card. Submission needs signed evidence; a blank is not a miss. | [UC-04](02-software-requirements.md#uc-04-enter-scorecard) |
| BRQ-05 | An independent Judge reconciles both records and checks any judge-initialled forfeited arrow. | [UC-05](02-software-requirements.md#uc-05-verify-scorecard) |
| BRQ-06 | Verified qualification scores and resolved cutoff ties determine ranking and seeding. Identify counted contributors. | [UC-06](02-software-requirements.md#uc-06-finalize-qualification-ranking) |
| BRQ-07 | Check team membership and the Team Manager's written notice before accepting a substitution. Keep the seed unchanged. | [UC-02](02-software-requirements.md#uc-02-record-entries), [UC-03](02-software-requirements.md#uc-03-prepare-scorecards) |
| BRQ-08 | Each completed match identifies its outcome and winner. A forfeit needs no invented scores. | [UC-07](02-software-requirements.md#uc-07-finalize-match-result), [UC-09](02-software-requirements.md#uc-09-publish-official-results) |
| BRQ-09 | Show the impact before correcting a verified score. Preserve earlier publications and finalized match outcomes. | [UC-08](02-software-requirements.md#uc-08-correct-verified-score) |
| BRQ-10 | Publish only Official rankings with resolved cutoff ties. For final rankings require all contested matches finalized and all byes recorded. | [UC-09](02-software-requirements.md#uc-09-publish-official-results) |
| BRQ-11 | Retrieve the selected published version, including status-only rows and the basis of final placings. | [UC-10](02-software-requirements.md#uc-10-look-up-published-results) |
| BRQ-12 | Attribute every business change to its operator. Entry and verification remain independent after reassignment. | [UC-01](02-software-requirements.md#uc-01-configure-event)–[UC-09](02-software-requirements.md#uc-09-publish-official-results) |
| BRQ-13 | Let athletes and spectators follow running scores while cards are entered, on a board labelled unofficial that shows which cards are verified, without giving them write access. | [UC-11](02-software-requirements.md#uc-11-view-live-scores) |

## References

- [SWD392 project brief](brief/project-brief.md)
- [Archery Recorder software requirements and business rules](02-software-requirements.md)
- World Archery, Book 3: Target Archery, [version 2026-01-27](https://extranet.worldarchery.sport/documents/index.php/Rules/Rule_Book_versions/2026-01-27/EN-Book_3_-_2026-01-27_Version.pdf) and [differences 2026-08-15](https://extranet.worldarchery.sport/documents/index.php/Rules/Rule_Book_versions/2026-08-15/EN/EN-Book_3_-_Differences_-_2026-08-15_Version.pdf) (Art. 12.6)
- World Archery, [Book 2: Events, version 2026-01-27](https://extranet.worldarchery.sport/documents/index.php/Rules/Rule_Book_versions/2026-01-27/EN-Book_2_-_2026-01-27_Version.pdf) (Arts. 3.4.4.1, 3.13.1.2)
- World Archery, [Judge Guidebook](https://extranet.worldarchery.sport/documents/index.php/Judging/Manuals/JudgeGuidebook_ENG.pdf) (Section 5.6)
- Aichi-Nagoya 2026 Asian Games, [Archery Team Leaders Guide](https://www.ianseo.net/TourData/2026/30226/05.TLG-Archery_Asian-Games.pdf) (Section 3.1.1)
