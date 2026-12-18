# Architecture and detailed design

Use case traceability across documents: [00 · Use case traceability](00-brief-traceability.md#use-case-traceability).

The architecture and class design follow the [analysis model](03-analysis-model.md).

## 1. From communication diagrams to architecture

The integrated communication diagram joins all eleven use-case chains. Each participant appears once; each link names the messages it carries across all use cases, with replies omitted. Dashed subsystem boundaries show the client, service component and data boundaries from which the preliminary architecture is derived. The analysis diagrams stop at entities; the design adds Access, Persistence and transactions.

![Integrated communication](../diagrams/design/integrated-communication.png)

Figure 1. Integrated communication: one connected view of all eleven use cases, with merged message names on each link and subsystem boundaries. [Open image](../diagrams/design/integrated-communication.png).

Grouping the boundary objects by actor gives four user-interaction clients. LoginUI is shared by the three operator clients; A4 uses Public Access without signing in. Each client contains views, ClientState and service proxies. Operator clients retain the session and open card revision. ViewerClient uses IRankingRead and subscribes to IScoreFeed; asynchronous SSE updates change its displayed rows and last event number.

| Actor | Views | Client |
|---|---|---|
| A1 Results Manager | LoginUI, EventConfigUI, EntryListUI, ScorecardSetupUI, RecoveryCheckUI, PublicationUI, LookupUI | ResultsManagerClient |
| A2 Scorer | LoginUI, ScoreEntryUI | ScorerClient |
| A3 Judge | LoginUI, VerificationUI, RankingUI, MatchResultUI, CorrectionUI | JudgeClient |
| A4 Viewer | ScoreboardUI, read-only LookupUI; no sign-in | ViewerClient |

![Client structure](../diagrams/design/client-structure.png)

Figure 1a. Client structure: each client contains views, client state and service proxies. [Open image](../diagrams/design/client-structure.png).

![Preliminary architecture derived from the integrated boundaries](../diagrams/design/preliminary-architecture.png)

Figure 2. Preliminary architecture: four role-specific clients share ARSService. [Open image](../diagrams/design/preliminary-architecture.png).

## 2. Design decisions and transformations

| ID | Decision | Alternative considered | Rationale |
|---|---|---|---|
| DD-01 | Give each actor (A1 to A4) a client subsystem. Ship the four sets of screens in one web client that calls ARSService. | One set of screens for everyone; a separately installed application for each role. | Scorers need assigned cards, while viewers need only public results. Separate views keep unrelated commands out of sight. One application lets A1 and A4 share LookupUI without duplicating code. The server still checks access (DD-02). |
| DD-02 | The server checks the session, role, a Scorer's card assignment and the requested transition. | Trust screen controls. | A direct request must not bypass assignment or allow a judge to verify their own entry. |
| DD-03 | Lock the card before checking assignment, state and the caller's expected revision. Reject writes to Void cards. | Accept the last arrival. | An open screen may still show a card that another operator has changed, reassigned or closed. |
| DD-04 | Write the [BR-00](02-software-requirements.md#33-business-rules) audit row in the same transaction. | Write it after commit. | A later failure would leave the committed change unaudited. |
| DD-05 | Query current records whenever an authorized list opens or reloads. Omit Void cards from pending work. | Trust the last displayed list. | A cached list can miss submissions, verifications or publications and still show closed cards as awaiting review ([NFR-08](02-software-requirements.md#35-non-functional-requirements)). |
| DD-06 | Prepare the PDF, lock the event and recheck the preview's sources and publication state. Commit `publishedAt`, the snapshot and the audit row together. | Publish without rechecking; recheck sources only. | Corrections can invalidate sources. Even with unchanged sources, confirming twice could reset Qualification `publishedAt` or create a second Final version. Only A1 publishes from Judge-confirmed results (DD-08), keeping verification separate from publication ([BO-03](01-business-requirements.md#business-objectives)). |
| DD-07 | Use the selected version’s frozen rows and placing basis for lookup, PDF and CSV. | Recalculate from current scores. | If a correction changes the order, readers must still be able to explain the original places. |
| DD-08 | [UC-09](02-software-requirements.md#uc-09-publish-official-results) compiles the Final ranking with [F-14](03-analysis-model.md#algorithm-specifications) without separate approval. It saves the ranking as Official only at publication, after rechecking all sources: cutoff-resolved Official Qualification, finalized contested matches and recorded byes. | A3 approves a Provisional Final ranking; move F-14 into M3; add A3 as a second actor of UC-09. | F-14 derives places without judgement. A3 confirmed Qualification and contested matches in [UC-06](02-software-requirements.md#uc-06-finalize-qualification-ranking) and [UC-07](02-software-requirements.md#uc-07-finalize-match-result). A1 recorded committee byes in [UC-03](02-software-requirements.md#uc-03-prepare-scorecards). No other use case makes Final Official. A second approval adds a state, a screen and a stale-version risk without catching errors. DD-06 already detects stale sources. |
| DD-09 | Show [UC-08](02-software-requirements.md#uc-08-correct-verified-score) match review flags in correction and publication previews. They block nothing. | Require flag resolution before publication. | A correction cannot reverse a finalized match ([SRS §2.4](02-software-requirements.md#24-assumptions-and-limitations)). No action clears the flag, so blocking would prevent publication indefinitely. |
| DD-10 | Check access by role. Only Scorers have card assignments. A1 and A3 have no event assignments. | Assign each Results Manager and Judge to events. | With one judges' panel and one results office, event assignment adds a setup screen and test ([NFR-04](02-software-requirements.md#35-non-functional-requirements)) without reducing risk. Card assignment and [BR-12](02-software-requirements.md#33-business-rules) prevent wrong entry and self-verification. |
| DD-11 | ShootOffComparator orders two or more tied sides ([F-13](03-analysis-model.md#algorithm-specifications)) for cutoff and match ties. | Repeat F-13 in MatchScoringPolicy and the ranking rules. | Both use the same Book 3 Art. 12.5.2 procedure. One class avoids duplication and handles cutoff ties involving more than two entries. |
| DD-12 | Record the cutoff shoot-off on the Official Qualification version. It orders tied entries without changing scores. Publication and Final compilation wait for `cutoffResolved`. | Keep the ranking Provisional until the tie is shot off. | Art. 12.5.2.1 requires Official qualification results before the shoot-off. Recording the order before publication keeps published versions immutable. |
| DD-13 | Do not record the disk toss for ties that remain equal (Art. 12.5.1). | Store toss results for bracket placement. | Bracket placement is out of scope; the committee's pairings already reflect the toss. ARS only reports the shared rank. |
| DD-14 | Store `Event.ageClass` and check that each athlete's entries share one class. Do not check birth dates. | No class attribute; or store date of birth and compute eligibility. | Book 2 Art. 4.2 defines events by class, and results must show it. The committee approves eligibility, so storing birth dates adds personal data without a use. |
| DD-15 | In [F-14](03-analysis-model.md#algorithm-specifications), use only eligible Verified evidence from the losing match. Round the regulation average to three decimals, halves up. Only that match's shoot-off breaks ties. Remaining equals share a place. Entries without an average follow those with one in the same stage. | Break remaining ties by qualification rank; or leave forfeits unplaced. | Art. 12.6 (2026-08-15) puts shoot-off losers first by shoot-off average. It specifies no further key or rounding rule for exact halves. A loss still belongs to its stage even if the only arrows are on a Void card. |
| DD-16 | Implement Multiple Client/Single Service (Gomaa §15.2.1) across four tiers: browsers, a web server, two stateless application-server instances and a database tier. Within each service instance, calls run from Access to coordinator, control, repository and entity. | Synchronize client copies later; allow direct database writes from browsers. | One authoritative database prevents conflicting scores across devices. The web tier serves `ars-web-client` and protects the public boundary; two interchangeable application instances improve availability without splitting the business model. |
| DD-17 | Browsers wait for replies except on the read-only scoreboard stream (DD-23). | Queue submissions and publications for later processing. | A2 needs confirmation that the card was saved (UC-04 step 4). A1 needs the published version number (UC-09). A queue would delay both replies. Performance under the NFR-07 load remains unmeasured. |
| DD-18 | MatchControl calls the abstract MatchScoringPolicy. Division and event type select SetSystemPolicy or CumulativeScorePolicy (Strategy pattern). | Branch by scoring method within MatchControl. | F-11 and F-12 differ in end count and winner selection. Each strategy can be tested against its formula. Rule changes leave the match lifecycle in MatchControl intact. |
| DD-19 | Coordinators use IEntryFile and IExport adapters for files. IRankingRepository exposes only published ranking queries. | Coordinators parse CSV and query ranking tables directly. | Only the reader changes if the committee revises its entry format. Lookup cannot retrieve unpublished versions (DD-07). |
| DD-20 | Keep a base backup on a separate machine before each competition day and archive completed write-ahead log (WAL) segments there (`archive_timeout` 4 minutes, transfer lag monitored). Restore is point-in-time: base backup plus WAL replay to the last usable point (DD-25). During an outage use [BR-13](02-software-requirements.md#33-business-rules) paper cards, then reconcile restored cards through RecoveryCheckUI (IF-17, BR-23) and enter missing values only on editable cards. | Keep backups on the database host; run a second live database; synchronize offline browser copies. | A base backup alone loses the time since it was taken; replaying the WAL archive recovers between backups. Four minutes leaves one minute for copying within the [NFR-03](02-software-requirements.md#35-non-functional-requirements) loss limit. A delayed copy can still miss the target. Rehearse the restore and check both limits. Paper preserves scores while ARS is down, not as a recovery mechanism. |
| DD-21 | Lock the event for substitution, card issue, ranking and match writes, correction and publication. For match progress or a forfeit, lock the match next. Lock affected cards in card-number order, then recheck inputs. | Lock only the ranking, match or card being edited. | The [concurrent task analysis](#concurrent-tasks) shows why submission and verification must serialize with forfeits. The event lock also prevents a substitution during card issue or a correction between checking and confirming a ranking (S10). Qualification submissions need only a card lock (S7). |
| DD-22 | One `Entry` class covers Individual, Team and Mixed Team. `Event.type` fixes membership at 1, 3 or 2 athletes respectively. | Specialize Entry into IndividualEntry, TeamEntry and MixedTeamEntry. | All three share attributes and associations with cards, matches and rankings. Only behavior varies by `Event.type`: EntryValidator checks composition and substitution ([BR-03](02-software-requirements.md#33-business-rules), [BR-08](02-software-requirements.md#33-business-rules)), SeedCalculator handles seeding (F-10) and policies handle match scoring (F-11 to F-13). |
| DD-23 | Use Subscription/Notification (Gomaa §17.6.2). Register the server-sent event (SSE) stream before sending the full round. For changes to scores, status or visibility, the repository queues `cardChanged` inside the transaction. PostgreSQL delivers NOTIFY only after commit. ScoreFeedPublisher rereads the round and sends changed rows and removed row keys in one numbered update. Reconnect replaces all rows. | Browsers poll every few seconds; or a WebSocket. | A removal can change other places. Sending only new scores would leave the old row on open boards. One-way SSE over HTTPS suffices. Polling 300 boards every 3 seconds would add about 100 mostly empty requests per second at peak ([NFR-09](02-software-requirements.md#35-non-functional-requirements)). A failed push cannot undo a score. |
| DD-24 | Build live rows from current cards, entry statuses and match outcomes. Filter before assigning provisional places. There is no live-score table. | Update a scoreboard table in each scoring transaction; read published versions. | A Verified card can remain on file after its entry withdraws or its match ends by forfeit. Published versions arrive too late for live display ([BR-21](02-software-requirements.md#33-business-rules)). |
| DD-25 | Run `ars-restore` on the standby or recovery host. It restores a daily base backup, replays archived WAL to an optional `recovery_target_time`, promotes the database and runs a test write before repointing both application instances. | Manual recovery notes only. | A rehearsed script makes the 30-minute RTO repeatable and supports point-in-time recovery without overwriting restored records. |
| DD-26 | Use a bulkhead: each application instance has 40 operator workers, 20 operator DB connections and 10 Public read connections. The web tier caps 2,000 SSE streams and rate-limits new Public requests. Each ScoreFeedPublisher merges `cardChanged` events for one round over one second. A cached publication is served only after Public Access has accepted the request. | One shared pool or polling boards. | Public reads cannot consume the resources needed by Scorers and Judges; the proposed settings are measured by S7, S11 and S15 rather than claimed as runtime capacity. |
| DD-27 | Put Nginx on the web tier, expose only HTTPS port 443 to client networks, and keep application, primary database, standby and backup traffic in internal zones. | Expose `ars-server` or PostgreSQL directly on venue Wi-Fi. | The reverse proxy is the single public security boundary; PostgreSQL accepts connections only from the application, standby and backup hosts. |
| DD-28 | Store salted slow PIN hashes, lock an operator ID and source after 5 failed attempts in 15 minutes, expire idle sessions and audit failed sign-ins. | Role checks without brute-force controls. | The thresholds reduce PIN guessing while allowing A1 to unlock a legitimate operator at the venue. |
| DD-29 | Require CSRF tokens and SameSite cookies on writes, escape imported/user text with a restrictive CSP, and use parameterized SQL in repositories. | Trust signed-in users or approved CSV files. | Requests, names and files cross trust boundaries; validation must hold even when a screen is bypassed. |
| DD-30 | Run two stateless `ars-server` instances behind the web tier and keep sessions and lockout state in the shared PostgreSQL database so either instance can authorize the same operator. Use asynchronous WAL to a hot standby and retain an off-host base-backup/WAL store. | One application instance and synchronous replication. | One instance can fail without stopping scoring. Asynchronous replication preserves write latency at this scale, accepting the stated RPO target (NFR-03, unmeasured); the web tier and venue network remain accepted single points of failure. |

In the analysis sequences and communication diagrams, a message names the work the receiving object does. The design specifies the receiving class, parameter types and return type. Figures 10 and 11 also show which checks and writes share a transaction.

| Analysis artifact | Design transformation | Result |
|---|---|---|
| External and boundary classes | One command or query per screen; commands need a session, A4 queries do not. | Browser screens and server interfaces. |
| Entity diagram | Map ownership and versions to keys and constraints. | Design classes and database schema. |
| Three control statecharts | Guard scorecard, match and ranking transitions by role, state and the applicable Book 3 policy. | ScorecardControl, MatchControl and RankingControl. |
| UC-03 `reassignScorer` | `ScorecardSetupCoordinator.reassignScorer(card: CardId, scorer: UserId, expectedVersion: Integer): CardRef` | Return the new revision. The recorded enterer stays the same. |
| UC-03 `reviewRecovery` | `ScorecardSetupCoordinator.reviewRecovery(recovery: RecoveryId): RecoveryCheck[*]` | Read restored card numbers, revisions, states and server times; compare voluntary device receipts and flag missing or uncertain evidence without overwriting cards. |
| UC-03 `confirmRecovery` | `ScorecardSetupCoordinator.confirmRecovery(recovery: RecoveryId, decisions: RecoveryDecision[*]): RecoveryReceipt` | Audit each classification and release the round once every affected card is classified as matched or assigned a remedy; unresolved cards stay flagged, excluded from live results and block dependent finalization until resolved. |
| [UC-04](02-software-requirements.md#uc-04-enter-scorecard) `submit` | `ScorecardControl.submit(card: CardId, values: CardValues, expectedVersion: Integer): CardRef` | Check the locked revision and return the submitted card reference after commit (Figure 10). |
| [UC-05](02-software-requirements.md#uc-05-verify-scorecard) `verify` | `ScorecardControl.verify(card: CardId, expectedVersion: Integer): CardRef` | Verify the reviewed revision. The session identifies the independent judge. |
| UC-06 `recordStatus` | `RankingControl.recordStatus(entry: EntryId, status: EntryStatus, reason: Text): void` | Record the status and reason before Qualification becomes Official. |
| UC-07 `recordForfeit` | `MatchControl.recordForfeit(id: MatchId, winner: EntryId): Outcome` | Return the confirmed Forfeit with its winner. |
| UC-06, UC-07 `voidCard` | `ScorecardControl.voidCard(card: CardId, reason: Text): CardRef` | Close each outstanding card in the caller's transaction and return its new revision. |
| UC-06, UC-07 `markVoid` | `Scorecard.markVoid(reason: Text): void` | Set the terminal state and reason on the selected card (Figure 7). |
| UC-07 `decide` | `MatchScoringPolicy.decide(a: CardRef, b: CardRef): Outcome` | Compare two verified cards under the selected policy. A declared match forfeit skips this call. |
| [UC-08](02-software-requirements.md#uc-08-correct-verified-score) `apply` | `CorrectionCoordinator.apply(change: ArrowChange, impact: Impact): Receipt` | Recheck the reviewed impact before committing a correction. |
| UC-09 `publish` | `PublicationCoordinator.publish(approved: Preview): RankingRef` | Return the published version only after the source recheck and atomic release (Figure 11). |
| [UC-10](02-software-requirements.md#uc-10-look-up-published-results) `detail` | `LookupCoordinator.detail(version: RankingRef): RankingView` | Read the selected snapshot, even after republication. |
| UC-11 `cardChanged` | `LiveScoreCoordinator.cardChanged(card: CardId, revision: Integer): void` | Reread the round even if only visibility changed. |
| UC-11 `push` | `ScoreboardUI.push(changed: ScoreRow[*], removed: RowKey[*]): void` | Apply new places and remove obsolete rows in one update. |

## 3. Design evaluation and improved architecture

The ATAM-style utility tree rates each scenario for Figure 2 by tournament importance and design difficulty (H = high, M = medium, L = low). S5 and S6 use [NFR-03](02-software-requirements.md#35-non-functional-requirements) for server recovery and [BR-13](02-software-requirements.md#33-business-rules) for paper records during an outage.

| Priority | Quality attribute | Refinement | Scenario | Importance, difficulty |
|---|---|---|---|---|
| 1 | Integrity | Concurrent writes to one card | S1 | H, H |
| 1 | Integrity | Publication after the sources change | S3 | H, H |
| 1 | Integrity | Correction concurrent with finalization | S10 | H, M |
| 1 | Integrity | Failure during publication | S4 | H, M |
| 1 | Integrity | Recovery and re-entry after an outage | S6 | H, M |
| 2 | Security & Safety | Requests that bypass the screens | S2 | H, M |
| 2 | Security & Safety | A viewer reaches a write or a download | S12 | H, L |
| 2 | Security & Safety | Guessing an operator PIN | S13 | H, M |
| 2 | Security & Safety | Flood on public endpoints | S14 | H, M |
| 2 | Security & Safety | Server outage during an end | S5 | H, M |
| 3 | Performance | Peak submissions after an end | S7 | H, M |
| 3 | Performance | Many open scoreboards during the peak | S11 | M, M |
| 3 | Performance | 1,000 viewers must not cause write refusals | S15 | H, M |
| Not ranked | Modifiability | World Archery rule change | S8 | M, L |
| Not ranked | Modifiability | New entry file format | S9 | M, L |

| Scenario | Problem found | Improvement |
|---|---|---|
| S1. Two [UC-04](02-software-requirements.md#uc-04-enter-scorecard) changes cite one revision ([IF-15](02-software-requirements.md#34-external-interfaces)). | One must lose; the two sets of arrows cannot merge. | DD-03 rejects the stale write for that card only. |
| S2. A judge tries to verify a card they entered, or A2 submits values to a card assigned to another Scorer ([NFR-04](02-software-requirements.md#35-non-functional-requirements)). | Neither request may be served. | DD-02 checks identity, role and card assignment at the server. |
| S3. A3 corrects a score after A1 previews a ranking ([NFR-01](02-software-requirements.md#35-non-functional-requirements)). | Releasing the stale preview would publish wrong figures. | DD-06 compares the ranking version and its sources under the event lock and rejects the preview. |
| S4. PDF rendering or the publication transaction fails ([NFR-01](02-software-requirements.md#35-non-functional-requirements)). | A reader must not see a partial publication. | Render before commit. Roll back the snapshot, timestamp and audit row together; the prior published version remains available. |
| S5. The application server, database server or venue network fails during a qualification end. | Scorers cannot reach ARS, but shooting must continue. | Paper records keep scoring going (BR-13). A failed application instance is restarted or traffic moves to the other instance. A failed database is restored by `ars-restore` from the off-host base backup with WAL replay to the chosen recovery point, promoted and verified by a test write before both application instances are repointed (DD-20, DD-25, DD-30). Resume service within 30 minutes (NFR-03). |
| S6. Service returns after S5. | A lost reply leaves A2 unsure whether a submission succeeded, and restored cards may differ from paper cards. The last WAL segment may not have reached the backup store. | In rehearsal, check that no commit older than 5 minutes at failure was lost (NFR-03). A1 opens RecoveryCheckUI: `ars-restore` lists restored cards by number, revision, state and server time and compares them with voluntarily supplied device receipts; mismatches or missing evidence are flagged without overwriting restored data. The round stays held until A1 classifies every affected card as matched, re-enter, re-verify, correct or unresolved (BR-23, UC-03 alternative). A2 reopens cards by number and enters only missing values on editable cards; apply [F-06](03-analysis-model.md#algorithm-specifications) to two paper copies. |
| S7. 300 valid submissions arrive in the minutes after an end ([NFR-07](02-software-requirements.md#35-non-functional-requirements)). | p95 must stay within 2 seconds; a shared lock can queue Scorers. | Each submission has its own request task (Figure 4). Qualification submissions lock only the card (DD-03). Match submissions also lock the event and match to serialize progress with a forfeit (DD-21). Test both workloads; the effect on NFR-07 remains unmeasured. |
| S8. World Archery changes a match scoring or shoot-off rule. | A rule repeated in several controls would need several edits. | Change one MatchScoringPolicy strategy (DD-18) or ShootOffComparator (DD-11). RankingCalculator alone holds the [F-07](03-analysis-model.md#algorithm-specifications) to [F-09](03-analysis-model.md#algorithm-specifications) key. Lifecycle controls and screens stay unchanged. |
| S9. The committee changes the entry file format. | Parsing spread across coordinators would need several edits. | Only EntryFileReader behind IEntryFile changes (DD-19). |
| S10. A3 finalizes a Qualification ranking or match while another judge corrects a counted card in [UC-08](02-software-requirements.md#uc-08-correct-verified-score). | The second command must use the first command's committed changes. | Both lock the event before reading (DD-21). If finalization commits first, correction starts the next version of the Official ranking or flags the finalized match for review. If correction commits first, reject a ranking with changed inputs until recomputed. Decide a match from the corrected scores. |
| S11. 300 scoreboards are open while 300 submissions arrive ([NFR-09](02-software-requirements.md#35-non-functional-requirements)). | Building rows during submission would delay Scorers. Polling would add peak load. | Submission queues `cardChanged` through the repository. After commit, ScoreFeedPublisher merges notifications per round over one second, reads the round once and sends changed rows and removed keys to open streams (DD-23, DD-24, DD-26). Slow streams disconnect and rejoin with current rows. The NFR-09 test remains pending. |
| S12. A viewer without an account sends a write request or asks for a PDF ([NFR-04](02-software-requirements.md#35-non-functional-requirements)). | Public scoreboard access must not expose other endpoints. | Only sign-in, the scoreboard stream and published-ranking lists and details allow sessionless requests. Writes and exports require a session. Only A1 can export (DD-02). The scoreboard exposes only [BR-22](02-software-requirements.md#33-business-rules) fields. |
| S13. Someone tries PINs against an operator ID from the venue network or internet ([NFR-06](02-software-requirements.md#35-non-functional-requirements)). | Role checks do not stop guessing. | DD-28 locks the ID and source after five failed attempts, hashes PINs, expires idle sessions and audits failed sign-ins. |
| S14. A script floods public scoreboard and lookup endpoints ([NFR-06](02-software-requirements.md#35-non-functional-requirements)). | Public traffic can consume every connection or stream. | DD-26 caps streams, rate-limits new Public requests, serves immutable publications from cache only after Public Access and keeps operator pools separate. DD-27 limits the public surface to HTTPS 443. |
| S15. 1,000 scoreboards are open while 30 Scorers submit after an end ([NFR-07](02-software-requirements.md#35-non-functional-requirements), [NFR-09](02-software-requirements.md#35-non-functional-requirements)). | A shared pool could delay or refuse a write, leaving the Scorer unsure whether it committed. | DD-26 isolates operator workers/connections, merges feed events for one second, and requires one safe resend with the same revision after a lost reply; the stress result remains unmeasured. |

Security controls are design mechanisms, not requirements. Access checks cover authorization; the following controls cover attacks around the normal screens.

| Threat | Mechanism | Location | Decision |
|---|---|---|---|
| Direct access to application or database | Firewall and network zones; only web-tier port 443 is public. | Deployment and web tier | DD-27 |
| PIN brute force | Salted slow hashes, five failures in 15 minutes per ID/source, 15-minute lock and audit. | SessionService and web tier | DD-28 |
| Public flood | Rate limit new Public requests, cap SSE streams, cache immutable results after Access and isolate pools. | Web tier and Access | DD-26 |
| CSRF, XSS, SQL injection | CSRF token and SameSite cookie; escaped imported/user text and CSP; parameterized repository queries. | Web client, Access and Persistence | DD-29 |
| Viewer bypass | Public requests enter Access and can read only live/published data; no writes or downloads. | Access | DD-02, DD-27 |

**Human error and protection.** Human mistakes are handled without deleting history: no delete operation exists (BR-06), wrong entries are corrected through UC-08 on Verified cards (BR-09), and every state-changing decision carries an audit row (BR-00, DD-04).

| Mistake | Protection | Result |
|---|---|---|
| Scorer mistypes an arrow before submission | Input validation plus expected-revision check (DD-03); the card stays editable until submitted. | Correct the entry before submit; the submitted revision and signed evidence are preserved. |
| Scorer resends after a lost reply, or enters the same card from two screens | One-safe-resend rule (BR-23, IF-15): reload shows the committed state; only the current revision may be retried once. | No duplicate commit; the stale attempt is refused or reconciled. |
| Judge corrects the wrong value | UC-08 accepts only Verified cards, records old and new value, reason and approving judge, and recalculates under lock. | A new Correction and ranking version are created; prior values and publications remain. |
| Mistaken deletion of a card or entry | No delete command; Void needs a reason, keeps arrows/evidence and is terminal; withdrawn/disqualified entries keep status and reason. | Nothing is physically erased; the event trail can be audited. |
| Authorized operator forgets to release a hold or loses a device | Hold and recovery decisions are audited actions (UC-05, UC-03 alternative); device receipts support reconciliation. | Another authorized review action releases or resolves the hold; no silent overwrite. |

A sensitivity point affects a quality attribute. A tradeoff point improves one attribute at another's expense.

| Point | Kind | Attributes and scenarios | Effect |
|---|---|---|---|
| Scope of the lock: card, match or event | Sensitivity, tradeoff | Correctness (S1, S3, S10), performance (S7) | Qualification submissions on different cards can proceed together. Match progress takes the wider locks to exclude a concurrent forfeit, at the cost of waiting for other writes to that event. |
| Two application servers, a primary database with hot standby and a separate backup store | Sensitivity | Availability (S5, S6), correctness (S1) | Losing one application instance routes to the other. A primary failure promotes the standby; archive lag determines recent loss. The web tier and venue network remain accepted single points of failure. |
| One authoritative copy with synchronous replies (DD-16, DD-17) | Tradeoff | Correctness, auditability (S1, S4) versus availability (S5) | Offline clients would keep working during an outage, but two copies of one card could disagree. ARS keeps one copy and relies on paper. |
| Rendering the PDF before taking the event lock | Tradeoff | Performance of publication versus freshness (S3, S4) | The lock is held only for the recheck and commit. If the sources change after rendering, the recheck rejects the preview and the PDF is discarded. |
| Pessimistic card lock with revision check | Tradeoff | Correctness (S1) versus usability ([NFR-02](02-software-requirements.md#35-non-functional-requirements)) | The second writer is rejected and must reload, rather than having values merged silently. |
| Number of request task instances and pooled database connections | Sensitivity | Performance (S7) | Too few instances queue submissions behind each other; more instances than connections leave instances waiting on the pool. Both are sized together and checked by the NFR-07 test. |
| Pushing scoreboard rows after commit (DD-23) | Tradeoff | Performance (S7, S11) versus freshness | The write transaction stays short, but a board lags by the queue delay and shows nothing new while reconnecting; the first event after reconnecting brings it up to date. |

The same scenarios compare three architectural styles.

| Style | Consistency (S1, S3) | Availability (S5, S6) | Modifiability (S8, S9) | Operations and team cost | Verdict |
|---|---|---|---|---|---|
| Multiple Client/Single Service with two stateless instances of a layered modular monolith (DD-16, DD-30) | One database transaction covers the change, the recheck and the audit row. | Paper covers outages; a hot standby, base backup and WAL archive support recovery (DD-20, DD-25). | Rules sit in strategy and calculator classes behind interfaces. | One business codebase with two small instances fits a student team and a volunteer results office. | Chosen. |
| Layered monolith without module boundaries | Same transaction guarantees. | Same as the chosen style. | Rules leak into screens and controls; S8 touches several classes. | Same cost. | Rejected: loses the modifiability of S8 and S9 for no gain. |
| Modular services (scoring, ranking, publication as separate services) | Publication spans services, so the recheck needs a saga or distributed lock. Audit rows are written in several databases. | Each service can fail alone; the ranking service still needs scoring data. | Each service changes independently. | Several deployables, a message broker and monitoring at a one-day event. | Rejected: weakens S3 and S4 for availability that paper already provides. |

**Scale assumptions and growth path.** ARS is sized for a regional tournament: about 100 athletes, a competition of a few days, a volunteer results office, a small budget and paper scorecards kept as the fallback record ([BR-13](02-software-requirements.md#33-business-rules)). For that context the design deploys four tiers: one Nginx web tier, two stateless application instances, one PostgreSQL primary with an asynchronous hot standby, and an off-host backup store (DD-16, DD-30). No system needs every quality attribute at once, so the design ranks Integrity first, then Security & Safety, then Performance ([§3.5](02-software-requirements.md#35-non-functional-requirements)), and records the remaining exposure as open items rather than hidden risks: an unrehearsed restore (U3) and a single web edge (U4). Growth does not change the business tier. If measurement shows NFR-07, NFR-08 or NFR-09 breached (U1, U2), add application instances behind the web tier first, then a read replica for public and scoreboard reads, then a separate scoreboard node; splitting scoring or ranking into services stays unjustified at this scale (see [Deployment view](#deployment-view)).

![Improved architecture with guarded writes and atomic release](../diagrams/design/improved-architecture.png)

Figure 3. Improved architecture: the subsystems of Figure 2 with the checks found by the evaluation and the lock and audit constraints as notes. [Open image](../diagrams/design/improved-architecture.png).

### Concurrent tasks

In COMET, each active task has its own thread of control. Passive objects run in the calling task. Gomaa's criteria cover I/O, internal tasks (periodic, demand driven, control, user interaction) and task clustering.

![Concurrent task architecture](../diagrams/design/task-architecture.png)

Figure 4. Browser/web, two application-instance and database/backup tasks, shared data and off-host WAL archiving. [Open image](../diagrams/design/task-architecture.png).

| Candidate | Criterion | Result | Reason |
|---|---|---|---|
| Each operator's screens | User interaction task, event driven by operator input | ResultsManagerSession, ScorerSession, JudgeSession: one instance per signed-in user | Operators work independently and at the same time; each user's actions are sequential. ScorerSession has the most instances, at the end of each end (S7). |
| Each open scoreboard | User interaction task, event driven by pushed rows | ViewerSession: one instance per open board | A board waits for rows instead of operator input. It needs no sign-in (BR-22). |
| Handling an HTTPS request | Demand driven task, multiple instances | RequestHandler: one instance per request in progress, from a bounded worker pool | Requests from different operators depend on each other only through shared data. A single task would queue 300 submissions one behind another (NFR-07). |
| CommandGateway, coordinators, policies, repositories | Sequential clustering | Passive objects in the request task | Each runs only when the previous one calls it, and the caller waits for the result. Separate tasks would add handovers and no parallelism. |
| ScorecardControl, RankingControl, MatchControl | Control task: rejected | Passive objects in the request task | Each card, ranking and match has its own state, stored in the database. A control task would keep that state in server memory, outside the transaction. The row lock gives the same one-event-at-a-time order per object (DD-03, DD-21). |
| EntryFileReader, ResultExportWriter | Demand driven I/O, clustered | Passive objects in the request task | Files are read or written only when A1 uploads or downloads; no device sends input on its own. |
| Publication and ranking calculation | Separate task fed by a queue: rejected | Run in the request task | A1 needs the published version in the reply (DD-17). |
| Sending scoreboard rows | Event driven task fed by a queue | ScoreFeedPublisher: one task | No actor waits for the push. One task numbers updates in stream order, independently of card revisions (DD-23). |
| Worklist refresh | Periodic task: rejected | None | Lists are queried when opened or reloaded (DD-05); NFR-08 measures reloads. |
| Database access | Demand driven task, multiple instances | PostgreSQL backend: one process per pooled connection | Provided by PostgreSQL, not written in ARS. |
| WAL archiving | Event driven task | PostgreSQL archiver | Copies each completed segment to the separate backup store without waiting for an ARS request (DD-20). |

Session tasks wait for each HTTPS reply (DD-17). After a lost reply, reopen the card and reconcile the receipt before resending (BR-23, IF-15). Request tasks share data only through the database. Each uses one pooled SQL connection and one transaction per write command.

| Setting | Proposed value | Scope and status |
|---|---:|---|
| Application instances | 2 stateless `ars-server` instances | Behind the web tier; design setting, not measured runtime capacity |
| Operator workers | 40 per application instance | Bounded request workers for A1–A3 |
| Operator DB pool | 20 per application instance | Separate from Public reads |
| Public DB pool | 10 per application instance | Lookup and live-feed reads only |
| PostgreSQL `max_connections` | 80 across the deployment | Headroom for both pools and administrative connections; validate in S7/S11/S15 |
| Public SSE streams | 2,000 web-tier cap | Admission limit, not a claim that all streams are tested |
| Live merge window | 1 second per round | Coalesce `cardChanged` notifications before rebuilding rows |

These values are preliminary configuration proposals. They are not measurements or proof of NFR capacity; S7, S11 and S15 must measure p95 latency, rejected writes, stream lag and pool exhaustion.

**Load estimate (not measured).** The design assumes about 30 Scorers, 2–4 Judges, 1–2 Results Managers and up to 1,000 simultaneous Viewers in the stress target (300 open boards are the NFR-09 SLA). The worst write profile is 300 valid submissions in two minutes, about 2.5 per second on average and at most 30 at once. Assuming 20–50 ms of database time per submission, 20 operator connections per instance clear a burst of 30 in about 0.1 s, far below the two-second NFR-07 limit. With push and a one-second merge window, a changed round is rebuilt once per second per application instance; a 1–2 KB update to 1,000 streams is 1–2 MB/s, within one node's network capacity. Polling 1,000 boards every two seconds would add about 500 requests per second, which is why it was rejected. Published versions are immutable and served from cache after Public Access, so the database sees one read per version.

The design accepts sub-second delay within NFR-09's five-second window; no separate priority lane is needed at this scale. A read replica or a separate scoreboard node is justified only after measurement shows NFR-09 feed latency exceeded, NFR-07 p95 breached or public reads cause rejected operator writes (U2); splitting scoring or ranking into services is not justified by the target scale of about 100 athletes and a volunteer-run event.

Two messages are asynchronous (DD-23). The request task queues `cardChanged` through the repository for each issued card whose data or visibility changed. PostgreSQL notifies both listeners only after commit. Each application instance's ScoreFeedPublisher reads the round through its Public pool and streams changes to ViewerSession tasks. A Verified card can disappear without a new revision, so the publisher must process a notification even if it has seen that revision before.

| Shared data | Concurrent writers | Mutual exclusion |
|---|---|---|
| One scorecard row | ScorerSession (draft, submit); JudgeSession (review, decided value, correction, automatic closure); ResultsManagerSession (reassign) | Recheck assignment, state and expected revision under the card lock (DD-03). A closure uses the locked state, never a revision supplied by a screen. |
| Event, match and affected cards | JudgeSession (ranking, match, verification, correction); ScorerSession (match submission); ResultsManagerSession (publication, substitution, card issue) | Take the event lock first, then the match lock when applicable, then affected cards in ascending card-number order (DD-06, DD-21). |
| `audit_entry` | Every write | Insert-only, in the writer's transaction (DD-04); no lock. |
| Published ranking versions | None; LookupCoordinator only reads | Frozen at publication; readers see committed data. |
| ScoreFeedPublisher queue | RequestHandlers that commit changes to card data or visibility | Queue monitor; producers never wait for the publisher. |
| Connection pool | Every RequestHandler instance and ScoreFeedPublisher | Pool monitor; a request waits while every connection is lent. |

S10 covers correction and finalization. Two other races explain the lock order in DD-21:

- **Withdrawal versus entry or review.** If submission commits first, the withdrawal closes the Submitted card and keeps its values. If verification commits first, the card stays Verified but its score no longer counts. If withdrawal commits first, the stale card write fails. The event lock also prevents issuing a card after the entry becomes inactive.
- **Forfeit versus match progress.** The first submission moves Ready to Scoring. Verification of the second card moves Scoring to ReadyToFinalize. Each transition commits with the card. A forfeit that finds ReadyToFinalize must fail. If the forfeit commits first, an open submission or verification screen cannot change the closed cards or advance the match.

## 4. Architecture views

The document is one chain: the analysis integrated communication diagram (Figure 1) and entity model supply the preliminary architecture (Figure 2); the evaluation scenarios produce the improved architecture (Figure 3); the improved design is then shown from the logical/component view, the design-level dynamic view and the deployment view (Figures 4–12), with the database schema in Section 6 and detailed specifications in Section 5.

Each ISO/IEC/IEEE 42010 viewpoint addresses specific stakeholder questions.

| View | Stakeholders | Questions answered | Model kind | Decisions |
|---|---|---|---|---|
| Logical and structural | Development team | Which components and classes exist, what each depends on, and where rules and permissions are enforced. | UML component, package and class diagrams | DD-01, DD-02, DD-11, DD-16, DD-18, DD-19, DD-24 |
| Dynamic | Development team; Results Manager (A1); Judge (A3) | How a submission competes with a forfeit, which writes commit together, and what happens if the sources change after A1 previews a publication. | UML design-level sequence diagrams | DD-03, DD-04, DD-06, DD-08, DD-17, DD-21, DD-23 |
| Deployment | Organizing committee; data custodian; development team | Which devices run each client, which server reaches the database and where backups survive a server failure. | UML deployment diagram | DD-01, DD-16, DD-20, DD-23 |

### Logical and structural view

The four clients use only the interfaces they need. Operators sign in through ISession and send commands through ICommand. A1 and A4 use IRankingRead, but only A1 may download a file. A4 subscribes to IScoreFeed. Each socket in Figure 5 requires the interface provided by the adjoining ball. All requests, including A4's Public reads, enter Access before coordinators and controls. `Access` contains `SessionService` (sign-in, session expiry and lockout state), `CommandGateway` (one entry point that validates the session and dispatches each command or query) and `AuthorizationPolicy` (role, card-assignment and non-self-verification checks). `RuleValidator`, `EntryValidator` and `AssignmentValidator` check domain data — event settings, entry composition/substitution, and target/position/pairing/bye constraints — before a control writes; their operations are detailed in Section 5. Data access is isolated in Persistence; eight repositories and UnitOfWork are the only path from ARSService to SQL.

![Logical component dependencies](../diagrams/design/components.png)

Figure 5. Client and service components with required and provided interfaces. [Open image](../diagrams/design/components.png).

The [entity ownership map](../diagrams/design/entity-component-map.png) groups the fourteen entities into four packages named after their owners in Figure 5: Setup, Scoring, Ranking and matches, and Access. Publication, its Lookup function and Live scores read the indicated entities without owning them. Publication delegates writes to RankingControl. The Persistence note distinguishes repositories, UnitOfWork and AuditEntry from domain entities.

![Logical packages and their member classes](../diagrams/design/packages.png)

Figure 6. Package diagram for the ARS system. [Open image](../diagrams/design/packages.png).

![Domain entities](../diagrams/design/design-classes-p1.png)

Figure 7. Domain entities. [Open image](../diagrams/design/design-classes-p1.png).

![Controls and calculation policies](../diagrams/design/design-classes-p2.png)

Figure 8. Controls and calculation policies. [Open image](../diagrams/design/design-classes-p2.png).

![Boundaries and interfaces](../diagrams/design/design-classes-p3.png)

Figure 9. Boundaries and interfaces. [Open image](../diagrams/design/design-classes-p3.png).

### Dynamic view

In Figure 10, [UC-04](02-software-requirements.md#uc-04-enter-scorecard) locks the card and rechecks its state, assignment and revision. For match cards, ScorecardControl first calls `MatchControl.lockForProgress` to lock the event and match (DD-21). After saving the card, it calls `cardSubmitted`; MatchControl marks a Ready match as Scoring. A Void card causes a rollback. ScoreFeedPublisher receives a signal only after commit (DD-23).

Figure 11 refines the [UC-09 publication interaction](03-analysis-model.md#uc-09-publish-official-results). [UC-09](02-software-requirements.md#uc-09-publish-official-results) renders the PDF first. PublicationCoordinator then locks the event, rechecks match sources for Final and calls `RankingControl.publish`. RankingControl rechecks the ranking and saves the approved version. Publication and its audit row commit together (DD-06).

![UC-04 submit scorecard at design level](../diagrams/design/design-sequence-uc04-submit.png)

Figure 10. Design sequence for submitting a scorecard: lock, recheck, save and audit in one transaction, then signal the live scoreboard. [Open image](../diagrams/design/design-sequence-uc04-submit.png).

![UC-09 publish results at design level](../diagrams/design/design-sequence-uc09-publish.png)

Figure 11. Design sequence for publishing results: PDF first, then event lock, recheck, save and audit in one transaction. [Open image](../diagrams/design/design-sequence-uc09-publish.png).

### Deployment view

Browsers run the same `ars-web-client` from the Web tier. A venue screen uses the Viewer view and receives SSE over HTTPS (DD-23). Nginx terminates HTTPS on port 443, applies HSTS, CSP and rate limits, and routes authenticated operator commands and Public reads to either stateless `ars-server` instance. The two application instances use separate Operator/Public pools and connect only to PostgreSQL. PostgreSQL streams WAL asynchronously to a hot standby and archives base backups/WAL to the off-host backup tier; `ars-restore` performs PITR and promotion (DD-20, DD-25, DD-30). Figure 4 assigns tasks to these nodes.

![Client devices, application runtime, PostgreSQL and off-host backups](../diagrams/design/deployment.png)

Figure 12. Devices, execution environments, deployed artifacts and backup path. [Open image](../diagrams/design/deployment.png).

## 5. Detailed class specifications

The signatures in Figures 7–9 use identifiers (`EventId`, `EntryId`, `MatchId`, `CardId`, `RoundId`), versioned references (`CardRef`, `RankingRef`) or value objects (`CardValues`, `ShootOffSide`). They exclude domain entities so callers cannot bypass controls.

### Use-case coordinators

| Signature | Purpose |
|---|---|
| `EventConfigCoordinator.saveEvent`, `reviseEvent`, `openEvent` | Save a Draft with division, gender, age class, type, substitution deadline and round settings (distance, ends, arrows per end). Apply Book 3. Revalidate edits, excluding the Draft itself from duplicate checks. Team and Mixed Team events need a deadline before opening. |
| `EntryCoordinator.checkEntries`, `saveEntries`, `substitute` | Report row errors before confirmation. Recheck on save. Under the event lock, validate both athletes and the Team Manager's written notice before substitution. |
| `ScorecardSetupCoordinator.loadRound`, `recordPairings`, `recordBye`, `createCards`, `reassignScorer`, `reviewRecovery`, `confirmRecovery` | MatchControl records supplied pairings or a bye with no card. Lock the event and recheck eligibility before issuing numbered cards. A Void card still occupies its original slot. For a transfer, pass the card, replacement Scorer and expected revision to `reassign`. After a restore, `reviewRecovery` reads restored card state and compares voluntary receipts (IF-17); `confirmRecovery` records each classification and releases the round only when all affected cards are classified. |
| `CorrectionCoordinator.preview`, `apply` | Accept only Verified evidence, both at preview and after locking the event, any affected matches and the cards (DD-21). Reject stale sources. On Judge approval, record the reason and both values, update affected rankings and flag affected finalized matches for review. A correction cannot restore eligibility or reverse a forfeit. |
| `PublicationCoordinator.preview`, `publish` | Preview Official Qualification after cutoff resolution or compile Final ([F-14](03-analysis-model.md#algorithm-specifications)). Show placing reasons and review flags. Under the event lock, recheck Final sources including outcomes, winners and eligible card revisions. Delegate the ranking recheck and write to `RankingControl.publish`, then commit or roll back (DD-06, DD-08). |
| `LookupCoordinator.find`, `detail`, `export` | `LookupCriteria` filters published versions by event and kind (Qualification or Final). A1 and A4 can read the selected `RankingView`. Only A1 may export, including by direct request. |
| `LiveScoreCoordinator.subscribe`, `cardChanged`, `unsubscribe` | Register the stream before sending all visible rows. On `cardChanged`, reread the round with entry statuses and match outcomes. Compare the rebuilt rows with those last sent to each stream. Send changed rows and removed keys together (DD-23). Unsubscribe on close. |

### Lifecycle controls

ScorecardControl checks role and assignment. For a card edit, compare `expectedVersion` with the locked revision. For automatic closure, RankingControl or MatchControl takes the locks in DD-21, rechecks eligibility and calls `voidCard` for each outstanding card. The decision, card changes and [BR-00](02-software-requirements.md#33-business-rules) audit records commit or roll back together.

After a change to score, status or visibility, ScorecardControl, RankingControl, MatchControl or CorrectionCoordinator queues `cardChanged` through its repository inside the transaction. PostgreSQL delivers it only after commit. This includes cards hidden by a match forfeit and a retained Verified card made ineligible by UC-06, which keeps its unchanged revision.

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
| `issue` | A1 in [UC-03](02-software-requirements.md#uc-03-prepare-scorecards); eligible entry, valid placement and no previous card for the entry in this round or match, even a Void one. | Create the numbered card as NotEntered, assigned to the Scorer. |
| `reassign` | A1; card in Unverified; replacement holds the Scorer role; revision current. | Change `assigned_to`, increment the revision and audit the transfer. Keep `entered_by`, values and state. The former Scorer loses access. |
| `voidCard` | Internal to UC-06 or UC-07; nonblank reason; any Unverified substate: NotEntered, Draft, Returned, Submitted or OnHold. | Call `markVoid`, increment the revision and return `CardRef`. Preserve the number, assignment, enterer, values, signed evidence and audit history. |

Void is terminal ([BR-06](02-software-requirements.md#33-business-rules)). Authorized operators can look up the reason by card number. The card leaves entry and review queues. Even with the current revision it cannot be edited, reassigned, corrected in UC-08 or reissued. A Verified card never becomes Void.

#### RankingControl

| Operation | Allowed when | Result |
|---|---|---|
| `recordStatus` | A3 in UC-06; before Qualification is Official; Withdrawn or Disqualified with a reason. | Set the entry status and note. Use both as the reason to void only that entry's outstanding Qualification cards, if any. Invalidate any Provisional calculation that used the entry. |
| `compute` | A3; Open, or Provisional after inputs changed; each required entry has verified inputs or a recorded status. | Create or recompute Provisional Qualification. Exclude inactive entries from scores and team seeds even if their cards are Verified. Keep a status-only row. Open describes the control before a ranking exists. |
| `finalize` | A3; Provisional; entry statuses, card revisions and seed contributors still match the reviewed inputs. | Make the ranking Official; scores and counts are fixed. Withdrawn, disqualified and short-team rows have neither rank nor total. |
| `recordCutoff` | A3; Official and unpublished; equal totals cross the cutoff. | Record shoot-off ends and order the tied entries with ShootOffComparator. Scores do not change; `cutoffResolved` becomes true when every cutoff tie is ordered (DD-12). |
| `nextVersion` | A3 approves a correction affecting an Official ranking. | Start a new Provisional version. Leave the prior Official version, including its published snapshot, unchanged. |
| `publish` | A1 confirms the preview in UC-09; export succeeded and the event is locked. | Recheck eligibility, source versions and publication state. Save the snapshot, PDF and timestamp on the unpublished Official Qualification or a new Official Final version. Refuse stale or repeated confirmation. |

RankingControl's lifecycle covers only Qualification; it also saves the Official Final version at publication. Final has no lifecycle (DD-08).

#### MatchControl

| Operation | Allowed when | Result |
|---|---|---|
| `open` | A3; Ready, Scoring, ReadyToFinalize or Bye. | Show the contestants and cards, or just the advancing entry for a Bye. Reject other states without changing the match. |
| `recordForfeit` | A3 confirms a match forfeit and names a contestant as winner; Ready or Scoring; both cards issued ([BR-19](02-software-requirements.md#33-business-rules)). | Check both sides, including the winner. Void each outstanding card with the match forfeit as its reason. Retain Verified evidence. Record the winner and Forfeit and set Match.status directly to Finalized in the same transaction, without inventing scores or passing through ReadyToFinalize. |
| `recordTieEnds` | A3; ReadyToFinalize; both verified scores tie. | Record ends only for sides that shot. ShootOffComparator resolves absence at the announcement under [F-13](03-analysis-model.md#algorithm-specifications); it does not call `recordForfeit` again. |
| `recordPairing` | A1 in UC-03; the pairing names one or two entries of the event. | Create the Match as Paired. |
| `recordBye` | A1 in UC-03; Paired with one supplied entry; committee bye notice given. | Set status and outcome Bye, the winner and the bye notice reference; no cards. |
| `markReady` | A1 in UC-03; Paired; both contestants' cards issued. | Ready. |
| `lockForProgress` | ScorecardControl is processing a Match Play card. | Lock the event, then the match, and return its current state before locking the card (DD-21). |
| `cardSubmitted` | A2 submits a match card in UC-04. | The first submission changes Ready to Scoring. Further submissions leave the match in Scoring. |
| `cardVerified` | A3 verifies a match card in UC-05. | Move from Scoring to ReadyToFinalize when both cards are Verified; otherwise remain in Scoring. |
| `finalize` | A3; ReadyToFinalize; two verified cards and any required shoot-off determine a winner. | Recheck state and result under the event and match locks. Record the outcome and winner once and set Match.status to Finalized. A forfeit uses `recordForfeit`, which finalizes directly and never passes through ReadyToFinalize. |
| `readOutcomes` | A3 previews a correction in [UC-08](02-software-requirements.md#uc-08-correct-verified-score). | Return the recorded outcomes of the affected matches without changing them or setting any flags. |
| `flagForReview` | A3 approves a correction affecting a Finalized match and the preview is still current under the event lock. | Set `reviewRequired` on the match. Keep the status, outcome and winner unchanged. The flag appears in correction and publication previews and does not block publication (DD-09). |

Only a declared match forfeit closes match cards. A forfeited arrow counts as M (F-02), a bye has no cards, and absence at a shoot-off follows F-13.

The coordinator publishes without a separate lifecycle. [UC-09](02-software-requirements.md#uc-09-publish-official-results) selects the cutoff-resolved Official Qualification version from [UC-06](02-software-requirements.md#uc-06-finalize-qualification-ranking) or compiles Final from current Official sources. UC-09 displays nonblocking review flags (DD-09). Lookup requires the `publishedAt` timestamp set at publication.

### Validators and calculation policies

| Class | Operation | Purpose |
|---|---|---|
| RuleValidator | `validate`, `checkOpen` | Check event settings and positive round dimensions; `checkOpen` requires a substitution deadline for a Team or Mixed Team event. Scoring method, thresholds and tie order come from Book 3, not user settings. |
| EntryValidator | `validate`, `checkSubstitution` | Check identifiers, team composition and that each athlete's entries share one age class ([BR-02](02-software-requirements.md#33-business-rules), [BR-03](02-software-requirements.md#33-business-rules)). For a substitution the outgoing athlete must be a current member and the team must still meet BR-03 after the swap. Before the team’s first match-play card exists, a replacement must have shot Qualification for the same Member Association and division. Compare the Team Manager’s written notice time with `Event.substitutionDeadline` (Art. 11.4.5; [BR-08](02-software-requirements.md#33-business-rules)). |
| AssignmentValidator | `check`, `checkPairings`, `checkBye` | Reject duplicate target butt and position in the same detail, a position outside its detail (A and B in AB; C and D in CD), mismatched entries and cards for a bye. A pairing must name entries of the event; a bye needs the committee's bye notice, otherwise a single-entry pairing is incomplete. |
| AuthorizationPolicy | `mayVerify` | Check the Judge role and compare the user ID with the recorded enterer. Neither reassignment nor a role change permits self-verification. |
| ScoreCalculator | `calculate`, `reconcile` | Score arrows and total regular ends ([F-01](03-analysis-model.md#algorithm-specifications) to [F-04](03-analysis-model.md#algorithm-specifications)). A judge-initialled forfeited arrow retains its value but counts as M. Reconcile electronic and paper scorecards under [F-05](03-analysis-model.md#algorithm-specifications); for two paper scorecards use [F-06](03-analysis-model.md#algorithm-specifications). |
| RankingCalculator | `rank` | Order Verified qualification scores of active entries by the distance-specific counts ([F-07](03-analysis-model.md#algorithm-specifications) to [F-09](03-analysis-model.md#algorithm-specifications)). Equal keys share a rank; a tie across the cutoff needs a shoot-off. |
| SeedCalculator | `seed` | Use only eligible Verified totals of active entries. Sum the three highest for a Team, or the highest man and woman for a Mixed Team ([F-10](03-analysis-model.md#algorithm-specifications)). Mark a short team rather than inventing a seed. |
| MatchScoringPolicy | `decide` | Choose the policy by division and event type ([F-11](03-analysis-model.md#algorithm-specifications) to [F-12](03-analysis-model.md#algorithm-specifications)). A tie goes to ShootOffComparator. |
| ShootOffComparator | `compare` | Order two or more tied sides by shoot-off score, then closest-to-centre order; repeat for sides still tied; an absent side forfeits ([F-13](03-analysis-model.md#algorithm-specifications); DD-11). Used by RankingControl and MatchControl. |
| SetSystemPolicy | `decide` | Award 2 set points for a won end and 1 to each contestant for a tied end. The winning threshold is 6 for Individual or 5 for Team and Mixed Team ([F-11](03-analysis-model.md#algorithm-specifications)). |
| CumulativeScorePolicy | `decide` | Compare scores over five ends for Individual or four for Team and Mixed Team ([F-12](03-analysis-model.md#algorithm-specifications)). |
| FinalRankingCalculator | `compile` | Use confirmed medal outcomes for places 1–4. Rank other eliminated entries by stage, then by regulation average from eligible Verified arrows in the losing match. A Void card supplies no average, even with saved values. Apply DD-15 to ties and missing averages. Use Qualification rank for non-advancers; a disqualified entry has no place ([F-14](03-analysis-model.md#algorithm-specifications)). |
| ImpactAnalyzer | `analyze`, `recheck` | Trace counted cards and changes in team seed contributors. Identify affected Qualification rankings, outdated published Final versions and finalized matches to flag. Before applying [UC-08](02-software-requirements.md#uc-08-correct-verified-score), compare the arrows, ranking versions and matches with the preview. |
| LiveScoreboard | `build` | Omit Void cards, Withdrawn or Disqualified qualification entries and matches with outcome Forfeit ([BR-21](02-software-requirements.md#33-business-rules)). Recompute provisional places over the remaining Qualification rows by running total and both [F-07](03-analysis-model.md#algorithm-specifications) counts. Match Play shows set points or running score per match, without a place. Only Submitted cards show "Awaiting the Judge". |

### Persistence and transaction boundary

Persistence contains eight repositories: `EventRepository`, `EntryRepository`, `MatchRepository`, `ScorecardRepository`, `CorrectionRepository`, `RankingRepository`, `UserRepository` and `AuditRepository`. `UnitOfWork` owns the transaction, lock order, expected-revision checks and commit/rollback. Coordinators and controls do not issue SQL directly.

| Repository | Owns | Read/write rule |
|---|---|---|
| EventRepository | Tournament, Event and Round | Event locks and event configuration |
| EntryRepository | MemberAssociation, Athlete and Entry | Entry status and membership checks |
| MatchRepository | Match and outcome | Pairing, bye, forfeit and final outcome |
| ScorecardRepository | Scorecard, End and Arrow | Card assignment, revisions, values and visibility |
| CorrectionRepository | Correction | Approved changes and impact links |
| RankingRepository | Ranking and RankingEntry | Official/public snapshots; no recalculation during lookup |
| UserRepository | User and session metadata | Role, lockout and session lookup |
| AuditRepository | AuditEntry | Append-only insert in the same UnitOfWork |

A repository method called by a control queues `cardChanged` as a transactional PostgreSQL `NOTIFY`; PostgreSQL delivers it only after commit and discards it on rollback. Each application instance's ScoreFeedPublisher listens. `LiveScoreCoordinator` refreshes the round on a notification gap or reconnect, so a missed signal cannot silently leave a stale board.

### Domain classes

| Class | Key operations | Effect |
|---|---|---|
| Tournament | `covers` | Supplies the tournament name, venue and dates for the results header. |
| Event | `revise`, `open` | Groups entries and rounds for one division, gender, age class and event type. |
| Round | `isMatchPlay`, `readAffectedRounds`, `releaseRecoveryHold` | Distinguishes the Qualification Round from stages of the Match Play Round; supplies distance, ends and arrows per end. After a restore, derived recovery-hold state comes from audited card/recovery decisions: affected rounds stay held until every card is classified; unresolved cards stay flagged and block dependent finalization until resolved. |
| MemberAssociation | `identifies` | Identifies the association registering an athlete. |
| Athlete | `matches` | Identifies a competitor by athlete number. |
| Entry | `replaceMember`, `setStatus` | Holds one to three athletes. UC-06 records the entry's status and reason. Replacement is allowed only under [UC-02](02-software-requirements.md#uc-02-record-entries). |
| Match | `finalize` | Records the winner and outcome. A correction can set `reviewRequired` without changing either. |
| Scorecard | `setScorer`, `verify`, `markVoid` | Identifies an entry and round, optionally a match. Keeps assignment separate from entry and signed figures separate from calculated totals. `voidReason: Text [0..1]` is present exactly when the card is Void. A card can contain zero ends. |
| End | `sumArrows` | Holds regular or shoot-off arrows. End total and, in set play, set points are derived. |
| Arrow | `scoredValue` | Converts the entered value to points. An unentered arrow is not a miss. A forfeited arrow counts as M and retains the Judge's initials in `judgeInitials`. |
| Correction | `apply` | Changes one verified arrow and retains its old value, new value, reason, time and approving judge. |
| Ranking | `makeOfficial` | Holds Qualification or Final rows for one event and version. Only an Official version may be published; a Qualification version also needs `cutoffResolved`. |
| RankingEntry | `isRanked` | Records the entry’s rank, total and counts or its status. Links to the counted scorecards. |
| User | `hasRole` | Identifies an operator with one current role. Assignment, entry and verification are separate associations with Scorecard. |

Separate from the fourteen entities, `AuditEntry` records actor, time, target and change in the command transaction ([BR-00](02-software-requirements.md#33-business-rules); [NFR-01](02-software-requirements.md#35-non-functional-requirements)). `SessionService` handles sign-in and expiry outside competition records.

### Server contracts and file boundaries

Each provider implements a stateless interface.

| Interface | Provider |
|---|---|
| ICommand | CommandGateway |
| IRankingRead | LookupCoordinator |
| IScoreFeed | LiveScoreCoordinator |
| ISession | SessionService |
| IAccess | Access |
| IEntryFile | EntryFileReader |
| IExport | ResultExportWriter |
| IRankingRepository | RankingRepository (published queries only) |
| IUnitOfWork | UnitOfWork (locks, revision checks, commit/rollback) |

A published `RankingRef` carries the ranking ID, event, kind, version number and publication time. `RankingView` adds frozen public rows, including status-only entries and the basis for each place. Lookup and export never recalculate places from current cards. The Public Access path applies the same published-only/read-only rule to lookup, cache and feed requests before any repository call.

`ScoreFeed` starts with all visible rows, each with an opaque key stable within the round. `ScoreboardUI` applies each numbered update in order, deleting the listed keys and replacing or adding the changed rows. Reconnection replaces the entire display, even if the new set is empty. The feed never includes internal notes or closure reasons.

## 6. Database design

Figure 13 shows fourteen domain tables, two link tables for team membership and counted scorecards, and a separate audit table.

![PostgreSQL tables, keys and constraints](../diagrams/design/database-schema.png)

Figure 13. PostgreSQL tables, keys and constraints. [Open image](../diagrams/design/database-schema.png).

| Tables | Keys and integrity boundary |
|---|---|
| `tournament`, `event`, `round` | Each event belongs to a tournament; each round belongs to an event. `event.age_class` is one of Open, U21, U18, U15 or 50+; `event.substitution_deadline` holds the Art. 11.4.5 deadline. Positive distance, end count and arrows per end define the round. |
| `member_association`, `athlete` | Each athlete references the registering Member Association. |
| `entry`, `entry_member` | An entry belongs to an event. Withdrawn and Disqualified require a nonblank `status_note`. The link key is `(entry_id, athlete_id)`. EntryValidator checks composition, eligibility and substitution timing. `notice_received_at` stores the written notice time for replacements only. Audit the membership change and receipt time. |
| `match` | Round and match number identify a supplied pairing, initially Paired. Contested matches require two distinct entries. A bye has one entry and the committee's `bye_notice`. The winner must be a contestant. `review_required` preserves the finalized outcome. |
| `user`, `scorecard` | A card keeps its number and unique `(round_id, entry_id, match_id)` even when Void. Treat null match IDs as equal. Target butt, detail and position are unique per round; A/B require AB, C/D require CD. `assigned_to` controls access. Reassignment preserves `entered_by`, which must differ from `verified_by`. Signed originals support [F-05](03-analysis-model.md#algorithm-specifications)/F-06. |
| `end`, `arrow`, `correction` | A card may have no ends. Each end belongs to one card or, for cutoff shoot-offs, one tied ranking row. Each arrow belongs to an end and stores its value, forfeiture, judge initials and closest rank. Corrections reference a Verified arrow and the approving judge. Closing a card preserves its ends and arrows. |
| `ranking`, `ranking_entry`, `ranking_entry_card` | `(event_id, kind, version)` is unique; equal ranks are valid. Link only eligible Verified card revisions. Status-only rows have no counted cards. A Final version references its source Qualification version. Publication freezes `ranking.snapshot`, `published_at` and `pdf` together. A correction creates a new version rather than editing a publication. |
| `audit_entry` | Append-only [BR-00](02-software-requirements.md#33-business-rules) evidence. Write with the domain change or roll both back. |

`scorecard.void_reason` is nullable text. A check requires a nonblank reason when `status = 'Void'` and NULL in every other state. The closing write increments `revision` once. An already Verified card keeps its state and revision when its entry withdraws or its match is forfeited.

Quote reserved SQL identifiers such as `"user"` and `"end"`. Scoring evidence determines card and end totals, counts and set points. Ranking rows store snapshots. [UC-10](02-software-requirements.md#uc-10-look-up-published-results) requires Official status and a non-null `published_at`.

`ranking.snapshot` (JSONB) preserves reviewed public rows, the rule version and each placing basis. Qualification retains totals, applicable countbacks and any cutoff shoot-off order. Final retains medal results, nonqualifiers' Qualification places or elimination stages with losing-match figures (F-14). Preserve a declared forfeit and its winner. Store the regulation average rounded to three decimals only when eligible Verified arrows exist; otherwise omit it rather than recording zero. For shoot-off losses, store the indicator, sum and arrow count for exact comparison. Status-only rows omit rank, total and counts.

## 7. PIM and PSM grouping

The PIM describes platform-independent structure and behavior. The PSM specifies HTTPS with JSON requests, browser and server runtimes, off-host backups (Figure 12) and PostgreSQL 16 (Figure 13). The server framework and programming language remain open.

| Group | Figures | Classification basis |
|---|---|---|
| PIM | [Context](../diagrams/analysis/context.png) to [Boundaries](../diagrams/analysis/external-boundary-classes.png) | The context and boundary classes identify users and their points of contact with ARS. |
| PIM | [Use cases](../diagrams/requirements/use-case.png) to [Correction and publication](../diagrams/requirements/business-process-p2.png) | The use cases and activity diagrams describe the work of the four actors. |
| PIM | [Entities](../diagrams/analysis/entity-classes.png) | The entity model describes competition data and relationships before mapping them to tables. |
| PIM | [Control hierarchy](../diagrams/analysis/control-classes.png) | The hierarchy groups classes by responsibility. |
| PIM | [UC-01 sequence](../diagrams/analysis/sequence/UC-01-configure-event.png) to [UC-11 communication](../diagrams/analysis/communication/UC-11-view-live-scores.png) | Sequence and communication diagrams show how objects collaborate in all eleven use cases. |
| PIM | [Scorecard](../diagrams/analysis/state/scorecard.png) to [Ranking](../diagrams/analysis/state/ranking.png) | The scorecard, match and ranking lifecycles specify business events and guards. |
| PIM | [Integrated communication](../diagrams/design/integrated-communication.png), [Client structure](../diagrams/design/client-structure.png) and [Preliminary architecture](../diagrams/design/preliminary-architecture.png) | Shared participants, client boundaries and messages define the preliminary subsystems. |
| PIM | [Packages](../diagrams/design/packages.png), [Components](../diagrams/design/components.png), [Domain entities](../diagrams/design/design-classes-p1.png) to [Boundaries and interfaces](../diagrams/design/design-classes-p3.png) | Packages, components and design classes specify logical dependencies and contracts. |
| PSM | [Improved architecture](../diagrams/design/improved-architecture.png) | The improved design specifies SQL row locks (`SELECT … FOR UPDATE`) and transaction boundaries. |
| PSM | [Concurrent tasks](../diagrams/design/task-architecture.png) | Browser and server tasks use HTTPS, SSE and pooled PostgreSQL connections. The archiver copies WAL segments to the backup store. |
| PSM | [Submit](../diagrams/design/design-sequence-uc04-submit.png) to [Publish](../diagrams/design/design-sequence-uc09-publish.png) | The design sequences show SQL locks, audit writes and commit order in UC-04 and UC-09. |
| PSM | [Deployment](../diagrams/design/deployment.png) | The diagram places the web client, server executable, database and backup artifacts on devices and identifies the protocols and device counts. |
| PSM | [Database schema](../diagrams/design/database-schema.png) | The physical schema defines PostgreSQL tables, keys and constraints. |

In UC-06, RankingUI sends the new status and reason. In UC-07, MatchResultUI sends the confirmed winner. The service selects the affected cards under lock. Neither client supplies a card list, and there is no public `voidCard` endpoint.

| PIM element | Platform mechanism | Notes |
|---|---|---|
| Boundary class (ScoreEntryUI, PublicationUI, …) | Browser page calling the REST endpoints below | Requests and responses carry identifiers and values, never stored records. |
| ICommand, CommandGateway | One authenticated HTTPS endpoint per operator command | Check role and applicable assignment (DD-02). Only UC-06 and UC-07 can invoke `voidCard` internally. |
| Coordinator and state dependent control | Server code that opens one database transaction per write command (UnitOfWork in Figures 10 and 11) | Publication renders the PDF before the transaction, then runs the locked recheck inside it (DD-06). |
| Algorithm and business-logic classes | Stateless server code | MatchScoringPolicy strategies are selected by division and event type (DD-18). |
| Entity class | PostgreSQL table of Figure 13 | Compare `scorecard.revision` with `expectedVersion`. Identify each ranking by event, kind and `ranking.version`. |
| Event, match and card locks | `SELECT … FOR UPDATE` on the applicable `event`, `match` and `scorecard` rows, in that order | Lock cards by number and recheck before writing. Hold until commit or rollback (DD-03, DD-06, DD-21). |
| AuditEntry | `INSERT INTO audit_entry` inside the caller's transaction | An audit row cannot commit without its change (DD-04). |
| IEntryFile, IExport | CSV reader and PDF/CSV writer modules | Replaceable without touching coordinators (DD-19). |
| IRankingRepository | Require `status = 'Official'` and `published_at IS NOT NULL` for list, detail and export. | Filter the list by event and kind. Fetch the selected snapshot by ranking ID, never by the latest version (DD-19, DD-07). |
| IScoreFeed | HTTPS `text/event-stream`; first event: all rows. Later events: changed rows and removed row keys. | Apply numbered events in send order. The first event on reconnect replaces every row (DD-23). |

Protected endpoints return 401 for a missing or expired session and 403 for the wrong role or card assignment. `If-Match` carries the card revision or ranking version. A stale write or an invalid state transition, including a write to a Void card, returns 409. Invalid input returns 422 with itemized errors.

Anyone can view live scores and published results through Public Access; the web tier rate-limits and caps these reads before they reach the Public pool. In UC-10, an empty search returns 200. An unknown or unpublished ranking ID returns 404. Only the Results Manager (A1) can export a ranking.

| Use case | Method and path | PIM operation | Main responses |
|---|---|---|---|
| Sign-in | `POST /api/session` | `SessionService.login` | 200, 401 |
| [UC-01](02-software-requirements.md#uc-01-configure-event) | `POST /api/tournaments/{tournamentId}/events`; `PUT /api/events/{eventId}`; `POST /api/events/{eventId}/open` | `EventConfigCoordinator.saveEvent`, `reviseEvent`, `openEvent` | 200, 201, 401, 403, 409, 422 |
| [UC-02](02-software-requirements.md#uc-02-record-entries) | `POST /api/events/{eventId}/entries/check`; `POST /api/events/{eventId}/entries`; `POST /api/entries/{entryId}/substitutions` | `EntryCoordinator.checkEntries`, `saveEntries`, `substitute` | 200, 201, 401, 403, 422 |
| [UC-03](02-software-requirements.md#uc-03-prepare-scorecards) | `GET /api/rounds/{roundId}`; `POST /api/rounds/{roundId}/matches`; `POST /api/rounds/{roundId}/scorecards`; `POST /api/matches/{matchId}/bye`; `PUT /api/scorecards/{cardNo}/scorer` | `ScorecardSetupCoordinator.loadRound`, `recordPairings`, `createCards`, `recordBye`, `reassignScorer` | 200, 201, 401, 403, 409, 422 |
| [UC-04](02-software-requirements.md#uc-04-enter-scorecard) | `GET /api/scorecards/{cardNo}`; `PUT /api/scorecards/{cardNo}/draft`; `POST /api/scorecards/{cardNo}/submit` | `ScorecardControl.saveDraft`, `submit` | 200, 401, 403, 409, 422 |
| [UC-05](02-software-requirements.md#uc-05-verify-scorecard) | `POST /api/scorecards/{cardNo}/verify`, `/return`, `/hold`, `/release`; `PUT /api/scorecards/{cardNo}/arrows/{arrowNo}` | `ScorecardControl.verify`, `returnCard`, `hold`, `release`, `enterDecidedValue` | 200, 401, 403, 409, 422 |
| [UC-06](02-software-requirements.md#uc-06-finalize-qualification-ranking) | `PUT /api/entries/{entryId}/status`; `POST /api/events/{eventId}/qualification`; `POST /api/rankings/{rankingId}/finalize`, `/cutoff` | `RankingControl.recordStatus`, `compute`, `finalize`, `recordCutoff` | 200, 401, 403, 409, 422 |
| [UC-07](02-software-requirements.md#uc-07-finalize-match-result) | `GET /api/matches/{matchId}`; `POST /api/matches/{matchId}/shoot-off`, `/forfeit`, `/finalize` | `MatchControl.open`, `recordTieEnds`, `recordForfeit`, `finalize` | 200, 401, 403, 409, 422 |
| [UC-08](02-software-requirements.md#uc-08-correct-verified-score) | `POST /api/corrections/preview`; `POST /api/corrections` | `CorrectionCoordinator.preview`, `apply` | 200, 401, 403, 409, 422 |
| [UC-09](02-software-requirements.md#uc-09-publish-official-results) | `POST /api/events/{eventId}/rankings/preview`; `POST /api/events/{eventId}/rankings/publish` | `PublicationCoordinator.preview`, `publish` | 200, 401, 403, 409, 503 when the export fails |
| [UC-10](02-software-requirements.md#uc-10-look-up-published-results) | `GET /api/rankings?event={eventId}&kind={kind}`; `GET /api/rankings/{rankingId}`; `GET /api/rankings/{rankingId}/export?format=pdf\|csv` | `LookupCoordinator.find`, `detail`, `export` | 200, 404, 422; export only: 401, 403 |
| [UC-11](02-software-requirements.md#uc-11-view-live-scores) | `GET /api/rounds/{roundId}/live` (`text/event-stream`) | `LiveScoreCoordinator.subscribe`; `unsubscribe` when the stream closes | 200, 404 |

## 8. Resolved and unresolved requirements

Resolved decisions in this document include four client boundaries, a four-tier deployment, two stateless application instances, separate Operator/Public pools, repository-only SQL access, after-commit live-score signalling, and PITR with manual receipt reconciliation. The following remain open or unmeasured; they are not implementation claims.

| ID | Open point | Current treatment | Needed before implementation or release |
|---|---|---|---|
| U1 | NFR-07 submit p95 and NFR-08 worklist p95 | Proposed worker/pool settings; no runtime measurement | Load test 300 valid submissions and concurrent worklist reloads |
| U2 | NFR-09 live scoreboard latency and the 1,000-viewer stress target | 300 boards are the SLA; 1,000 viewers are a stress/design target | Measure p95 feed latency, reconnect behavior, pool exhaustion and rejected writes |
| U3 | RTO 30 minutes and RPO 5 minutes | `ars-restore`, hot standby and WAL archive are designed; not rehearsed | Restore a base backup, replay WAL, promote, repoint both applications and compare receipts |
| U4 | Venue/web-tier single-point-of-failure | Accepted trade-off in DD-30 | Decide whether a second web edge or venue-network fallback is required |
| U5 | Device receipt format and trust | BR-23 compares card, revision, state and server time; receipt submission and retention are unspecified | Define signed/identified receipt format, retention and A1's review evidence |
| U6 | Production framework, hosting and PostgreSQL sizing | PSM names HTTPS, SSE and PostgreSQL 16; framework and final machine sizes remain open | Select the runtime, deployment manifests, firewall rules and measured connection budget |
| U7 | Exact external rule revision at event time | Analysis cites the current World Archery versions | Freeze and archive the rule PDFs used for a competition |

## References

- [Archery Recorder: Software Requirements Specification](02-software-requirements.md) and [Archery Recorder: Analysis Model](03-analysis-model.md).
- World Archery, Book 3: Target Archery, [version 2026-01-27](https://extranet.worldarchery.sport/documents/index.php/Rules/Rule_Book_versions/2026-01-27/EN-Book_3_-_2026-01-27_Version.pdf) and [differences 2026-08-15](https://extranet.worldarchery.sport/documents/index.php/Rules/Rule_Book_versions/2026-08-15/EN/EN-Book_3_-_Differences_-_2026-08-15_Version.pdf) (Art. 12.6).
- [ISO/IEC/IEEE 42010:2022, Software, systems and enterprise: Architecture description](https://www.iso.org/standard/74393.html).
- [arc42 architecture documentation template](https://arc42.org/overview).
- Hassan Gomaa, [Software Modeling and Design: UML, Use Cases, Patterns, and Software Architectures](https://www.cambridge.org/core/books/software-modeling-and-design/DA17C2788FE8B1D60CFE0D9E3E2FF213), Cambridge University Press, 2011.
- PostgreSQL 16: [constraints](https://www.postgresql.org/docs/16/ddl-constraints.html), [explicit locking](https://www.postgresql.org/docs/16/explicit-locking.html) and [partial indexes](https://www.postgresql.org/docs/16/indexes-partial.html).
