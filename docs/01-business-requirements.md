# Archery Recorder: Business Requirements

## Purpose and background

The results office must account for the scores of about 100 athletes at a regional Olympic-style tournament. One qualification card can feed an individual ranking, a team seed and a mixed-team seed, and a team's shooters need not be the athletes whose scores seeded it.

## Stakeholders

| Stakeholder | Responsibility |
|---|---|
| Organizing committee and Results Officer (A1) | Approves entries, schedules and rules; A1 records them and issues editions. |
| Scorekeeper (A2) | Records the signed values on the assigned card. |
| Judge (A3) | Reconciles cards, records rulings, finalizes results and approves corrections. |
| Athletes and paper scorers | Check and sign the target record. |
| Delegation and team manager | Identify eligible shooters and submit substitution notices through the designated official. |
| Director of Shooting and field officials | Conduct shooting and supply decisions or reports. |
| Data custodian | Agrees access, recipients, retention and disposal. |

Only A1, A2 and A3 operate the application.

## Business objectives

| ID | Objective | Rehearsal acceptance criterion |
|---|---|---|
| BO-01 | Account for the qualification field. | A 100-athlete round has one assigned card per athlete; team seeding needs no extra card. |
| BO-02 | Issue results a judge can substantiate. | Each result names its rule version. No unverified score counts. Each contested match records both outcomes. |
| BO-03 | Separate entry, judgment and publication. | No operator verifies their own entry, no officer edits scores and no judge issues an edition. |
| BO-04 | Trace the impact of a correction. | Each correction lists affected tables and editions; the original edition stays retrievable. |
| BO-05 | Prevent premature publication. | An issue with an open result in scope is rejected. Each issue records a scope, number and time. |

## Scope

**In scope:** Event settings, entries, supplied pairings, target assignments, numbered cards, paper reconciliation, team lineups, qualification and match decisions, amendments, publication and officer lookup. The office can download an edition as PDF or CSV.

**Out of scope:** Athlete registration, payments, schedule or bracket generation, shooting signals, electronic target measurement, appeals, public access, field infrastructure, standby equipment, offline synchronization, peripheral integration, push feeds and concurrent-task design.

## Business process

1. The officer records the event rules and approved entries, assigns targets from the supplied session plan and releases the numbered qualification blanks.
2. The scorekeeper checks the card code and identity, records the signed values and submits. The judge compares the card with the signed paper; a returned card goes back to the same scorekeeper with a reason, and a held card counts no score.
3. The judge certifies qualification scores and settles boundary ties before finalizing the ranking. For team matches the officer confirms the lineup before cards are prepared for the supplied pairings, and records an official bye, which advances the side without a card.
4. For a contested match the judge records any numbered exceptional decision first; otherwise both verified cards are needed to determine the two outcomes. A medal match supplies a placing where the rules permit it.

![Activity diagram showing how the officer, scorekeeper and judge prepare and finalize results](../diagrams/requirements/business-process-p1.png)

Figure 1. Competition day. [Diagram source, page 1](../diagrams/requirements/business-process.drawio)

5. The officer previews the results for an event or round. Qualification in scope must be final, every contested match final and every bye recorded. The officer then issues a numbered edition and can retrieve it for an authorized recipient.
6. A judge may approve a report-backed correction after reviewing the affected rankings, team seeds, completed matches and editions. The affected current edition becomes under amendment, and after re-finalization the officer can issue a replacement without rewriting the earlier snapshot.
7. Without electronic entry, the field keeps two independent signed paper cards. The scorekeeper records both original references and transcribes the lower disputed arrow values and the lower written total, and the judge checks both originals before accepting the result.

![Activity diagram for correction, reissue, edition lookup and two-paper reconciliation](../diagrams/requirements/business-process-p2.png)

Figure 2. Amendment and publication. [Diagram source, page 2](../diagrams/requirements/business-process.drawio)

## Business requirements

| ID | Required business outcome | Use cases |
|---|---|---|
| BRQ-01 | Each result names the approved scoring rules in force for it. | UC-01, UC-06, UC-07 |
| BRQ-02 | An athlete ID distinguishes same-name entrants, with at most one entry per event. | UC-02 |
| BRQ-03 | Each qualification athlete or contested side has an assigned card with a matching paper code. A bye has none. | UC-03 |
| BRQ-04 | Only the assigned scorekeeper enters a card, and submission needs signed evidence. A blank is not a miss. | UC-04 |
| BRQ-05 | An independent judge reconciles the source and records calls, penalties and allowances before accepting a score. | UC-05 |
| BRQ-06 | Certified qualification scores and resolved boundary ties decide seeding. Team seeds name their eligible contributors. | UC-06 |
| BRQ-07 | A team match names its actual eligible shooters. A substitution leaves the seed unchanged. | UC-11, UC-03 |
| BRQ-08 | Each contested side has a confirmed outcome and a stated placing basis. A forfeit has no invented scores. | UC-07, UC-09 |
| BRQ-09 | A report-backed correction lists every affected result. Earlier editions and completed matches stay intact. | UC-08 |
| BRQ-10 | Issue only when the results in scope are final and every bye is recorded. A replacement supersedes the earlier issue for that scope. | UC-09 |
| BRQ-11 | The officer can retrieve a selected edition with its status and placing basis. | UC-10 |
| BRQ-12 | Every business change names its operator. Entry and verification stay separate after reassignment. | UC-01–UC-09, UC-11 |

## References

- [SWD392 project brief](brief/project-brief.md)
- [Archery Recorder software requirements and business rules](02-software-requirements.md)
- [World Archery, Book 3: Target Archery, 27 January 2026](https://extranet.worldarchery.sport/documents/index.php/Rules/Rule_Book_versions/2026-01-27/EN-Book_3_-_2026-01-27_Version.pdf)
