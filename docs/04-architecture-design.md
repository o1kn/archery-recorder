# Architecture and detailed design

Use case traceability across documents: [00 · Use case traceability](00-brief-traceability.md#use-case-traceability).

This page turns the [analysis model](03-analysis-model.md) into an architecture and a class design.

## 1. From communication diagrams to architecture

Figure 1a groups links by subsystem: browser views, application services, file exchange and data store. Figures 1b–1e group the participating objects and their links by competition stage: event setup and entries, scorecards, rankings and matches, then correction, publication and lookup. ScorecardControl serves both entry and review, but only review checks that the judge did not enter the card.

Figure 2 groups actor-facing screens into one browser application, the coordinators and controls into one application server, and every module onto the same database.

![Integrated communication by subsystem](../diagrams/design/integrated-communication-p1.png)

Figure 1a. Subsystem links and their use cases. [Open image](../diagrams/design/integrated-communication-p1.png).

![Setup collaborations](../diagrams/design/integrated-communication-p2.png)

Figure 1b. Event setup and entries, including substitution ([UC-01](02-software-requirements.md#uc-01-configure-event), [UC-02](02-software-requirements.md#uc-02-record-entries)).

![Scorecard collaborations](../diagrams/design/integrated-communication-p3.png)

Figure 1c. Scorecard setup, entry and independent review ([UC-03](02-software-requirements.md#uc-03-prepare-scorecards)–05).

![Ranking and match collaborations](../diagrams/design/integrated-communication-p4.png)

Figure 1d. Qualification rankings and match results ([UC-06](02-software-requirements.md#uc-06-finalize-qualification-ranking), [UC-07](02-software-requirements.md#uc-07-finalize-match-result)).

![Correction and publication collaborations](../diagrams/design/integrated-communication-p5.png)

Figure 1e. Correction, publication and lookup ([UC-08](02-software-requirements.md#uc-08-correct-verified-score)–10).

![Preliminary architecture derived from shared participants](../diagrams/design/preliminary-architecture.png)

Figure 2. Preliminary architecture derived from shared participants. [Open image](../diagrams/design/preliminary-architecture.png).

## 2. Design decisions and transformations

| ID | Decision | Alternative considered | Rationale |
|---|---|---|---|
| DD-01 | One role-aware browser application calls one modular server. | One application per role. | The three roles work on the same cards and rankings. Separate applications would repeat the screens that show them; the server checks permissions anyway (DD-02). |
| DD-02 | The server checks the session, role, a Scorer's card assignment and the requested transition. | Trust screen controls. | A direct request must not bypass assignment or allow a judge to verify their own entry. |
| DD-03 | Lock the card and compare its expected revision. | Accept the last arrival. | One stale submission must not overwrite another person’s values. |
| DD-04 | Write the [BR-00](02-software-requirements.md#33-business-rules) audit row in the same transaction. | Write it after commit. | A failed audit write after commit would leave a change with no audit record. |
| DD-05 | Query the database when an authorized list opens or reloads. | Trust the last displayed list. | Other operators submit cards, verify them and publish versions while a list is open. A cached list would show work that is already done ([NFR-03](02-software-requirements.md#35-non-functional-requirements)). |
| DD-06 | Prepare the PDF, lock the event and recheck the preview's sources and publication state before publishing. | Publish the preview without rechecking; recheck sources only. | A correction or another publication can make the preview stale. If only sources were checked, confirming the same preview twice would reset a Qualification `publishedAt` or save a second Final version. Set `publishedAt`, save the snapshot and append the audit row in one transaction. |
| DD-07 | Read PDF and CSV from the selected published ranking version. | Recalculate from live scores. | A later correction must not change results that a reader already downloaded. |
| DD-08 | A Final ranking has no approval step. [UC-09](02-software-requirements.md#uc-09-publish-official-results) compiles it with [F-14](03-analysis-model.md#algorithm-specifications) and saves it as Official only when it is published, after rechecking that its sources are current: an Official Qualification version with its cutoff resolved, finalized contested matches and recorded byes. | A3 approves a Provisional Final ranking; move F-14 into M3; add A3 as a second actor of UC-09. | F-14 involves no judgement. A3 confirmed the qualification and contested match outcomes in [UC-06](02-software-requirements.md#uc-06-finalize-qualification-ranking) and [UC-07](02-software-requirements.md#uc-07-finalize-match-result), and A1 recorded the committee's byes in [UC-03](02-software-requirements.md#uc-03-prepare-scorecards); F-14 only derives places from those records. A second approval adds a state, a screen and another stale-version case but catches no error. Without this decision no use case makes the Final ranking Official. The DD-06 recheck already covers stale sources. |
| DD-09 | A match review flag from [UC-08](02-software-requirements.md#uc-08-correct-verified-score) is shown in the correction and publication previews; it blocks nothing. | Require the flag to be settled before publication. | A correction cannot reverse a finalized match ([SRS §2.4](02-software-requirements.md#24-assumptions-and-limitations)), so there is no action that settles the flag. A blocking flag would stop publication for no reason. |
| DD-10 | Access is checked by role; only Scorers have a per-card assignment. A1 and A3 are not assigned to events. | Assign each Results Manager and Judge to events. | A regional tournament has one judges' panel and one results office. Event assignment would need its own setup screen and test ([NFR-07](02-software-requirements.md#35-non-functional-requirements)) but protects against no risk in the business process. Card assignment and [BR-12](02-software-requirements.md#33-business-rules) cover wrong entry and self-verification. |
| DD-11 | ShootOffComparator orders two or more tied sides ([F-13](03-analysis-model.md#algorithm-specifications)) for both cutoff ties and match ties. | Keep F-13 in MatchScoringPolicy and repeat it in the ranking rules. | Book 3 Art. 12.5.2 has one shoot-off procedure. A cutoff tie can involve more than two entries, so the class takes N sides. One class avoids two copies of the same rule. |
| DD-12 | The cutoff shoot-off is recorded on the Official Qualification version; it orders tied entries without changing scores. Publication and Final compilation wait for `cutoffResolved`. | Keep the ranking Provisional until the tie is shot off. | Art. 12.5.2.1 holds the shoot-off after qualification results are official. Scores are already fixed, and nothing is published before the order is recorded, so a published version never changes. |
| DD-13 | Do not record the disk toss for ties that remain equal (Art. 12.5.1). | Store toss results for bracket placement. | Bracket placement is out of scope; the committee's pairings already reflect the toss. ARS only reports the shared rank. |
| DD-14 | Store `Event.ageClass` and check that each athlete's entries share one class. Do not check birth dates. | No class attribute; or store date of birth and compute eligibility. | Book 2 Art. 4.2 defines events by class, and results must show it. The committee approves eligibility, so storing birth dates adds personal data without a use. |
| DD-15 | In [F-14](03-analysis-model.md#algorithm-specifications) equal one-arrow averages share a place; entries without an average follow those with one in the same round. | Break equal averages further; or leave forfeits unplaced. | Art. 12.6 gives no further tie-break. An entry that lost without shooting still lost in that round, so it stays in that round's group, after entries that shot. |
| DD-16 | Client/server in three tiers: browser client, application server, database server. Inside the server, boundary, coordinator, control and entity classes form layers that call downward only. | Clients that keep their own copy and synchronize later; or a browser that writes to the database directly. | Scores must have one authoritative copy. Copies kept on several devices could disagree about the same card, and a browser cannot be trusted to enforce DD-02. Downward-only layers keep a rule in one class instead of in every screen. |
| DD-17 | Every message between tiers is a synchronous request with a reply. | Queue submissions and publications and process them later. | Each actor needs the committed result before the next step: A2 must know the card was saved (UC-04 step 4), and A1 needs the published version number (UC-09). A queue would hide that result. Whether synchronous handling meets the NFR-02 load is checked by the NFR-02 test; it has not been measured yet. |
| DD-18 | MatchControl calls the abstract MatchScoringPolicy; SetSystemPolicy and CumulativeScorePolicy implement it (Strategy pattern). The policy is chosen by division and event type. | One method in MatchControl with a branch per scoring method. | F-11 and F-12 differ in end count and in how the winner is decided. Separate classes can each be tested against one formula, and a rule change does not touch the match lifecycle in MatchControl. |
| DD-19 | Coordinators use files through IEntryFile and IExport (adapters) and read published rankings through IRankingRepository, which offers published queries only. | Coordinators parse CSV and query ranking tables directly. | The committee supplies the entry format and may change it; only the reader class then changes. Lookup cannot reach an unpublished version by mistake, which supports DD-07. |

| Analysis artifact | Design transformation | Result |
|---|---|---|
| External and boundary classes | One authenticated command or query per screen. | Browser screens and server interfaces. |
| Entity diagram | Map ownership and versions to keys and constraints. | Design classes and database schema. |
| Three control statecharts | Guard scorecard, match and ranking transitions by role, state and the applicable Book 3 policy. | ScorecardControl, MatchControl and RankingControl. |
| [UC-04](02-software-requirements.md#uc-04-enter-scorecard), [UC-05](02-software-requirements.md#uc-05-verify-scorecard) and [UC-08](02-software-requirements.md#uc-08-correct-verified-score)–10 communications | Compare the expected revision on writes; separate correction, publication and retrieval. | Conflicting writes are rejected (DD-03). Earlier published versions remain readable (DD-05–07). |

## 3. Design evaluation and improved architecture

| Scenario | Problem found | Improvement |
|---|---|---|
| Two [UC-04](02-software-requirements.md#uc-04-enter-scorecard) changes cite one revision ([NFR-02](02-software-requirements.md#35-non-functional-requirements)). | One must lose; the two sets of arrows cannot merge. | DD-03 rejects the stale write for that card only. |
| A judge tries to verify a card they entered, or A2 requests a published ranking by ID ([NFR-07](02-software-requirements.md#35-non-functional-requirements)). | Neither request may be served. | DD-02 checks identity, role and card assignment at the server. |
| A3 corrects a score after A1 previews a ranking ([NFR-01](02-software-requirements.md#35-non-functional-requirements)). | Releasing the stale preview would publish wrong figures. | DD-06 compares the ranking version and its sources under the event lock and rejects the preview. |
| PDF rendering or the publication transaction fails ([NFR-08](02-software-requirements.md#35-non-functional-requirements)). | A reader must not see a partial publication. | Render before commit. Roll back the snapshot, timestamp and audit row together; the prior published version remains available. |

![Improved architecture with guarded writes and atomic release](../diagrams/design/improved-architecture.png)

Figure 3. Improved architecture with guarded writes and atomic release. [Open image](../diagrams/design/improved-architecture.png).

## 4. Architecture views

Each view below answers questions from particular stakeholders, following the viewpoint idea of ISO/IEC/IEEE 42010.

| View | Stakeholders | Questions answered | Model kind | Decisions |
|---|---|---|---|---|
| Logical and structural | Development team | Which components and classes exist, what each depends on, and where rules and permissions are enforced. | UML component, package and class diagrams | DD-01, DD-02, DD-11, DD-16, DD-18, DD-19 |
| Dynamic | Development team; Results Manager (A1) | What happens when a correction or another publication changes the sources after A1 has seen the preview. | UML sequence diagram, with the improved architecture | DD-03, DD-06, DD-08, DD-17 |
| Deployment | Organizing committee; data custodian; development team | Where each part runs, which node reaches the database, and what A1, A2 and A3 need to connect. | UML deployment diagram | DD-01, DD-16 |

### Logical and structural view

The browser uses separate interfaces for sessions, commands and published ranking queries. The server checks access and calls the file adapters or ranking repository. Calculation policies return figures; only the authorized control accepts them.

![Logical component dependencies](../diagrams/design/components.png)

Figure 4. Logical component dependencies. [Open image](../diagrams/design/components.png).

![Logical packages and their member classes](../diagrams/design/packages.png)

Figure 5. Package diagram for the ARS system. [Open image](../diagrams/design/packages.png).

![Domain entities](../diagrams/design/design-classes-p1.png)

Figure 6. Domain entities. [Open image](../diagrams/design/design-classes-p1.png).

![Controls and calculation policies](../diagrams/design/design-classes-p2.png)

Figure 7. Controls and calculation policies. [Open image](../diagrams/design/design-classes-p2.png).

![Boundaries and interfaces](../diagrams/design/design-classes-p3.png)

Figure 8. Boundaries and interfaces. [Open image](../diagrams/design/design-classes-p3.png).

### Dynamic view

The [UC-09 publication interaction](03-analysis-model.md#uc-09-publish-official-results) shows what A1 sees when the sources change after preview. Figure 3 shows where the server rechecks those sources under the event lock.

### Deployment view

Figure 9 places the browser, application server and database server. Only the application server reaches the database.

![Browser, application server and database server](../diagrams/design/deployment.png)

Figure 9. Browser, application server and database server. [Open image](../diagrams/design/deployment.png).

## 5. Detailed class specifications

### Use-case coordinators

| Signature | Purpose |
|---|---|
| `EventConfigCoordinator.saveEvent` | Save the event and its rounds: division, gender, age class, event type, distance, number of ends and arrows per end. Book 3 supplies the scoring rules. |
| `EntryCoordinator.checkEntries`, `saveEntries`, `substitute` | Report row errors before saving. For a substitution, check the replacement and the Team Manager’s written notice before changing the team members. |
| `ScorecardSetupCoordinator.createCards` | Assign a numbered card, target butt, position and scorer to each entry in the round or match. An official bye advances without a card. |
| `CorrectionCoordinator.preview`, `apply` | Preview downstream changes first. On judge approval, record the reason and old and new value for each verified arrow corrected. |
| `PublicationCoordinator.preview`, `publish` | Preview an Official Qualification ranking with its cutoff resolved, or compile the Final ranking in memory under [F-14](03-analysis-model.md#algorithm-specifications) and list matches flagged for review. Under the event lock, recheck the source versions and the publication state the preview saw (Qualification still unpublished; latest Final version unchanged), so a replayed confirmation is rejected. Then set `publishedAt` on the Qualification version or save the Final rows as the next Official version with `publishedAt` (DD-06, DD-08). |
| `LookupCoordinator.find`, `detail`, `export` | A1 searches published ranking versions, views one snapshot and downloads its PDF or CSV. No calculation is run. |

### Lifecycle controls

ScorecardControl checks role and card assignment. Each write compares `expectedVersion` with the stored revision under the card lock. Reassignment does not change the identity of the scorer who submitted the card.

#### ScorecardControl

| Operation | Allowed when | Result |
|---|---|---|
| `saveDraft` | Assigned A2; NotEntered, Draft or Returned. | NotEntered becomes Draft. A saved Returned card keeps its status and reason until resubmitted. |
| `submit` | Assigned A2; same states; all played ends complete and valid; athlete and Scorer signatures confirmed. | Submitted with signed evidence, written total and counts of 10s and Xs or 9s. Flag missing written figures for review. |
| `verify` | A3, not the enterer; Submitted; signed evidence reconciled ([BR-14](02-software-requirements.md#33-business-rules)). | Verified and locked; judge and server time recorded. |
| `returnCard` | A3; Submitted; a reason is given. | Returned; the scorer sees the reason. |
| `hold` | A3; Submitted; a reason for holding is given. | OnHold; the card contributes no score. |
| `release` | A3; OnHold. | Submitted for another review; release does not verify. |
| `enterDecidedValue` | Independent A3; Submitted; the judge has determined the final arrow value. | Re-enter the value and recalculate; the card remains Submitted. After verification, use [UC-08](02-software-requirements.md#uc-08-correct-verified-score) instead. |

#### RankingControl

| Operation | Allowed when | Result |
|---|---|---|
| `compute` | A3; Open, or Provisional after its inputs changed; each required entry has verified inputs or a recorded status. | Create a Provisional Qualification ranking with scores and seeds, or recompute the same Provisional version. Open describes the control before a ranking exists. |
| `finalize` | A3; Provisional; inputs current. | Make the ranking Official; scores and counts are fixed. Withdrawn, disqualified and short-team rows have no rank. |
| `recordCutoff` | A3; Official and unpublished; equal totals cross the cutoff. | Record shoot-off ends and order the tied entries with ShootOffComparator. Scores do not change; `cutoffResolved` becomes true when every cutoff tie is ordered (DD-12). |
| `nextVersion` | A3 approves a correction affecting an Official ranking. | Start a new Provisional version. Leave the prior Official version, including its published snapshot, unchanged. |

RankingControl governs Qualification rankings only. A Final ranking has no lifecycle (DD-08).

#### MatchControl

| Operation | Allowed when | Result |
|---|---|---|
| `open` | A3; a contested Match exists. | Show the contestants and their cards. A1 records a bye in [UC-03](02-software-requirements.md#uc-03-prepare-scorecards); the sole contestant advances without scoring. |
| `recordForfeit` | A3; a contestant has forfeited. | Record the forfeit and winner without requiring scores for unplayed ends. |
| `recordTieEnds` | A3; ReadyToFinalize; both verified scores tie. | Record each shoot-off as an End and its arrows, then order the two sides with ShootOffComparator ([F-13](03-analysis-model.md#algorithm-specifications)). |
| `finalize` | A3; ReadyToFinalize; the scoring policy or a forfeit determines the winner. | Set Match.status to Finalized and record the outcome and winner. Later corrections flag the match for review without changing its outcome. |

Publication is a coordinator operation, not a fourth lifecycle. For Qualification, [UC-09](02-software-requirements.md#uc-09-publish-official-results) selects the Official version from [UC-06](02-software-requirements.md#uc-06-finalize-qualification-ranking) once its cutoff is resolved. For Final, UC-09 compiles the rows from current Official sources; review flags are shown but block nothing (DD-09). Publication sets `publishedAt` on that version; lookup ignores versions without it.

### Validators and calculation policies

| Class | Operation | Purpose |
|---|---|---|
| RuleValidator | `validate` | Check event settings and positive round dimensions. Scoring method, thresholds and tie order come from Book 3, not user settings. |
| EntryValidator | `validate`, `checkSubstitution` | Check identifiers, team composition and that each athlete's entries share one age class ([BR-02](02-software-requirements.md#33-business-rules)). Before the team’s first match-play card exists, a replacement must have shot Qualification for the same Member Association and division. Record the Team Manager’s written notice time (Art. 11.4.5; [BR-08](02-software-requirements.md#33-business-rules)). |
| AssignmentValidator | `check` | Reject duplicate target butt and position in the same detail, mismatched entries and cards for a bye. |
| AuthorizationPolicy | `mayVerify` | Check role and original enterer. Reassignment cannot authorize self-verification. |
| ScoreCalculator | `calculate`, `reconcile` | Score arrows and total regular ends ([F-01](03-analysis-model.md#algorithm-specifications)–04). A judge-initialled forfeited arrow retains its value but counts as M. Reconcile electronic and paper scorecards under [F-05](03-analysis-model.md#algorithm-specifications); for two paper scorecards use [F-06](03-analysis-model.md#algorithm-specifications). |
| RankingCalculator | `rank` | Order verified qualification scores by the distance-specific counts ([F-07](03-analysis-model.md#algorithm-specifications)–09). Equal keys share a rank; a tie across the cutoff needs a shoot-off. |
| SeedCalculator | `seed` | Sum the three highest eligible totals for a Team, or the highest eligible man and woman for a Mixed Team ([F-10](03-analysis-model.md#algorithm-specifications)). Mark a short team rather than inventing a seed. |
| MatchScoringPolicy | `decide` | Choose the policy by division and event type ([F-11](03-analysis-model.md#algorithm-specifications)–12). A tie goes to ShootOffComparator. |
| ShootOffComparator | `compare` | Order two or more tied sides by shoot-off score, then closest-to-centre order; repeat for sides still tied; an absent side forfeits ([F-13](03-analysis-model.md#algorithm-specifications); DD-11). Used by RankingControl and MatchControl. |
| SetSystemPolicy | `decide` | Award 2 set points for a won end and 1 to each contestant for a tied end. The winning threshold is 6 for Individual or 5 for Team and Mixed Team ([F-11](03-analysis-model.md#algorithm-specifications)). |
| CumulativeScorePolicy | `decide` | Compare scores over five ends for Individual or four for Team and Mixed Team ([F-12](03-analysis-model.md#algorithm-specifications)). |
| FinalRankingCalculator | `compile` | Use medal matches for places 1–4. Rank other eliminated entries by round and one-arrow average, rounded up to three decimals; equal averages share a place and entries without an average follow (DD-15). Use Qualification rank for non-advancers; a disqualified entry has no place ([F-14](03-analysis-model.md#algorithm-specifications)). |
| ImpactAnalyzer | `analyze` | Trace counted cards and reconsider eligible members who could enter or leave a team seed. Identify affected Qualification rankings, published Final versions that are now outdated and finalized matches to flag ([UC-08](02-software-requirements.md#uc-08-correct-verified-score)). |

### Domain classes

| Class | Key operations | Effect |
|---|---|---|
| Tournament | `covers` | Supplies the tournament name, venue and dates for the results header. |
| Event | `open` | Groups entries and rounds for one division, gender, age class and event type. |
| Round | `isMatchPlay` | Distinguishes the Qualification Round from stages of the Match Play Round; supplies distance, ends and arrows per end. |
| MemberAssociation | `identifies` | Identifies the association registering an athlete. |
| Athlete | `matches` | Identifies a competitor by athlete number. |
| Entry | `replaceMember` | Holds one to three athletes and an entry status. Replacement is allowed only under [UC-02](02-software-requirements.md#uc-02-record-entries). |
| Match | `finalize` | Links the winning entry to the match and records score, shoot-off, forfeit or bye. |
| Scorecard | `verify` | Identifies an entry and round, optionally a match. Keeps the signed written figures separate from calculated totals. |
| End | `sumArrows` | Holds regular or shoot-off arrows. End total and, in set play, set points are derived. |
| Arrow | `scoredValue` | Converts the entered value to points. An unentered arrow is not a miss. A forfeited arrow counts as M. |
| Correction | `apply` | Changes one verified arrow and retains its old value, new value, reason, time and approving judge. |
| Ranking | `makeOfficial` | Holds Qualification or Final rows for one event and version. Only an Official version may be published; a Qualification version also needs `cutoffResolved`. |
| RankingEntry | `isRanked` | Records the entry’s rank, total and counts or its status. Links to the counted scorecards. |
| User | `hasRole` | Identifies the Results Manager, Scorer or Judge; card assignments and approvals are associations. |

`AuditEntry` is a design record outside the fourteen domain entities. It records the actor, time, target and change in the same transaction as the command ([BR-00](02-software-requirements.md#33-business-rules); [NFR-08](02-software-requirements.md#35-non-functional-requirements)). `SessionService` manages sign-in and expiry; sessions are not competition records.

### Server contracts and file boundaries

Each interface is a stateless contract implemented by the provider listed.

| Interface | Provider |
|---|---|
| ICommand | CommandGateway |
| IRankingRead | LookupCoordinator |
| ISession | SessionService |
| IEntryFile | EntryFileReader |
| IExport | ResultExportWriter |
| IRankingRepository | Ranking repository (published queries only) |

## 6. Database design

Figure 10 maps the fourteen domain classes to tables. Two link tables represent team membership and counted scorecards. A separate audit table records committed changes.

![Selected PostgreSQL tables, keys and constraints](../diagrams/design/database-schema.png)

Figure 10. Selected PostgreSQL tables, keys and constraints. [Open image](../diagrams/design/database-schema.png).

| Tables | Keys and integrity boundary |
|---|---|
| `tournament`, `event`, `round` | Each event belongs to a tournament; each round belongs to an event. `event.age_class` is one of Open, U21, U18, U15 or 50+. Positive distance, end count and arrows per end define the round. |
| `member_association`, `athlete` | Each athlete references the registering Member Association. |
| `entry`, `entry_member` | An entry belongs to an event. The link key is `(entry_id, athlete_id)`. EntryValidator checks member count, eligibility and substitution timing. The membership change and written notice time are audited. |
| `match` | A round and match number identify the pairing within that round. A contested match has two distinct entries; a bye has one. The winner must be one of them. `review_required` does not overwrite a finalized outcome. |
| `user`, `scorecard` | A numbered card identifies a round, entry, scorer and optional match. The server checks role and assignment; verifier and original enterer must differ. A revision protects against stale writes. Signed original evidence supports [F-05](03-analysis-model.md#algorithm-specifications)/F-06. |
| `end`, `arrow`, `correction` | An end belongs to exactly one owner: a card, or the tied ranking row for a cutoff shoot-off. Each arrow belongs to an end. Values, forfeiture, judge initials and closest rank are stored on the arrow itself, because the audit log does not count as scoring evidence. Each approved correction references the arrow and its judge. |
| `ranking`, `ranking_entry`, `ranking_entry_card` | `(event_id, kind, version)` is unique; equal ranks are valid. Row-to-card links record the counted revision, which is how publication rechecks sources. A Final version also stores the Qualification version it used. A correction allocates the next version once. Publication freezes the version, its rows and PDF. |
| `audit_entry` | Append-only [BR-00](02-software-requirements.md#33-business-rules) evidence. Write with the domain change or roll both back. |

SQL statements quote reserved identifiers such as `"user"` and `"end"`. The card’s computed total, counts, end totals and set points are derived from scoring evidence; ranking rows store snapshot figures. Only Official versions with `published_at` set are available to [UC-10](02-software-requirements.md#uc-10-look-up-published-results).

## 7. PIM and PSM grouping

A PIM describes behavior or logical structure without a runtime. A PSM binds the design to protocols, nodes or a database.

| Group | Contents |
|---|---|
| PIM | Ten use cases and the business process; actor boundaries, fourteen domain classes, interaction diagrams and the three lifecycle controls; integrated communication, architecture, components, packages and design classes. |
| PSM | The browser, application server and database nodes; HTTPS and SQL paths; PostgreSQL tables, keys, revision checks and transaction locks. |

## References

- [Software requirements](02-software-requirements.md) and [analysis model](03-analysis-model.md).
- ISO/IEC/IEEE 42010:2022, *Software, systems and enterprise — Architecture description*.
- [arc42 architecture documentation template](https://arc42.org/overview).
- Hassan Gomaa, *Software Modeling and Design: UML, Use Cases, Patterns, and Software Architectures*, Cambridge University Press, 2011.
- PostgreSQL 16: [constraints](https://www.postgresql.org/docs/16/ddl-constraints.html), [explicit locking](https://www.postgresql.org/docs/16/explicit-locking.html) and [partial indexes](https://www.postgresql.org/docs/16/indexes-partial.html).
