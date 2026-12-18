# Archery Recorder: Business Requirements

Use case traceability across documents: [00 · Use case traceability](00-brief-traceability.md#use-case-traceability).

## Purpose and background

The results office tracks about 100 athletes per regional tournament. One verified qualification card can count toward individual ranking, team seeding and Mixed Team seeding. Substitutions change the lineup without changing the scores used for seeding.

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

Only A1, A2 and A3 can edit records. A4 needs no account.

## Business objectives

| ID | Objective | Rehearsal acceptance criterion |
|---|---|---|
| BO-01 | Account for the qualification field. | In a field of 100, each active athlete has one assigned card. Withdrawn or disqualified entries show status only. Team seeding needs no extra card. |
| BO-02 | Issue results a Judge can substantiate. | Only eligible verified scores count. Every completed match identifies its winner and scoring basis, forfeit or bye. No abandoned card awaits entry or verification. |
| BO-03 | Separate entry, verification and publication. | No operator verifies their own entry, no Results Manager edits scores and no Judge publishes results. |
| BO-04 | Trace the impact of a correction. | A Judge can see affected ranks, seeds and finalized matches before approval. Earlier published results remain retrievable. |
| BO-05 | Prevent premature publication. | A Provisional ranking cannot be published; each published version identifies its event, ranking kind, version and time. |

BO-03 separates duties. A scorer may correct arithmetic. Changing an arrow value requires agreement from the athletes on that target or a Judge before arrow withdrawal (Judge Guidebook 5.6). Appointed officials supervise non-athlete scorers (Book 2 Art. 3.13.1.2). The Technical Delegate checks results and publication (Art. 3.4.4.1) and supervises the Result Team's qualification target draw at the 2026 Asian Games (Team Leaders Guide 3.1.1). In ARS, an independent Judge verifies each score that counts. The Results Manager publishes rankings ([DD-06](04-architecture-design.md#2-design-decisions-and-transformations)).

## Scope

**In scope:** Event setup, rounds, approved entries, team rosters, substitutions, supplied pairings, target assignments (butt and position), numbered scorecards, paper reconciliation and post-restore checks, qualification rankings, match outcomes, corrections and publication. Viewers see unofficial round scores and published rankings. Only the Results Manager exports published versions as PDF or CSV.

**Out of scope:** Self-registration, payments, scheduling, bracket generation, field rulings, appeals, shooting signals, electronic target measurement, field infrastructure, offline synchronization and peripheral integration. The office lacks sensors or staff for broadcast and training data (heart rate, arrow locations, wind readings, athlete profiles). Weather does not affect scoring. The committee compiles medal tables from published Final rankings. World Archery ratifies records.

## Business process

1. The Results Manager records approved events, rounds and entries, assigns targets and Scorers and issues numbered cards to active qualification entries.
2. The Scorer checks the card number against the paper record, enters played ends and submits signed figures. The Judge compares both records before verifying, returning or holding the card. Viewers see saved totals marked Unofficial.
3. Before making qualification Official, the Judge records any withdrawal or disqualification with a reason. ARS marks that entry's outstanding qualification cards Void and excludes even verified scores from ranking and seeding. The Judge reviews ranks and seeds, confirms the ranking and resolves cutoff ties by shoot-off.
4. Before a team's first match-play card, the Results Manager may record an eligible substitution on written notice from the Team Manager. The Manager issues cards for supplied pairings and records byes without cards. The Judge confirms a scored winner from two verified cards or declares a forfeit and names the winner. A forfeit closes outstanding cards on both sides as Void.

![Competition day across the Results Manager, Scorer and Judge](../diagrams/requirements/business-process-p1.png)

Figure 1. Competition day. [Open image](../diagrams/requirements/business-process-p1.png)

5. Once cutoff ties are resolved, the Results Manager previews and publishes the Official qualification ranking. Publication derives Final placings from that ranking and completed matches without further approval. Downloads use saved versions.
6. Before correcting a verified arrow, the Judge reviews affected rankings, seeds and finalized matches. Approval creates Provisional versions of affected Official qualification rankings. Flagged matches retain their outcomes. Once qualification is Official again, the Results Manager may republish. The next Final ranking uses corrected sources.
7. If electronic entry fails, keep two independent signed paper cards. The Scorer transcribes the lower disputed values and lower written total. The Judge checks both cards, capping the total at the reconciled arrow sum. After a service restore, the Results Manager runs a recovery check: ARS compares restored card revisions, states and server times with the last acknowledged device receipts; uncertain or missing receipts are flagged for review, never overwritten automatically.

![Correction, publication, lookup and two-paper reconciliation](../diagrams/requirements/business-process-p2.png)

Figure 2. Correction and publication. [Open image](../diagrams/requirements/business-process-p2.png)

## Business requirements

| ID | Required business outcome | Use cases |
|---|---|---|
| BRQ-01 | Apply Book 3 rules for the event division, type and round distance. | [UC-01](02-software-requirements.md#uc-01-configure-event), [UC-06](02-software-requirements.md#uc-06-finalize-qualification-ranking), [UC-07](02-software-requirements.md#uc-07-finalize-match-result) |
| BRQ-02 | Identify athletes by number. Allow one entry per event and one age class per tournament. | [UC-02](02-software-requirements.md#uc-02-record-entries) |
| BRQ-03 | Issue one numbered card per active qualification entry or side in a contested match. A bye has none. Never reissue or reassign a Void card. | [UC-03](02-software-requirements.md#uc-03-prepare-scorecards) |
| BRQ-04 | Only the assigned Scorer enters a card. Submission needs signed evidence; a blank is not a miss. | [UC-04](02-software-requirements.md#uc-04-enter-scorecard) |
| BRQ-05 | An independent Judge reconciles both records and checks any judge-initialled forfeited arrow. | [UC-05](02-software-requirements.md#uc-05-verify-scorecard) |
| BRQ-06 | Rank and seed from eligible verified scores. Identify contributors and resolve cutoff ties. For a withdrawal or disqualification, keep a status-only row and close outstanding qualification cards with the reason. | [UC-06](02-software-requirements.md#uc-06-finalize-qualification-ranking) |
| BRQ-07 | Check team membership and the Team Manager's written notice before accepting a substitution. Keep the seed unchanged. | [UC-02](02-software-requirements.md#uc-02-record-entries) |
| BRQ-08 | Record each match outcome and winner. On a forfeit, close both sides' outstanding cards without inventing scores. Use only eligible verified evidence for final averages. | [UC-07](02-software-requirements.md#uc-07-finalize-match-result), [UC-09](02-software-requirements.md#uc-09-publish-official-results) |
| BRQ-09 | Show the impact before correcting a verified score. Preserve earlier publications and finalized match outcomes. | [UC-08](02-software-requirements.md#uc-08-correct-verified-score) |
| BRQ-10 | Publish only Official rankings with resolved cutoff ties. For final rankings require all contested matches finalized and all byes recorded. | [UC-09](02-software-requirements.md#uc-09-publish-official-results) |
| BRQ-11 | Retrieve the selected published version, including status-only rows and the basis of final placings. | [UC-10](02-software-requirements.md#uc-10-look-up-published-results) |
| BRQ-12 | Attribute every business change to its operator. Entry and verification remain independent after reassignment. | [UC-01](02-software-requirements.md#uc-01-configure-event) to [UC-09](02-software-requirements.md#uc-09-publish-official-results) |
| BRQ-13 | Show live scores and verification status on a read-only scoreboard labelled Unofficial. Remove withdrawn or disqualified qualification entries and forfeited matches from open boards. | [UC-11](02-software-requirements.md#uc-11-view-live-scores) |
| BRQ-14 | After a restore, account for affected cards using receipts and signed originals. Hold each affected round until the Results Manager records a supported decision for every card. Never replay a score automatically. | [UC-03](02-software-requirements.md#uc-03-prepare-scorecards) |

## References

- [SWD392 project brief](brief/project-brief.md)
- [Archery Recorder: Software Requirements Specification](02-software-requirements.md)
- World Archery, Book 3: Target Archery, [version 2026-01-27](https://extranet.worldarchery.sport/documents/index.php/Rules/Rule_Book_versions/2026-01-27/EN-Book_3_-_2026-01-27_Version.pdf) and [differences 2026-08-15](https://extranet.worldarchery.sport/documents/index.php/Rules/Rule_Book_versions/2026-08-15/EN/EN-Book_3_-_Differences_-_2026-08-15_Version.pdf) (Art. 12.6)
- World Archery, [Book 2: Events, version 2026-01-27](https://extranet.worldarchery.sport/documents/index.php/Rules/Rule_Book_versions/2026-01-27/EN-Book_2_-_2026-01-27_Version.pdf) (Arts. 3.4.4.1, 3.13.1.2)
- World Archery, [Judge Guidebook](https://extranet.worldarchery.sport/documents/index.php/Judging/Manuals/JudgeGuidebook_ENG.pdf) (Section 5.6)
- Aichi-Nagoya 2026 Asian Games, [Archery Team Leaders Guide](https://www.ianseo.net/TourData/2026/30226/05.TLG-Archery_Asian-Games.pdf) (Section 3.1.1)
