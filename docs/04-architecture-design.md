# Architecture and detailed design

Use case traceability across documents: [00 · Use case traceability](00-brief-traceability.md#use-case-traceability).

This page turns the [analysis model](03-analysis-model.md) into an architecture and a class design.

## 1. From communication diagrams to architecture

Figure 1a groups links by subsystem: browser views, application services, file exchange and data store. Figures 1b–1f group the participating objects and their links by competition stage: event setup and entries, scorecards, rankings and matches, then correction, publication and lookup, and finally the live scoreboard. ScorecardControl serves both entry and review, but only review checks that the judge did not enter the card.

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

![Live scoreboard collaborations](../diagrams/design/integrated-communication-p6.png)

Figure 1f. Live scoreboard ([UC-11](02-software-requirements.md#uc-11-view-live-scores)).

![Preliminary architecture derived from shared participants](../diagrams/design/preliminary-architecture.png)

Figure 2. Preliminary architecture derived from shared participants. [Open image](../diagrams/design/preliminary-architecture.png).

## 2. Design decisions and transformations

| ID | Decision | Alternative considered | Rationale |
|---|---|---|---|
| DD-01 | One role-aware browser application calls one modular server. | One application per role. | A1, A2 and A3 work on the same cards and rankings, and A4 reads them. Separate applications would repeat the screens that show them; the server checks permissions anyway (DD-02). |
| DD-02 | The server checks the session, role, a Scorer's card assignment and the requested transition. | Trust screen controls. | A direct request must not bypass assignment or allow a judge to verify their own entry. |
| DD-03 | Lock the card and compare its expected revision. | Accept the last arrival. | One stale submission must not overwrite another person’s values. |
| DD-04 | Write the [BR-00](02-software-requirements.md#33-business-rules) audit row in the same transaction. | Write it after commit. | A failed audit write after commit would leave a change with no audit record. |
| DD-05 | Query the database when an authorized list opens or reloads. | Trust the last displayed list. | Other operators submit cards, verify them and publish versions while a list is open. A cached list would show work that is already done ([NFR-03](02-software-requirements.md#35-non-functional-requirements)). |
| DD-06 | Prepare the PDF, lock the event and recheck the preview's sources and publication state before publishing. | Publish the preview without rechecking; recheck sources only. | A correction or another publication can make the preview stale. If only sources were checked, confirming the same preview twice would reset a Qualification `publishedAt` or save a second Final version. Set `publishedAt`, save the snapshot and append the audit row in one transaction. Only A1 publishes, and only from sources a Judge has confirmed (DD-08), so verification and publication stay with different people ([BO-03](01-business-requirements.md#business-objectives)). |
| DD-07 | Use the selected version’s frozen rows and placing basis for lookup, PDF and CSV. | Recalculate from current scores. | If a correction changes the order, readers must still be able to explain the original places. |
| DD-08 | A Final ranking has no approval step. [UC-09](02-software-requirements.md#uc-09-publish-official-results) compiles it with [F-14](03-analysis-model.md#algorithm-specifications) and saves it as Official only when it is published, after rechecking that its sources are current: an Official Qualification version with its cutoff resolved, finalized contested matches and recorded byes. | A3 approves a Provisional Final ranking; move F-14 into M3; add A3 as a second actor of UC-09. | F-14 involves no judgement. A3 confirmed the qualification and contested match outcomes in [UC-06](02-software-requirements.md#uc-06-finalize-qualification-ranking) and [UC-07](02-software-requirements.md#uc-07-finalize-match-result), and A1 recorded the committee's byes in [UC-03](02-software-requirements.md#uc-03-prepare-scorecards); F-14 only derives places from those records. A second approval adds a state, a screen and another stale-version case but catches no error. Without this decision no use case makes the Final ranking Official. The DD-06 recheck already covers stale sources. |
| DD-09 | A match review flag from [UC-08](02-software-requirements.md#uc-08-correct-verified-score) is shown in the correction and publication previews; it blocks nothing. | Require the flag to be settled before publication. | A correction cannot reverse a finalized match ([SRS §2.4](02-software-requirements.md#24-assumptions-and-limitations)), so there is no action that settles the flag. A blocking flag would stop publication for no reason. |
| DD-10 | Access is checked by role; only Scorers have a per-card assignment. A1 and A3 are not assigned to events. | Assign each Results Manager and Judge to events. | A regional tournament has one judges' panel and one results office. Event assignment would need its own setup screen and test ([NFR-07](02-software-requirements.md#35-non-functional-requirements)) but protects against no risk in the business process. Card assignment and [BR-12](02-software-requirements.md#33-business-rules) cover wrong entry and self-verification. |
| DD-11 | ShootOffComparator orders two or more tied sides ([F-13](03-analysis-model.md#algorithm-specifications)) for both cutoff ties and match ties. | Keep F-13 in MatchScoringPolicy and repeat it in the ranking rules. | Book 3 Art. 12.5.2 has one shoot-off procedure. A cutoff tie can involve more than two entries, so the class takes N sides. One class avoids two copies of the same rule. |
| DD-12 | The cutoff shoot-off is recorded on the Official Qualification version; it orders tied entries without changing scores. Publication and Final compilation wait for `cutoffResolved`. | Keep the ranking Provisional until the tie is shot off. | Art. 12.5.2.1 holds the shoot-off after qualification results are official. Scores are already fixed, and nothing is published before the order is recorded, so a published version never changes. |
| DD-13 | Do not record the disk toss for ties that remain equal (Art. 12.5.1). | Store toss results for bracket placement. | Bracket placement is out of scope; the committee's pairings already reflect the toss. ARS only reports the shared rank. |
| DD-14 | Store `Event.ageClass` and check that each athlete's entries share one class. Do not check birth dates. | No class attribute; or store date of birth and compute eligibility. | Book 2 Art. 4.2 defines events by class, and results must show it. The committee approves eligibility, so storing birth dates adds personal data without a use. |
| DD-15 | In [F-14](03-analysis-model.md#algorithm-specifications) entries with equal one-arrow averages are separated only by the shoot-off of their losing match; entries still equal share a place, and entries without an average follow those with one in the same stage. Regulation averages are rounded to three decimals, halves up. | Break remaining ties by qualification rank; or leave forfeits unplaced. | Art. 12.6 (2026-08-15) puts shoot-off losers first and orders them by shoot-off average; it gives no other key, so ARS adds none. It does not say how to round an exact half; ARS rounds half up. An entry that lost without shooting still lost in that stage, so it stays in that group, after entries that shot. |
| DD-16 | Client/server in three tiers: browser client, application server, database server. Inside the server, boundary, coordinator, control and entity classes form layers that call downward only. | Clients that keep their own copy and synchronize later; or a browser that writes to the database directly. | Scores must have one authoritative copy. Copies kept on several devices could disagree about the same card, and a browser cannot be trusted to enforce DD-02. Downward-only layers keep a rule in one class instead of in every screen. |
| DD-17 | Every request from a browser is synchronous with a reply. The only exception is the scoreboard stream of DD-23, which carries no command. | Queue submissions and publications and process them later. | Each actor needs the committed result before the next step: A2 must know the card was saved (UC-04 step 4), and A1 needs the published version number (UC-09). A queue would hide that result. Whether synchronous handling meets the NFR-02 load is checked by the NFR-02 test; it has not been measured yet. |
| DD-18 | MatchControl calls the abstract MatchScoringPolicy; SetSystemPolicy and CumulativeScorePolicy implement it (Strategy pattern). The policy is chosen by division and event type. | One method in MatchControl with a branch per scoring method. | F-11 and F-12 differ in end count and in how the winner is decided. Separate classes can each be tested against one formula, and a rule change does not touch the match lifecycle in MatchControl. |
| DD-19 | Coordinators use files through IEntryFile and IExport (adapters) and read published rankings through IRankingRepository, which offers published queries only. | Coordinators parse CSV and query ranking tables directly. | The committee supplies the entry format and may change it; only the reader class then changes. Lookup cannot reach an unpublished version by mistake, which supports DD-07. |
| DD-20 | During an outage, scoring continues on the paper scorecards kept under [BR-13](02-software-requirements.md#33-business-rules); after recovery A2 reopens each card by number and types the missing values. The database server archives committed transactions continuously. | A second application server with database replication; or browsers that store scores offline and synchronize later. | A regional event runs for one or two days with one results office. Paper is already the record of score, so an outage delays results but loses no score. Failover would add a node to operate, and offline copies would break DD-16. Continuous archiving restores every committed transaction; with PostgreSQL this is WAL archiving. |
| DD-21 | RankingControl and MatchControl writes lock the event row, as correction and publication do. A substitution and card creation in UC-02 and UC-03 take the same lock, so a team cannot change while its match card is issued. The lock is taken before the command reads its inputs, and the inputs are rechecked under it. | Lock only the ranking or match row; or take no lock. | Found by the [concurrent task analysis](#concurrent-tasks) and exercised by S10. Without the lock, a ranking finalized while a correction commits could become Official from a value the correction replaced, and two judges finalizing one match could both read ReadyToFinalize. A ranking or match row lock would not stop a correction changing the cards they read. These writes run a few times per round and never take a card lock, so they do not queue Scorer submissions; their effect on NFR-02 is still to be confirmed by the NFR-02 test (DD-17). |
| DD-22 | One `Entry` class covers Individual, Team and Mixed Team; `Event.type` fixes how many athletes it holds (1, 3 or 2). | Specialize Entry into IndividualEntry, TeamEntry and MixedTeamEntry. | The three kinds share every attribute and association: cards, matches and rankings refer to an entry whatever its size. The subtypes would add no attribute. What differs is behaviour that depends on the event type: composition and substitution ([BR-03](02-software-requirements.md#33-business-rules), [BR-08](02-software-requirements.md#33-business-rules)) in EntryValidator, seeding (F-10) in SeedCalculator, and match scoring (F-11 to F-13) in the policies, which already read `Event.type`. |
| DD-23 | The server pushes scoreboard rows to open browsers over a server-sent event (SSE) stream. The stream is registered first and its first event carries all rows of the round, so no change falls between a snapshot and the stream; a reconnecting browser gets the same first event. After a request task commits a card change, it puts `cardChanged` on the ScoreFeedPublisher queue. The publisher takes one message at a time, reads the round, rebuilds its rows and sends those that differ. Events are numbered in send order; the browser applies them in that order, and the first event after a reconnect replaces every row. | Browsers poll every few seconds; or a WebSocket. | Viewers only receive, so a one-way stream is enough, and SSE runs over the same HTTPS connection. Polling by 300 boards would send about 100 requests a second at a 3-second interval, most returning nothing, during the same minutes as the NFR-02 peak ([NFR-13](02-software-requirements.md#35-non-functional-requirements)). Sending after commit keeps the stream out of the write transaction: a failed push cannot undo a score, and a rolled-back write is never shown. One publisher reading the round per message means each push reflects every commit before it. |
| DD-24 | LiveScoreboard calculates scoreboard rows from the current scorecards and keeps nothing; there is no live-score table. | Store a scoreboard table updated in each scoring transaction; or read published versions. | Saved values and statuses are already on the scorecards, so a second copy could disagree with them. Writing it inside each submission would lengthen the card transaction (NFR-02). Published versions exist only after the round is Official, too late for a live board ([BR-21](02-software-requirements.md#33-business-rules)). |

| Analysis artifact | Design transformation | Result |
|---|---|---|
| External and boundary classes | One command or query per screen; commands need a session, A4 queries do not. | Browser screens and server interfaces. |
| Entity diagram | Map ownership and versions to keys and constraints. | Design classes and database schema. |
| Three control statecharts | Guard scorecard, match and ranking transitions by role, state and the applicable Book 3 policy. | ScorecardControl, MatchControl and RankingControl. |
| [UC-04](02-software-requirements.md#uc-04-enter-scorecard), [UC-05](02-software-requirements.md#uc-05-verify-scorecard) and [UC-08](02-software-requirements.md#uc-08-correct-verified-score)–10 communications | Compare the expected revision on writes; separate correction, publication and retrieval. | Conflicting writes are rejected (DD-03). Earlier published versions remain readable (DD-06, DD-07). |

## 3. Design evaluation and improved architecture

The preliminary architecture (Figure 2) was evaluated against quality-attribute scenarios in the style of ATAM. The utility tree ranks each scenario by importance to the tournament and by difficulty for the design (H = high, M = medium, L = low). ARS has no availability requirement in the SRS; S5 and S6 derive from the paper scorecards that [BR-13](02-software-requirements.md#33-business-rules) already requires.

| Quality attribute | Refinement | Scenario | Importance, difficulty |
|---|---|---|---|
| Correctness | Concurrent writes to one card | S1 | H, H |
| Correctness | Publication after the sources change | S3 | H, H |
| Correctness | Correction concurrent with finalization | S10 | H, M |
| Security | Requests that bypass the screens | S2 | H, M |
| Reliability | Failure during publication | S4 | H, M |
| Availability | Server outage during an end | S5 | H, M |
| Availability | Recovery and re-entry after an outage | S6 | H, M |
| Performance | Peak submissions after an end | S7 | H, M |
| Performance | Many open scoreboards during the peak | S11 | M, M |
| Security | A viewer reaches a write or a download | S12 | H, L |
| Modifiability | World Archery rule change | S8 | M, L |
| Modifiability | New entry file format | S9 | M, L |

| Scenario | Problem found | Improvement |
|---|---|---|
| S1. Two [UC-04](02-software-requirements.md#uc-04-enter-scorecard) changes cite one revision ([IF-16](02-software-requirements.md#34-external-interfaces)). | One must lose; the two sets of arrows cannot merge. | DD-03 rejects the stale write for that card only. |
| S2. A judge tries to verify a card they entered, or A2 submits values to a card assigned to another Scorer ([NFR-07](02-software-requirements.md#35-non-functional-requirements)). | Neither request may be served. | DD-02 checks identity, role and card assignment at the server. |
| S3. A3 corrects a score after A1 previews a ranking ([NFR-01](02-software-requirements.md#35-non-functional-requirements)). | Releasing the stale preview would publish wrong figures. | DD-06 compares the ranking version and its sources under the event lock and rejects the preview. |
| S4. PDF rendering or the publication transaction fails ([NFR-08](02-software-requirements.md#35-non-functional-requirements)). | A reader must not see a partial publication. | Render before commit. Roll back the snapshot, timestamp and audit row together; the prior published version remains available. |
| S5. The application server or the venue network fails during a qualification end. | Scorers cannot reach ARS, but shooting must continue. | Paper scorecards kept under [BR-13](02-software-requirements.md#33-business-rules) remain the record of score. No score depends on the server being up (DD-20). |
| S6. Service returns after S5. | Some cards are Draft, some Submitted, and some replies were lost; a retry must not duplicate a submission. | A2 reopens each card by number in [UC-04](02-software-requirements.md#uc-04-enter-scorecard); its status and revision show what was committed ([NFR-09](02-software-requirements.md#35-non-functional-requirements)). Missing values are typed from paper. A card kept only on two paper copies is verified under [F-06](03-analysis-model.md#algorithm-specifications). Continuous WAL archiving restores the database to its last commit (DD-20). |
| S7. 300 valid submissions arrive in the minutes after an end ([NFR-02](02-software-requirements.md#35-non-functional-requirements)). | p95 must stay within 2 seconds; one shared lock would queue every Scorer. | A submission locks only its own card row (DD-03) and runs in its own request task (Figure 4). Only correction, publication, the ranking and match commands of A3, and substitution and card creation by A1, take the event lock (DD-06, DD-21); each runs a few times per round. The NFR-02 test has not been run yet (DD-17). |
| S8. World Archery changes a match scoring or shoot-off rule. | A rule repeated in several controls would need several edits. | Change one MatchScoringPolicy strategy (DD-18) or ShootOffComparator (DD-11). RankingCalculator alone holds the [F-07](03-analysis-model.md#algorithm-specifications)–09 key. Lifecycle controls and screens stay unchanged. |
| S9. The committee changes the entry file format. | Parsing spread across coordinators would need several edits. | Only EntryFileReader behind IEntryFile changes (DD-19). |
| S10. A3 finalizes a Qualification ranking or a match while another judge applies a [UC-08](02-software-requirements.md#uc-08-correct-verified-score) correction to a card it counts. | Whichever commits second must not act on what the first replaced. | Both take the event lock before reading (DD-21), so one waits for the other. If finalization commits first, the correction sees an Official ranking and starts the next version, or flags the finalized match for review. If the correction commits first, finalization reads the corrected card: a ranking whose inputs changed is rejected until it is recomputed; a match is decided from the corrected scores. |
| S11. 300 scoreboards are open while 300 submissions arrive ([NFR-13](02-software-requirements.md#35-non-functional-requirements)). | Building rows inside the submission would slow every Scorer; polling would add load at the same moment. | The submission only queues `cardChanged` after commit. ScoreFeedPublisher reads the round once per message, rebuilds its rows and writes the changed ones to every open stream of the round (DD-23, DD-24). A slow stream is dropped and reconnects to the current rows. The NFR-13 test has not been run yet. |
| S12. A viewer without an account sends a write request or asks for a PDF ([NFR-07](02-software-requirements.md#35-non-functional-requirements)). | Opening the scoreboard to the public must not open the other endpoints. | Only sign-in, the scoreboard stream and the published-ranking list and detail accept a request without a session. Export and every write still require one, and export also requires A1 (DD-02). The scoreboard payload carries only the fields of [BR-22](02-software-requirements.md#33-business-rules). |

A sensitivity point is a design property that one quality attribute depends on. A tradeoff point is a property that helps one attribute and hurts another.

| Point | Kind | Attributes and scenarios | Effect |
|---|---|---|---|
| Scope of the lock a write takes: card row or event row | Sensitivity, tradeoff | Correctness (S1, S3), performance (S7) | A wider lock rejects more stale writes but queues more requests. Locking the card for scoring and the event only for the rare A1 and A3 commands keeps both. |
| One application server and one database node | Sensitivity | Availability (S5, S6), correctness (S1) | A single node is a single point of failure. Paper scorecards cover the outage instead of a second write copy. |
| One authoritative copy with synchronous replies (DD-16, DD-17) | Tradeoff | Correctness, auditability (S1, S4) versus availability (S5) | Offline clients would keep working during an outage, but two copies of one card could disagree. ARS keeps one copy and relies on paper. |
| Rendering the PDF before taking the event lock | Tradeoff | Performance of publication versus freshness (S3, S4) | The lock is held only for the recheck and commit. If the sources change after rendering, the recheck rejects the preview and the PDF is discarded. |
| Pessimistic card lock with revision check | Tradeoff | Correctness (S1) versus usability ([NFR-09](02-software-requirements.md#35-non-functional-requirements)) | The second writer is rejected and must reload, rather than having values merged silently. |
| Number of request task instances and pooled database connections | Sensitivity | Performance (S7) | Too few instances queue submissions behind each other; more instances than connections leave instances waiting on the pool. Both are sized together and checked by the NFR-02 test. |
| Pushing scoreboard rows after commit (DD-23) | Tradeoff | Performance (S7, S11) versus freshness | The write transaction stays short, but a board lags by the queue delay and shows nothing new while reconnecting; the first event after reconnecting brings it up to date. |

The chosen style was compared with two alternatives against the same scenarios.

| Style | Consistency (S1, S3) | Availability (S5, S6) | Modifiability (S8, S9) | Operations and team cost | Verdict |
|---|---|---|---|---|---|
| Three-tier client/server with a layered modular monolith on the server (chosen, DD-16) | One database transaction covers the change, the recheck and the audit row. | One node; paper scorecards cover outages. | Rules sit in strategy and calculator classes behind interfaces. | One deployable unit and one database; fits a student team and a volunteer results office. | Chosen. |
| Layered monolith without module boundaries | Same transaction guarantees. | Same as the chosen style. | Rules leak into screens and controls; S8 touches several classes. | Same cost. | Rejected: loses the modifiability of S8 and S9 for no gain. |
| Modular services (scoring, ranking, publication as separate services) | Publication spans services, so the recheck needs a saga or distributed lock. Audit rows are written in several databases. | Each service can fail alone; the ranking service still needs scoring data. | Each service changes independently. | Several deployables, a message broker and monitoring at a one-day event. | Rejected: weakens S3 and S4 for availability that paper already provides. |

![Improved architecture with guarded writes and atomic release](../diagrams/design/improved-architecture.png)

Figure 3. Improved architecture: the subsystems of Figure 2 with the checks found by the evaluation and the lock and audit constraints as notes. [Open image](../diagrams/design/improved-architecture.png).

### Concurrent tasks

COMET structures the improved architecture into concurrent tasks. A task is an active object with its own thread of control; every other object is passive and runs in the task that calls it. Each candidate below was tested against Gomaa's task structuring criteria: I/O tasks, internal tasks (periodic, demand driven, control, user interaction) and task clustering.

![Concurrent task architecture](../diagrams/design/task-architecture.png)

Figure 4. Concurrent tasks on the three nodes, their messages and the shared data. [Open image](../diagrams/design/task-architecture.png).

| Candidate | Criterion | Result | Reason |
|---|---|---|---|
| Each operator's screens | User interaction task, event driven by operator input | ResultsManagerSession, ScorerSession, JudgeSession: one instance per signed-in user | Operators work independently and at the same time; each user's actions are sequential. ScorerSession has the most instances, at the end of each end (S7). |
| Each open scoreboard | User interaction task, event driven by pushed rows | ViewerSession: one instance per open board | A board waits for rows instead of operator input. It needs no sign-in (BR-22). |
| Handling an HTTPS request | Demand driven task, multiple instances | RequestHandler: one instance per request in progress, from a bounded worker pool | Requests from different operators depend on each other only through shared data. A single task would queue 300 submissions one behind another (NFR-02). |
| CommandGateway, coordinators, policies, repositories | Sequential clustering | Passive objects in the request task | Each runs only when the previous one calls it, and the caller waits for the result. Separate tasks would add handovers and no parallelism. |
| ScorecardControl, RankingControl, MatchControl | Control task: rejected | Passive objects in the request task | Each card, ranking and match has its own state, stored in the database. A control task would keep that state in server memory, outside the transaction. The row lock gives the same one-event-at-a-time order per object (DD-03, DD-21). |
| EntryFileReader, ResultExportWriter | Demand driven I/O, clustered | Passive objects in the request task | Files are read or written only when A1 uploads or downloads; no device sends input on its own. |
| Publication and ranking calculation | Separate task fed by a queue: rejected | Run in the request task | A1 needs the published version in the reply (DD-17). |
| Sending scoreboard rows | Event driven task fed by a queue | ScoreFeedPublisher: one task | No actor waits for the push, so it can leave the request task. One task keeps the rows of each round in revision order (DD-23). |
| Worklist refresh | Periodic task: rejected | None | Lists are queried when opened or reloaded (DD-05); NFR-03 measures reloads. |
| Database access | Demand driven task, multiple instances | PostgreSQL backend: one process per pooled connection | Provided by PostgreSQL, not written in ARS. |
| WAL archiving | Event driven task | PostgreSQL archiver | Runs on each completed WAL segment, with no ARS request (DD-20). |

Requests from session tasks are synchronous with a reply (DD-17). A session task sends one HTTPS request and waits; a lost reply is resolved by reopening the card (S6). A request task sends SQL over one pooled connection and opens one transaction per write command. Request task instances never message each other: they share data only through the database. Two messages are asynchronous (DD-23): a request task puts `cardChanged` on the ScoreFeedPublisher queue after its transaction commits, and the publisher streams rows to ViewerSession tasks. Neither sender waits for a reply. The publisher reads the round through the connection pool like a request task.

| Shared data | Concurrent writers | Mutual exclusion |
|---|---|---|
| One scorecard row | ScorerSession (save draft, submit); JudgeSession (verify, return, hold, release, decided value) | Card lock and revision check (DD-03). |
| Event row, with its rankings, matches, team members and published versions | JudgeSession (ranking, match, correction); ResultsManagerSession (publication, substitution, card setup) | Event lock (DD-06, DD-21). |
| `audit_entry` | Every write | Insert-only, in the writer's transaction (DD-04); no lock. |
| Published ranking versions | None; LookupCoordinator only reads | Frozen at publication; readers see committed data. |
| ScoreFeedPublisher queue | Every RequestHandler instance that commits a card change | Queue monitor; producers never wait for the publisher. |
| Connection pool | Every RequestHandler instance and ScoreFeedPublisher | Pool monitor; a request waits while every connection is lent. |

The analysis found one gap in the evaluated design. Correction and publication took the event lock, but the A3 ranking and match commands took none, although they read cards that a correction changes and write the rows that publication rechecks. DD-21 extends the event lock to them; S10 checks both commit orders.

## 4. Architecture views

Each view below answers questions from particular stakeholders, following the viewpoint idea of ISO/IEC/IEEE 42010.

| View | Stakeholders | Questions answered | Model kind | Decisions |
|---|---|---|---|---|
| Logical and structural | Development team | Which components and classes exist, what each depends on, and where rules and permissions are enforced. | UML component, package and class diagrams | DD-01, DD-02, DD-11, DD-16, DD-18, DD-19, DD-24 |
| Dynamic | Development team; Results Manager (A1) | How a write is locked, checked, audited and committed, and what happens when a correction or another publication changes the sources after A1 has seen the preview. | UML design-level sequence diagrams | DD-03, DD-04, DD-06, DD-08, DD-17, DD-23 |
| Deployment | Organizing committee; data custodian; development team | Where each part runs, which node reaches the database, and what A1–A4 and a venue screen need to connect. | UML deployment diagram | DD-01, DD-16, DD-23 |

### Logical and structural view

The browser uses separate interfaces for sessions, commands, published ranking queries and the score feed. The server checks access and calls the file adapters or ranking repository. Calculation policies return figures; only the authorized control accepts them.

![Logical component dependencies](../diagrams/design/components.png)

Figure 5. Logical component dependencies. [Open image](../diagrams/design/components.png).

![Logical packages and their member classes](../diagrams/design/packages.png)

Figure 6. Package diagram for the ARS system. [Open image](../diagrams/design/packages.png).

![Domain entities](../diagrams/design/design-classes-p1.png)

Figure 7. Domain entities. [Open image](../diagrams/design/design-classes-p1.png).

![Controls and calculation policies](../diagrams/design/design-classes-p2.png)

Figure 8. Controls and calculation policies. [Open image](../diagrams/design/design-classes-p2.png).

![Boundaries and interfaces](../diagrams/design/design-classes-p3.png)

Figure 9. Boundaries and interfaces. [Open image](../diagrams/design/design-classes-p3.png).

### Dynamic view

Figures 10 and 11 refine two analysis interactions to design level: real design classes and operations, the repositories that issue SQL, and the transaction boundary. Figure 10 shows the card lock and revision check of [UC-04](02-software-requirements.md#uc-04-enter-scorecard) (DD-03, DD-04); after the commit it signals ScoreFeedPublisher (DD-23). Figure 11 shows [UC-09](02-software-requirements.md#uc-09-publish-official-results): the PDF is rendered first, then the event lock, the recheck of the preview's sources, the save and the audit row commit together (DD-06). The [UC-09 publication interaction](03-analysis-model.md#uc-09-publish-official-results) gives the same flow at analysis level.

![UC-04 submit scorecard at design level](../diagrams/design/design-sequence-uc04-submit.png)

Figure 10. Design sequence for submitting a scorecard: card lock, revision check and audit in one transaction, then the live-scoreboard signal. [Open image](../diagrams/design/design-sequence-uc04-submit.png).

![UC-09 publish results at design level](../diagrams/design/design-sequence-uc09-publish.png)

Figure 11. Design sequence for publishing results: PDF first, then event lock, recheck, save and audit in one transaction. [Open image](../diagrams/design/design-sequence-uc09-publish.png).

### Deployment view

Figure 12 places the browser, application server and database server. Only the application server reaches the database. A venue screen is a browser client showing the scoreboard; it uses the same HTTPS path, with the SSE stream of DD-23. Figure 4 shows the tasks that run on each node.

![Browser, application server and database server](../diagrams/design/deployment.png)

Figure 12. Browser, application server and database server. [Open image](../diagrams/design/deployment.png).

## 5. Detailed class specifications

Figures 7–9 give full signatures. Operations take identifiers (`EventId`, `EntryId`, `MatchId`, `CardId`, `RoundId`), versioned references (`CardRef`, `RankingRef`) or value objects (`CardValues`, `ShootOffSide`); none passes or returns a domain entity, so a caller cannot change an entity outside its control.

### Use-case coordinators

| Signature | Purpose |
|---|---|
| `EventConfigCoordinator.saveEvent`, `reviseEvent`, `openEvent` | Save the event as Draft with its rounds: division, gender, age class, event type, substitution deadline, distance, number of ends and arrows per end. Book 3 supplies the scoring rules. `reviseEvent` repeats the duplicate check, excluding the event itself, and revalidates a Draft; `openEvent` requires a substitution deadline for a Team or Mixed Team event, then moves the Draft to Open. |
| `EntryCoordinator.checkEntries`, `saveEntries`, `substitute` | Report row errors before saving, and repeat the checks when saving. For a substitution, take the event lock, then check the outgoing member, the replacement and the Team Manager’s written notice before changing the team members. |
| `ScorecardSetupCoordinator.loadRound`, `recordPairings`, `recordBye`, `createCards` | Record the committee's supplied pairings through MatchControl as Paired matches. Assign a target butt, position, detail and scorer to each entry in the round or match; ScorecardControl issues each numbered card. An official bye needs the committee's bye notice and advances without a card. `createCards` takes the event lock before it reads the issued cards. |
| `CorrectionCoordinator.preview`, `apply` | Preview the affected rankings and match outcomes. On judge approval, recheck the preview under the event lock. If the sources changed, reject the correction. Otherwise record each change with its reason and old and new values, update affected rankings and flag affected finalized matches for review. |
| `PublicationCoordinator.preview`, `publish` | Preview the Official cutoff-resolved Qualification or compile Final under [F-14](03-analysis-model.md#algorithm-specifications). Show the placing basis and any review flags. Under the event lock, recheck the sources and publication state (Qualification still unpublished or latest Final unchanged). Save the approved snapshot, PDF and publication time together on the existing Qualification or next Official Final version (DD-06, DD-08). |
| `LookupCoordinator.find`, `detail`, `export` | `LookupCriteria` requires an event and a kind (Qualification or Final). Return only published versions of that pair. A1 and A4 can read the selected `RankingView`. The server requires A1 for export, even for a direct request. |
| `LiveScoreCoordinator.subscribe`, `cardChanged`, `unsubscribe` | Register a stream for a round and send all its rows as the first event. On `cardChanged` read the round, rebuild its rows and send the changed ones to the round's open streams (DD-23). `unsubscribe` runs when the stream closes. No session is needed and nothing is written. |

### Lifecycle controls

ScorecardControl checks role and card assignment. Each write compares `expectedVersion` with the stored revision under the card lock. Reassignment does not change the identity of the scorer who submitted the card. RankingControl and MatchControl writes run under the event lock (DD-21).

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
| `issue` | A1 in [UC-03](02-software-requirements.md#uc-03-prepare-scorecards); valid placement; no card yet for the entry in the round or match. | Create the numbered card as NotEntered, assigned to the Scorer. |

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
| `open` | A3; Ready, Scoring, ReadyToFinalize or Bye. | Show the contestants and cards, or just the advancing entry for a Bye. Reject other states without changing the match. |
| `recordForfeit` | A3; Ready or Scoring; both cards issued; winner is a contestant. | Move to ReadyToFinalize and finalize the confirmed forfeit in the same transaction. Do not invent scores for unplayed ends. |
| `recordTieEnds` | A3; ReadyToFinalize; both verified scores tie. | Record ends only for sides that shot. ShootOffComparator resolves absence at the announcement under [F-13](03-analysis-model.md#algorithm-specifications); it does not call `recordForfeit` again. |
| `recordPairing` | A1 in UC-03; the pairing names one or two entries of the event. | Create the Match as Paired. |
| `recordBye` | A1 in UC-03; Paired with one supplied entry; committee bye notice given. | Set status and outcome Bye, the winner and the bye notice reference; no cards. |
| `markReady` | A1 in UC-03; Paired; both contestants' cards issued. | Ready. |
| `finalize` | A3; ReadyToFinalize; a confirmed forfeit or two verified cards and any required shoot-off determine a winner. | Recheck the state and result under the event lock. Record the outcome and winner once and set Match.status to Finalized. |
| `readOutcomes` | A3 previews a correction in [UC-08](02-software-requirements.md#uc-08-correct-verified-score). | Return the recorded outcomes of the affected matches without changing them or setting any flags. |
| `flagForReview` | A3 approves a correction affecting a Finalized match and the preview is still current under the event lock. | Set `reviewRequired` on the match. Keep the status, outcome and winner unchanged. The flag appears in correction and publication previews and does not block publication (DD-09). |

Publication is a coordinator operation, not a fourth lifecycle. For Qualification, [UC-09](02-software-requirements.md#uc-09-publish-official-results) selects the Official version from [UC-06](02-software-requirements.md#uc-06-finalize-qualification-ranking) once its cutoff is resolved. For Final, UC-09 compiles the rows from current Official sources; review flags are shown but block nothing (DD-09). Publication sets `publishedAt` on that version; lookup ignores versions without it.

### Validators and calculation policies

| Class | Operation | Purpose |
|---|---|---|
| RuleValidator | `validate`, `checkOpen` | Check event settings and positive round dimensions; `checkOpen` requires a substitution deadline for a Team or Mixed Team event. Scoring method, thresholds and tie order come from Book 3, not user settings. |
| EntryValidator | `validate`, `checkSubstitution` | Check identifiers, team composition and that each athlete's entries share one age class ([BR-02](02-software-requirements.md#33-business-rules), [BR-03](02-software-requirements.md#33-business-rules)). For a substitution the outgoing athlete must be a current member and the team must still meet BR-03 after the swap. Before the team’s first match-play card exists, a replacement must have shot Qualification for the same Member Association and division. Compare the Team Manager’s written notice time with `Event.substitutionDeadline` (Art. 11.4.5; [BR-08](02-software-requirements.md#33-business-rules)). |
| AssignmentValidator | `check`, `checkPairings`, `checkBye` | Reject duplicate target butt and position in the same detail, a position outside its detail (A and B in AB; C and D in CD), mismatched entries and cards for a bye. A pairing must name entries of the event; a bye needs the committee's bye notice, otherwise a single-entry pairing is incomplete. |
| AuthorizationPolicy | `mayVerify` | Check role and original enterer. Reassignment cannot authorize self-verification. |
| ScoreCalculator | `calculate`, `reconcile` | Score arrows and total regular ends ([F-01](03-analysis-model.md#algorithm-specifications)–04). A judge-initialled forfeited arrow retains its value but counts as M. Reconcile electronic and paper scorecards under [F-05](03-analysis-model.md#algorithm-specifications); for two paper scorecards use [F-06](03-analysis-model.md#algorithm-specifications). |
| RankingCalculator | `rank` | Order verified qualification scores by the distance-specific counts ([F-07](03-analysis-model.md#algorithm-specifications)–09). Equal keys share a rank; a tie across the cutoff needs a shoot-off. |
| SeedCalculator | `seed` | Sum the three highest eligible totals for a Team, or the highest eligible man and woman for a Mixed Team ([F-10](03-analysis-model.md#algorithm-specifications)). Mark a short team rather than inventing a seed. |
| MatchScoringPolicy | `decide` | Choose the policy by division and event type ([F-11](03-analysis-model.md#algorithm-specifications)–12). A tie goes to ShootOffComparator. |
| ShootOffComparator | `compare` | Order two or more tied sides by shoot-off score, then closest-to-centre order; repeat for sides still tied; an absent side forfeits ([F-13](03-analysis-model.md#algorithm-specifications); DD-11). Used by RankingControl and MatchControl. |
| SetSystemPolicy | `decide` | Award 2 set points for a won end and 1 to each contestant for a tied end. The winning threshold is 6 for Individual or 5 for Team and Mixed Team ([F-11](03-analysis-model.md#algorithm-specifications)). |
| CumulativeScorePolicy | `decide` | Compare scores over five ends for Individual or four for Team and Mixed Team ([F-12](03-analysis-model.md#algorithm-specifications)). |
| FinalRankingCalculator | `compile` | Use medal matches for places 1–4. Rank other eliminated entries by stage and one-arrow average of regulation arrows, rounded to three decimals. Among equal averages, shoot-off losers rank higher by shoot-off average; remaining equals share a place, and entries without an average follow (DD-15). Use Qualification rank for non-advancers; a disqualified entry has no place ([F-14](03-analysis-model.md#algorithm-specifications)). |
| ImpactAnalyzer | `analyze`, `recheck` | Trace counted cards and changes in team seed contributors. Identify affected Qualification rankings, outdated published Final versions and finalized matches to flag. Before applying [UC-08](02-software-requirements.md#uc-08-correct-verified-score), compare the arrows, ranking versions and matches with the preview. |
| LiveScoreboard | `build` | Make the rows of one round from the latest saved values and statuses of its cards ([BR-21](02-software-requirements.md#33-business-rules)). In the Qualification Round: one row per card with running total, the two counts of [F-07](03-analysis-model.md#algorithm-specifications) for the distance and a provisional place by that key. In a Match Play round: one row per match with set points or running score and no place. "Awaiting the Judge" marks a Submitted card. The place is for display only (DD-24). |

### Domain classes

| Class | Key operations | Effect |
|---|---|---|
| Tournament | `covers` | Supplies the tournament name, venue and dates for the results header. |
| Event | `revise`, `open` | Groups entries and rounds for one division, gender, age class and event type. |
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
| IScoreFeed | LiveScoreCoordinator |
| ISession | SessionService |
| IEntryFile | EntryFileReader |
| IExport | ResultExportWriter |
| IRankingRepository | Ranking repository (published queries only) |

For a published version, `RankingRef` identifies the ranking by ID and gives the event, kind, version number and publication time. `RankingView` pairs that reference with the saved public rows, including status-only entries and each ranked entry’s placing basis. Neither lookup nor export reads current scorecards to reconstruct a placing.

## 6. Database design

Figure 13 maps the fourteen domain classes to tables. Two link tables represent team membership and counted scorecards. A separate audit table records committed changes.

![PostgreSQL tables, keys and constraints](../diagrams/design/database-schema.png)

Figure 13. PostgreSQL tables, keys and constraints. [Open image](../diagrams/design/database-schema.png).

| Tables | Keys and integrity boundary |
|---|---|
| `tournament`, `event`, `round` | Each event belongs to a tournament; each round belongs to an event. `event.age_class` is one of Open, U21, U18, U15 or 50+; `event.substitution_deadline` holds the Art. 11.4.5 deadline. Positive distance, end count and arrows per end define the round. |
| `member_association`, `athlete` | Each athlete references the registering Member Association. |
| `entry`, `entry_member` | An entry belongs to an event. The link key is `(entry_id, athlete_id)`. EntryValidator checks member count, eligibility and substitution timing. The membership change and written notice time are audited. |
| `match` | A round and match number identify the pairing within that round. A match is created Paired from the supplied pairing. A contested match has two distinct entries; a bye has one and keeps the committee's `bye_notice`. The winner must be one of them. `review_required` does not overwrite a finalized outcome. |
| `user`, `scorecard` | A numbered card identifies a round, entry, scorer, optional match and its target butt, detail and position, unique within the round. Positions A and B belong to detail AB, C and D to CD. The server checks role and assignment; verifier and original enterer must differ. A revision protects against stale writes. Signed original evidence supports [F-05](03-analysis-model.md#algorithm-specifications)/F-06. |
| `end`, `arrow`, `correction` | An end belongs to exactly one owner: a card, or the tied ranking row for a cutoff shoot-off. Each arrow belongs to an end. Values, forfeiture, judge initials and closest rank are stored on the arrow itself, because the audit log does not count as scoring evidence. Each approved correction references the arrow and its judge. |
| `ranking`, `ranking_entry`, `ranking_entry_card` | `(event_id, kind, version)` is unique; equal ranks are valid. Links identify the counted card revisions. A Final version references its source Qualification version. Publication freezes `ranking.snapshot`, `published_at` and `pdf` together. A correction creates a new version rather than editing a publication. |
| `audit_entry` | Append-only [BR-00](02-software-requirements.md#33-business-rules) evidence. Write with the domain change or roll both back. |

SQL statements quote reserved identifiers such as `"user"` and `"end"`. The card’s computed total, counts, end totals and set points are derived from scoring evidence; ranking rows store snapshot figures. Only Official versions with `published_at` set are available to [UC-10](02-software-requirements.md#uc-10-look-up-published-results).

`ranking.snapshot` (JSONB) stores the public rows as reviewed, including the rule version and the reason for each place. Qualification rows keep totals, applicable countback values and any cutoff shoot-off order. Final rows keep the medal result, the nonqualifier’s Qualification place or the elimination stage and losing-match figures (F-14). For an elimination, save the regulation average rounded to three decimals, whether the entry lost a shoot-off, and the shoot-off sum and arrow count for exact comparison. No arrows means no average, not zero. A status-only row keeps the status without a rank or total.

## 7. PIM and PSM grouping

A PIM describes behavior or logical structure without a runtime. A PSM binds the design to protocols, nodes or a database. The server framework and programming language have not been chosen; the PSM below fixes only what the design already depends on: HTTPS with JSON requests, the three nodes of Figure 12, and PostgreSQL 16 (Figure 13).

| Group | Figures | Classification basis |
|---|---|---|
| PIM | [Context](../diagrams/analysis/context.png)–[Boundaries](../diagrams/analysis/external-boundary-classes.png) | The context and boundary classes identify users and their points of contact with ARS. |
| PIM | [Use cases](../diagrams/requirements/use-case.png)–[Correction and publication](../diagrams/requirements/business-process-p2.png) | The use cases and activity diagrams describe the work of the four actors. |
| PIM | [Entities](../diagrams/analysis/entity-classes.png) | The entity model describes competition data and relationships before mapping them to tables. |
| PIM | [Control hierarchy](../diagrams/analysis/control-classes.png) | The hierarchy groups classes by responsibility. |
| PIM | [UC-01 sequence](../diagrams/analysis/sequence/UC-01-configure-event.png)–[UC-11 communication](../diagrams/analysis/communication/UC-11-view-live-scores.png) | Sequence and communication diagrams show how objects collaborate in all eleven use cases. |
| PIM | [Scorecard](../diagrams/analysis/state/scorecard.png)–[Ranking](../diagrams/analysis/state/ranking.png) | The scorecard, match and ranking lifecycles specify business events and guards. |
| PIM | [Integrated communication](../diagrams/design/integrated-communication-p1.png)–[Preliminary architecture](../diagrams/design/preliminary-architecture.png) | Shared participants and messages define the preliminary subsystems. |
| PIM | [Packages](../diagrams/design/packages.png)–[Boundaries and interfaces](../diagrams/design/design-classes-p3.png) | Packages, components and design classes specify logical dependencies and contracts. |
| PSM | [Improved architecture](../diagrams/design/improved-architecture.png) | The improved design specifies SQL row locks (`SELECT … FOR UPDATE`) and transaction boundaries. |
| PSM | [Concurrent tasks](../diagrams/design/task-architecture.png) | Tasks run on three nodes and use HTTPS, SSE, PostgreSQL connections and WAL archiving. |
| PSM | [Submit](../diagrams/design/design-sequence-uc04-submit.png)–[Publish](../diagrams/design/design-sequence-uc09-publish.png) | The design sequences show SQL locks, audit writes and commit order in UC-04 and UC-09. |
| PSM | [Deployment](../diagrams/design/deployment.png) | The deployment diagram assigns processes and protocols to runtime nodes. |
| PSM | [Database schema](../diagrams/design/database-schema.png) | The physical schema defines PostgreSQL tables, keys and constraints. |

Each PIM element maps to a platform mechanism that any server framework must provide. The mapping to framework classes will be added when the team chooses one.

| PIM element | Platform mechanism | Notes |
|---|---|---|
| Boundary class (ScoreEntryUI, PublicationUI, …) | Browser page calling the REST endpoints below | Requests and responses carry identifiers and values, never stored records. |
| ICommand, CommandGateway | One HTTPS endpoint per command, behind session authentication | The server checks the role and card assignment on every request (DD-02). |
| Coordinator and state dependent control | Server code that opens one database transaction per write command (UnitOfWork in Figures 10 and 11) | Publication renders the PDF before the transaction, then runs the locked recheck inside it (DD-06). |
| Algorithm and business-logic classes | Stateless server code | MatchScoringPolicy strategies are selected by division and event type (DD-18). |
| Entity class | PostgreSQL table of Figure 13 | The `revision` column is compared with `expectedVersion` from the `If-Match` header. |
| Card lock, event lock | `SELECT … FOR UPDATE` on the `scorecard` or `event` row | Held until commit or rollback. The event lock covers correction, publication, the ranking and match commands, substitution and card creation (DD-03, DD-06, DD-21). |
| AuditEntry | `INSERT INTO audit_entry` inside the caller's transaction | An audit row cannot commit without its change (DD-04). |
| IEntryFile, IExport | CSV reader and PDF/CSV writer modules | Replaceable without touching coordinators (DD-19). |
| IRankingRepository | Require `status = 'Official'` and `published_at IS NOT NULL` for list, detail and export. | Filter the list by event and kind. Fetch the selected snapshot by ranking ID, never by the latest version (DD-19, DD-07). |
| IScoreFeed | A `text/event-stream` response over HTTPS; the first event holds all rows, later events the changed rows | Events carry a sequence number in send order; the browser applies them in order and replaces all rows on the first event (DD-23). |

Writes send the card or ranking revision in `If-Match`. A stale revision returns 409 Conflict, a failed role or assignment check 403 Forbidden, and invalid values 422 Unprocessable Content with the issues listed.

| Use case | Method and path | PIM operation | Main responses |
|---|---|---|---|
| Sign-in | `POST /api/session` | `SessionService.login` | 200, 401 |
| [UC-01](02-software-requirements.md#uc-01-configure-event) | `POST /api/tournaments/{tournamentId}/events`; `PUT /api/events/{eventId}`; `POST /api/events/{eventId}/open` | `EventConfigCoordinator.saveEvent`, `reviseEvent`, `openEvent` | 200, 201, 409, 422 |
| [UC-02](02-software-requirements.md#uc-02-record-entries) | `POST /api/events/{eventId}/entries/check`; `POST /api/events/{eventId}/entries`; `POST /api/entries/{entryId}/substitutions` | `EntryCoordinator.checkEntries`, `saveEntries`, `substitute` | 200, 201, 422 |
| [UC-03](02-software-requirements.md#uc-03-prepare-scorecards) | `GET /api/rounds/{roundId}`; `POST /api/rounds/{roundId}/matches`; `POST /api/rounds/{roundId}/scorecards`; `POST /api/matches/{matchId}/bye` | `ScorecardSetupCoordinator.loadRound`, `recordPairings`, `createCards`, `recordBye` | 200, 201, 409, 422 |
| [UC-04](02-software-requirements.md#uc-04-enter-scorecard) | `GET /api/scorecards/{cardNo}`; `PUT /api/scorecards/{cardNo}/draft`; `POST /api/scorecards/{cardNo}/submit` | `ScorecardControl.saveDraft`, `submit` | 200, 403, 409, 422 |
| [UC-05](02-software-requirements.md#uc-05-verify-scorecard) | `POST /api/scorecards/{cardNo}/verify`, `/return`, `/hold`, `/release`; `PUT /api/scorecards/{cardNo}/arrows/{arrowNo}` | `ScorecardControl.verify`, `returnCard`, `hold`, `release`, `enterDecidedValue` | 200, 403, 409, 422 |
| [UC-06](02-software-requirements.md#uc-06-finalize-qualification-ranking) | `POST /api/events/{eventId}/qualification`; `POST /api/rankings/{rankingId}/finalize`; `POST /api/rankings/{rankingId}/cutoff` | `RankingControl.compute`, `finalize`, `recordCutoff` | 200, 409, 422 |
| [UC-07](02-software-requirements.md#uc-07-finalize-match-result) | `GET /api/matches/{matchId}`; `POST /api/matches/{matchId}/shoot-off`, `/forfeit`, `/finalize` | `MatchControl.open`, `recordTieEnds`, `recordForfeit`, `finalize` | 200, 409, 422 |
| [UC-08](02-software-requirements.md#uc-08-correct-verified-score) | `POST /api/corrections/preview`; `POST /api/corrections` | `CorrectionCoordinator.preview`, `apply` | 200, 409, 422 |
| [UC-09](02-software-requirements.md#uc-09-publish-official-results) | `POST /api/events/{eventId}/rankings/preview`; `POST /api/events/{eventId}/rankings/publish` | `PublicationCoordinator.preview`, `publish` | 200, 409, 503 when the export fails |
| [UC-10](02-software-requirements.md#uc-10-look-up-published-results) | `GET /api/rankings?event={eventId}&kind={kind}`; `GET /api/rankings/{rankingId}`; `GET /api/rankings/{rankingId}/export?format=pdf\|csv` | `LookupCoordinator.find`, `detail`, `export` | 200 (list may be empty), 422 invalid criteria, 404 unknown or unpublished ID; export 401 without a session, 403 for non-A1 |
| [UC-11](02-software-requirements.md#uc-11-view-live-scores) | `GET /api/rounds/{roundId}/live` (`text/event-stream`) | `LiveScoreCoordinator.subscribe`; `unsubscribe` when the stream closes | 200, 404 |

## References

- [Software requirements](02-software-requirements.md) and [analysis model](03-analysis-model.md).
- World Archery, Book 3: Target Archery, [version 2026-01-27](https://extranet.worldarchery.sport/documents/index.php/Rules/Rule_Book_versions/2026-01-27/EN-Book_3_-_2026-01-27_Version.pdf) and [differences 2026-08-15](https://extranet.worldarchery.sport/documents/index.php/Rules/Rule_Book_versions/2026-08-15/EN/EN-Book_3_-_Differences_-_2026-08-15_Version.pdf) (Art. 12.6).
- [ISO/IEC/IEEE 42010:2022, Software, systems and enterprise: Architecture description](https://www.iso.org/standard/74393.html).
- [arc42 architecture documentation template](https://arc42.org/overview).
- Hassan Gomaa, [Software Modeling and Design: UML, Use Cases, Patterns, and Software Architectures](https://www.cambridge.org/core/books/software-modeling-and-design/DA17C2788FE8B1D60CFE0D9E3E2FF213), Cambridge University Press, 2011.
- PostgreSQL 16: [constraints](https://www.postgresql.org/docs/16/ddl-constraints.html), [explicit locking](https://www.postgresql.org/docs/16/explicit-locking.html) and [partial indexes](https://www.postgresql.org/docs/16/indexes-partial.html).
