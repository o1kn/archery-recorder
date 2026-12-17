# Architecture and detailed design

Use case traceability across documents: [00 · Use case traceability](00-brief-traceability.md#use-case-traceability).

The architecture and class design follow the [analysis model](03-analysis-model.md).

## 1. From communication diagrams to architecture

Figure 1 merges the eleven communication diagrams into one. Each object appears once, and each link lists, per use case, the numbers of every message it carries; the table after the figure names every message on each link, with its direction. ScorecardControl handles entry and independent review. RankingControl and MatchControl ask it to close outstanding cards after a withdrawal, disqualification or match forfeit.

The dashed frames are the subsystem boundaries read from Figure 1. The user interaction objects each actor uses form that actor's client. Coordinators, controls and algorithms group into the service modules by the use cases they serve, and the entities form the database. Figure 2 keeps exactly these boundaries.

Figure 2 applies Gomaa's Multiple Client/Single Service pattern (§15.2.1). The screens used by each actor form a client subsystem. All four clients use ARSService, which runs the coordinators and controls against one database. Each client association reads 0..* : 1 because any number of sessions for that role can use the same service.

![Integrated communication diagram](../diagrams/design/integrated-communication.png)

Figure 1. Integrated communication diagram with client and service subsystem frames. [Open image](../diagrams/design/integrated-communication.png).

| Link | Messages by use case (→ from the first object to the second) |
|---|---|
| :Arrow — :CorrectionCoordinator | **UC-08**: ← 3 readValue; ← 12 setValue |
| :Arrow — :MatchControl | **UC-07**: ← 18 record |
| :AssignmentValidator — :ScorecardSetupCoordinator | **UC-03**: ← 7 checkPairings; ← 14 checkBye; ← 22 check |
| :Athlete — :EntryCoordinator | **UC-02**: ← 6 findByNumbers; ← 11 findByNumbers; ← 13 findOrRegister |
| :AuthorizationPolicy — :ScorecardControl | **UC-05**: ← 3 mayVerify |
| :Correction — :CorrectionCoordinator | **UC-08**: ← 11 «create» createCorrection |
| :CorrectionCoordinator — :CorrectionUI | **UC-08**: ← 2 preview; → 7 return impact preview and review flags; ← 9 apply; → 15 return correction applied; outdated published Final versions listed; → 16 return fresh preview required |
| :CorrectionCoordinator — :ImpactAnalyzer | **UC-08**: → 4 analyze; ← 5 return affected rankings and matches; → 10 recheck |
| :CorrectionCoordinator — :LiveScoreCoordinator | **UC-11**: → 8 «signal» cardChanged |
| :CorrectionCoordinator — :MatchControl | **UC-08**: → 6 readOutcomes; → 14 flagForReview |
| :CorrectionCoordinator — :RankingControl | **UC-08**: → 13 nextVersion |
| :CorrectionUI — :Judge | **UC-08**: ← 1 Select verified scorecard and identify arrows, new values and reason; ← 8 Approve correction; ← 17 Discard preview without changing scores or results |
| :End — :MatchControl | **UC-07**: ← 17 addShootOffEnd |
| :End — :RankingControl | **UC-06**: ← 22 recordShootOff |
| :Entry — :EntryCoordinator | **UC-02**: ← 14 createEntry; ← 22 replaceMember |
| :Entry — :RankingControl | **UC-06**: ← 5 setStatus; ← 9 readStatusAndMembers |
| :EntryCoordinator — :EntryFileReader | **UC-02**: → 3 readRows; ← 4 return entry rows |
| :EntryCoordinator — :EntryListUI | **UC-02**: ← 2 checkEntries; → 8 return valid entries and errors; ← 10 saveEntries; → 15 return registered entries; → 16 return issues; nothing saved; ← 18 substitute; → 23 return revised team with unchanged seed; → 24 return refusal reason and original team |
| :EntryCoordinator — :EntryValidator | **UC-02**: → 7 validate; → 12 validate; → 21 checkSubstitution |
| :EntryCoordinator — :Event | **UC-02**: → 19 readSubstitutionDeadline |
| :EntryCoordinator — :MemberAssociation | **UC-02**: → 5 identifyAssociations |
| :EntryCoordinator — :Scorecard | **UC-02**: → 20 findCards |
| :EntryListUI — :ResultsManager | **UC-02**: ← 1 Select event and supply entry rows or file; ← 9 Confirm valid entries; ← 17 Supply team, outgoing member, replacement and notice time |
| :Event — :EventConfigCoordinator | **UC-01**: ← 8 «create» createDraft; ← 15 revise; ← 20 readDetails; ← 22 open |
| :EventConfigCoordinator — :EventConfigUI | **UC-01**: ← 5 saveEvent; → 10 return Draft event; ← 12 reviseEvent; → 16 return revised Draft event; → 17 return issues; Draft unchanged; ← 19 openEvent; → 23 return open event; → 24 return issues; event stays Draft; → 25 return issues; nothing saved |
| :EventConfigCoordinator — :Round | **UC-01**: → 9 «create» createRound |
| :EventConfigCoordinator — :RuleValidator | **UC-01**: → 7 validate; → 14 validate; → 21 checkOpen |
| :EventConfigCoordinator — :Tournament | **UC-01**: → 6 findEvent; → 13 findOtherEvent |
| :EventConfigUI — :ResultsManager | **UC-01**: ← 1 Add event request; → 2 return Event form; ← 3 Select tournament; enter category and Team substitution deadline; ← 4 Enter round kind, stage, distance, ends and arrows per end; ← 11 Change event or round settings; ← 18 Confirm and open event |
| :FinalRankingCalculator — :PublicationCoordinator | **UC-09**: ← 6 compile; → 7 return final places |
| :Judge — :MatchResultUI | **UC-07**: → 1 Select match; → 6 Confirm forfeit and winning entry; → 15 Enter shoot-off arrow values and closest order, or absence at announcement; → 22 Confirm winner |
| :Judge — :RankingUI | **UC-06**: → 1 Select Qualification Round; → 2 Supply entry status and reason; → 17 Confirm qualification ranking; → 20 Enter cutoff shoot-off evidence or absence at announcement |
| :Judge — :VerificationUI | **UC-05**: → 1 Select submitted scorecard; ← 6 return Compare both signed scorecards; → 7 Re-enter final arrow value as decided; → 14 Verify reviewed values; → 18 Supply return reason; → 21 Hold for review; → 24 Release held card |
| :LiveScoreCoordinator — :LiveScoreboard | **UC-11**: → 4 build; → 10 build |
| :LiveScoreCoordinator — :RankingControl | **UC-11**: ← 7 «signal» cardChanged |
| :LiveScoreCoordinator — :ScoreboardUI | **UC-11**: ← 2 subscribe; → 5 return all current Unofficial rows; → 11 «signal» push; ← 14 unsubscribe |
| :LiveScoreCoordinator — :Scorecard | **UC-11**: → 3 readLive; → 9 readLive |
| :LiveScoreCoordinator — :ScorecardControl | **UC-11**: ← 6 «signal» cardChanged |
| :LookupCoordinator — :LookupUI | **UC-10**: ← 2 find; → 4 return none; → 5 return published versions and times; ← 7 detail; → 9 return saved rows and placing basis; ← 11 export; → 13 return file with version and publication time |
| :LookupCoordinator — :Ranking | **UC-10**: → 3 findPublished; → 8 readSnapshot |
| :LookupCoordinator — :ResultExportWriter | **UC-10**: → 12 write |
| :LookupUI — :ResultsManager | **UC-10**: ← 1 Select event and ranking kind; ← 6 Select ranking version; ← 10 Choose PDF or CSV |
| :Match — :MatchControl | **UC-03**: ← 9 «create» createMatch; ← 16 setBye; ← 26 setReady · **UC-07**: ← 3 readEntriesAndStatus; ← 4 readBye; ← 10 finalize; ← 24 finalize |
| :Match — :PublicationCoordinator | **UC-09**: ← 4 readSources; ← 13 recheck |
| :MatchControl — :MatchResultUI | **UC-07**: ← 2 open; → 5 return advancing entry; no cards or scores; ← 7 recordForfeit; → 11 return winner and Forfeit recorded; ← 16 recordTieEnds; → 21 return winner and basis; ← 23 finalize; → 25 return outcome and winner recorded; → 26 return missing verified card; → 27 return action refused |
| :MatchControl — :MatchScoringPolicy | **UC-07**: → 13 decide; ← 14 return winner or tie |
| :MatchControl — :Scorecard | **UC-07**: → 12 readMatchCards |
| :MatchControl — :ScorecardControl | **UC-04**: ← 19 markScoring · **UC-05**: ← 17 markReadyToFinalize · **UC-07**: → 8 voidCard |
| :MatchControl — :ScorecardSetupCoordinator | **UC-03**: ← 8 recordPairing; ← 15 recordBye; ← 25 markReady |
| :MatchControl — :ShootOffComparator | **UC-07**: → 19 compare; ← 20 return shoot-off order and remaining tie |
| :PublicationCoordinator — :PublicationUI | **UC-09**: ← 2 preview; → 5 return blockers; no publication; → 8 return placing preview and review flags; ← 10 publish; → 16 return published version and download; → 17 return stale or repeated preview; → 18 return export failed; previous snapshot remains |
| :PublicationCoordinator — :Ranking | **UC-09**: → 3 readState; → 12 recheck; → 14 saveOfficialFinal; → 15 setPublishedAt |
| :PublicationCoordinator — :ResultExportWriter | **UC-09**: → 11 write |
| :PublicationUI — :ResultsManager | **UC-09**: ← 1 Select event and Qualification or Final results; ← 9 Publish reviewed ranking; ← 19 Discard preview |
| :Ranking — :RankingControl | **UC-06**: ← 14 saveProvisional; ← 19 makeOfficial |
| :RankingCalculator — :RankingControl | **UC-06**: ← 12 rank |
| :RankingControl — :RankingEntry | **UC-06**: → 15 link; → 25 setCutoffPlace |
| :RankingControl — :RankingUI | **UC-06**: ← 3 recordStatus; → 4 return status change refused; ← 8 compute; → 11 return missing evidence; → 16 return provisional places, seeds and cutoff ties; ← 18 finalize; ← 21 recordCutoff; → 26 return cutoff status; → 27 return recomputation required |
| :RankingControl — :Scorecard | **UC-06**: → 10 findVerified |
| :RankingControl — :ScorecardControl | **UC-06**: → 6 voidCard |
| :RankingControl — :SeedCalculator | **UC-06**: → 13 seed |
| :RankingControl — :ShootOffComparator | **UC-06**: → 23 compare; ← 24 return shoot-off order and remaining ties |
| :ResultsManager — :ScorecardSetupUI | **UC-03**: → 1 Select round; → 5 Enter the committee's supplied pairings; → 12 Identify entry advancing by bye and the committee's bye notice; → 19 Assign target butt, position, detail and scorer to each entry; → 30 Select an issued card and its new Scorer |
| :Round — :ScorecardSetupCoordinator | **UC-03**: ← 3 readSheet; ← 21 readSheet |
| :ScoreCalculator — :ScoreEntryUI | **UC-04**: ← 10 calculate |
| :ScoreCalculator — :ScorecardControl | **UC-04**: ← 17 calculate · **UC-05**: ← 11 reconcile; ← 12 reconcile |
| :ScoreEntryUI — :ScorecardControl | **UC-04**: → 2 open; ← 4 return card unavailable; ← 5 return return reason and previous values; → 12 saveDraft; ← 14 return draft refused; → 16 submit; ← 20 return submitted card; ← 21 return submission errors |
| :ScoreEntryUI — :Scorer | **UC-04**: ← 1 Select assigned card or type paper card number; → 6 return Check entry and number against paper scorecard; ← 7 Enter arrow values in descending order for each end; M for a miss; ← 8 Keep arrow value and mark forfeited as initialled by the judge; ← 9 Record card pair, written total and number of 10s and Xs or 9s; ← 11 Save draft; ← 15 Confirm athlete and scorer signatures |
| :ScoreboardUI — :Viewer | **UC-11**: ← 1 Select event and round; → 12 «signal» Show reconnecting notice; ← 13 Close the board |
| :Scorecard — :ScorecardControl | **UC-03**: ← 24 «create» createCard; ← 33 setScorer · **UC-04**: ← 3 findAssigned; ← 13 storeDraft; ← 18 submit · **UC-05**: ← 5 readEvidence; ← 9 setArrowValue; ← 16 verify; ← 20 setReturned; ← 23 setOnHold; ← 26 setSubmitted · **UC-06**: ← 7 markVoid · **UC-07**: ← 9 markVoid |
| :ScorecardControl — :ScorecardSetupCoordinator | **UC-03**: ← 23 issue; ← 32 reassign |
| :ScorecardControl — :VerificationUI | **UC-05**: ← 2 openForVerification; → 4 return review denied; ← 8 enterDecidedValue; ← 10 reconcile; → 13 return totals and missing figures; ← 15 verify; ← 19 returnCard; ← 22 hold; ← 25 release; → 27 return review refused |
| :ScorecardSetupCoordinator — :ScorecardSetupUI | **UC-03**: ← 2 loadRound; → 4 return round sheet; ← 6 recordPairings; → 10 return recorded pairings; → 11 return issues; no match recorded; ← 13 recordBye; → 17 return bye recorded; entry advances; → 18 return issues; bye refused; ← 20 createCards; → 27 return new card numbers; → 28 return existing card numbers only; → 29 return conflicts; none issued; ← 31 reassignScorer; → 34 return new assignment; → 35 return refusal; assignment unchanged |

![Preliminary architecture derived from shared participants](../diagrams/design/preliminary-architecture.png)

Figure 2. Preliminary architecture: four role-specific clients share one service. [Open image](../diagrams/design/preliminary-architecture.png).

## 2. Design decisions and transformations

| ID | Decision | Alternative considered | Rationale |
|---|---|---|---|
| DD-01 | Give each actor (A1 to A4) a client subsystem. Ship the four sets of screens in one web client that calls ARSService. | One set of screens for everyone; a separately installed application for each role. | Scorers need assigned cards, while viewers need only public results. Separate views keep unrelated commands out of sight. One application lets A1 and A4 share LookupUI without duplicating code. The server still checks access (DD-02). |
| DD-02 | The server checks the session, role, a Scorer's card assignment and the requested transition. | Trust screen controls. | A direct request must not bypass assignment or allow a judge to verify their own entry. |
| DD-03 | Lock the card before checking assignment, state and the caller's expected revision. Reject writes to Void cards. | Accept the last arrival. | An open screen may still show a card that another operator has changed, reassigned or closed. |
| DD-04 | Write the [BR-00](02-software-requirements.md#33-business-rules) audit row in the same transaction. | Write it after commit. | A later failure would leave the committed change unaudited. |
| DD-05 | Query current records whenever an authorized list opens or reloads. Omit Void cards from pending work. | Trust the last displayed list. | A cached list can miss submissions, verifications or publications and still show closed cards as awaiting review ([NFR-03](02-software-requirements.md#35-non-functional-requirements)). |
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
| DD-16 | Implement Multiple Client/Single Service (Gomaa §15.2.1) across three tiers: browsers, one modular application server and a database server. Within the service, calls run from boundary to coordinator, control and entity. | Synchronize client copies later; allow direct database writes from browsers. | One authoritative copy prevents conflicting scores across devices. Browsers cannot enforce DD-02 reliably. Downward calls keep each rule in one class instead of every screen. |
| DD-17 | Browsers wait for replies except on the read-only scoreboard stream (DD-23). | Queue submissions and publications for later processing. | A2 needs confirmation that the card was saved (UC-04 step 4). A1 needs the published version number (UC-09). A queue would delay both replies. Performance under the NFR-02 load remains unmeasured. |
| DD-18 | MatchControl calls the abstract MatchScoringPolicy. Division and event type select SetSystemPolicy or CumulativeScorePolicy (Strategy pattern). | Branch by scoring method within MatchControl. | F-11 and F-12 differ in end count and winner selection. Each strategy can be tested against its formula. Rule changes leave the match lifecycle in MatchControl intact. |
| DD-19 | Coordinators use IEntryFile and IExport adapters for files. IRankingRepository exposes only published ranking queries. | Coordinators parse CSV and query ranking tables directly. | Only the reader changes if the committee revises its entry format. Lookup cannot retrieve unpublished versions (DD-07). |
| DD-20 | Keep a base backup on a separate machine before each competition day. PostgreSQL copies completed write-ahead log (WAL) segments there. Set `archive_timeout` to 4 minutes and monitor transfer lag. During an outage use [BR-13](02-software-requirements.md#33-business-rules) paper cards. After recovery, check each card by number and enter missing values only if it remains editable. | Keep backups on the database host; run a second live database; synchronize offline browser copies. | Losing the host would also lose its local backups. Four minutes leaves one minute for copying within the [NFR-10](02-software-requirements.md#35-non-functional-requirements) loss limit. A delayed copy can still miss the target. Rehearse the restore and check both limits. Paper preserves scores without operating a second live database or merging conflicting copies. |
| DD-21 | Lock the event for substitution, card issue, ranking and match writes, correction and publication. For match progress or a forfeit, lock the match next. Lock affected cards in card-number order, then recheck inputs. | Lock only the ranking, match or card being edited. | The [concurrent task analysis](#concurrent-tasks) shows why submission and verification must serialize with forfeits. The event lock also prevents a substitution during card issue or a correction between checking and confirming a ranking (S10). Qualification submissions need only a card lock (S7). |
| DD-22 | One `Entry` class covers Individual, Team and Mixed Team. `Event.type` fixes membership at 1, 3 or 2 athletes respectively. | Specialize Entry into IndividualEntry, TeamEntry and MixedTeamEntry. | All three share attributes and associations with cards, matches and rankings. Only behavior varies by `Event.type`: EntryValidator checks composition and substitution ([BR-03](02-software-requirements.md#33-business-rules), [BR-08](02-software-requirements.md#33-business-rules)), SeedCalculator handles seeding (F-10) and policies handle match scoring (F-11 to F-13). |
| DD-23 | Use Subscription/Notification (Gomaa §17.6.2). Register the server-sent event (SSE) stream before sending the full round. After commit, queue `cardChanged` for changes to scores, status or visibility. ScoreFeedPublisher rereads the round and sends changed rows and removed row keys in one numbered update. Reconnect replaces all rows. | Browsers poll every few seconds; or a WebSocket. | A removal can change other places. Sending only new scores would leave the old row on open boards. One-way SSE over HTTPS suffices. Polling 300 boards every 3 seconds would add about 100 mostly empty requests per second at peak ([NFR-09](02-software-requirements.md#35-non-functional-requirements)). A failed push cannot undo a score. |
| DD-24 | Build live rows from current cards, entry statuses and match outcomes. Filter before assigning provisional places. There is no live-score table. | Update a scoreboard table in each scoring transaction; read published versions. | A Verified card can remain on file after its entry withdraws or its match ends by forfeit. Published versions arrive too late for live display ([BR-21](02-software-requirements.md#33-business-rules)). |

In the analysis sequences and communication diagrams, a message names the work the receiving object does. The design specifies the receiving class, parameter types and return type. Figures 10 and 11 also show which checks and writes share a transaction.

| Analysis artifact | Design transformation | Result |
|---|---|---|
| External and boundary classes | One command or query per screen; commands need a session, A4 queries do not. | Browser screens and server interfaces. |
| Entity diagram | Map ownership and versions to keys and constraints. | Design classes and database schema. |
| Three control statecharts | Guard scorecard, match and ranking transitions by role, state and the applicable Book 3 policy. | ScorecardControl, MatchControl and RankingControl. |
| UC-03 `reassignScorer` | `ScorecardSetupCoordinator.reassignScorer(card: CardId, scorer: UserId, expectedVersion: Integer): CardRef` | Return the new revision. The recorded enterer stays the same. |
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

The ATAM-style utility tree rates each scenario for Figure 2 by tournament importance and design difficulty (H = high, M = medium, L = low). S5 and S6 use [NFR-10](02-software-requirements.md#35-non-functional-requirements) for server recovery and [BR-13](02-software-requirements.md#33-business-rules) for paper records during an outage.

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
| S1. Two [UC-04](02-software-requirements.md#uc-04-enter-scorecard) changes cite one revision ([IF-15](02-software-requirements.md#34-external-interfaces)). | One must lose; the two sets of arrows cannot merge. | DD-03 rejects the stale write for that card only. |
| S2. A judge tries to verify a card they entered, or A2 submits values to a card assigned to another Scorer ([NFR-04](02-software-requirements.md#35-non-functional-requirements)). | Neither request may be served. | DD-02 checks identity, role and card assignment at the server. |
| S3. A3 corrects a score after A1 previews a ranking ([NFR-01](02-software-requirements.md#35-non-functional-requirements)). | Releasing the stale preview would publish wrong figures. | DD-06 compares the ranking version and its sources under the event lock and rejects the preview. |
| S4. PDF rendering or the publication transaction fails ([NFR-05](02-software-requirements.md#35-non-functional-requirements)). | A reader must not see a partial publication. | Render before commit. Roll back the snapshot, timestamp and audit row together; the prior published version remains available. |
| S5. The application server, database server or venue network fails during a qualification end. | Scorers cannot reach ARS, but shooting must continue. | Keep scoring on paper (BR-13). For a server failure, restart the application or restore the base backup and replay archived WAL on a standby machine. Resume service within 30 minutes (NFR-10, DD-20). |
| S6. Service returns after S5. | A lost reply leaves A2 unsure whether a submission succeeded. The last WAL segment may not have reached the backup store. | In rehearsal, check that no commit older than 5 minutes at failure was lost (NFR-10). A2 reopens each card by number in [UC-04](02-software-requirements.md#uc-04-enter-scorecard), checks status and revision (NFR-06), and fills gaps only on editable cards. Apply [F-06](03-analysis-model.md#algorithm-specifications) to two paper copies. |
| S7. 300 valid submissions arrive in the minutes after an end ([NFR-02](02-software-requirements.md#35-non-functional-requirements)). | p95 must stay within 2 seconds; a shared lock can queue Scorers. | Each submission has its own request task (Figure 4). Qualification submissions lock only the card (DD-03). Match submissions also lock the event and match to serialize progress with a forfeit (DD-21). Test both workloads; the effect on NFR-02 remains unmeasured. |
| S8. World Archery changes a match scoring or shoot-off rule. | A rule repeated in several controls would need several edits. | Change one MatchScoringPolicy strategy (DD-18) or ShootOffComparator (DD-11). RankingCalculator alone holds the [F-07](03-analysis-model.md#algorithm-specifications) to [F-09](03-analysis-model.md#algorithm-specifications) key. Lifecycle controls and screens stay unchanged. |
| S9. The committee changes the entry file format. | Parsing spread across coordinators would need several edits. | Only EntryFileReader behind IEntryFile changes (DD-19). |
| S10. A3 finalizes a Qualification ranking or match while another judge corrects a counted card in [UC-08](02-software-requirements.md#uc-08-correct-verified-score). | The second command must use the first command's committed changes. | Both lock the event before reading (DD-21). If finalization commits first, correction starts the next version of the Official ranking or flags the finalized match for review. If correction commits first, reject a ranking with changed inputs until recomputed. Decide a match from the corrected scores. |
| S11. 300 scoreboards are open while 300 submissions arrive ([NFR-09](02-software-requirements.md#35-non-functional-requirements)). | Building rows during submission would delay Scorers. Polling would add peak load. | After commit, submission only queues `cardChanged`. ScoreFeedPublisher reads the round once per message and sends changed rows and removed keys to open streams (DD-23, DD-24). Slow streams disconnect and rejoin with current rows. The NFR-09 test remains pending. |
| S12. A viewer without an account sends a write request or asks for a PDF ([NFR-04](02-software-requirements.md#35-non-functional-requirements)). | Public scoreboard access must not expose other endpoints. | Only sign-in, the scoreboard stream and published-ranking lists and details allow sessionless requests. Writes and exports require a session. Only A1 can export (DD-02). The scoreboard exposes only [BR-22](02-software-requirements.md#33-business-rules) fields. |

A sensitivity point affects a quality attribute. A tradeoff point improves one attribute at another's expense.

| Point | Kind | Attributes and scenarios | Effect |
|---|---|---|---|
| Scope of the lock: card, match or event | Sensitivity, tradeoff | Correctness (S1, S3, S10), performance (S7) | Qualification submissions on different cards can proceed together. Match progress takes the wider locks to exclude a concurrent forfeit, at the cost of waiting for other writes to that event. |
| One application server, one database server and a separate backup store | Sensitivity | Availability (S5, S6), correctness (S1) | Either server can interrupt service. Off-host backups survive loss of the database server. Archive lag determines how many recent commits may be lost. Paper covers scoring during the restore. |
| One authoritative copy with synchronous replies (DD-16, DD-17) | Tradeoff | Correctness, auditability (S1, S4) versus availability (S5) | Offline clients would keep working during an outage, but two copies of one card could disagree. ARS keeps one copy and relies on paper. |
| Rendering the PDF before taking the event lock | Tradeoff | Performance of publication versus freshness (S3, S4) | The lock is held only for the recheck and commit. If the sources change after rendering, the recheck rejects the preview and the PDF is discarded. |
| Pessimistic card lock with revision check | Tradeoff | Correctness (S1) versus usability ([NFR-06](02-software-requirements.md#35-non-functional-requirements)) | The second writer is rejected and must reload, rather than having values merged silently. |
| Number of request task instances and pooled database connections | Sensitivity | Performance (S7) | Too few instances queue submissions behind each other; more instances than connections leave instances waiting on the pool. Both are sized together and checked by the NFR-02 test. |
| Pushing scoreboard rows after commit (DD-23) | Tradeoff | Performance (S7, S11) versus freshness | The write transaction stays short, but a board lags by the queue delay and shows nothing new while reconnecting; the first event after reconnecting brings it up to date. |

The same scenarios compare three architectural styles.

| Style | Consistency (S1, S3) | Availability (S5, S6) | Modifiability (S8, S9) | Operations and team cost | Verdict |
|---|---|---|---|---|---|
| Multiple Client/Single Service with a layered modular monolith (DD-16) | One database transaction covers the change, the recheck and the audit row. | Paper covers outages. A separate base backup and WAL archive support recovery (DD-20). | Rules sit in strategy and calculator classes behind interfaces. | One deployable service and one live database fit a student team and a volunteer results office. | Chosen. |
| Layered monolith without module boundaries | Same transaction guarantees. | Same as the chosen style. | Rules leak into screens and controls; S8 touches several classes. | Same cost. | Rejected: loses the modifiability of S8 and S9 for no gain. |
| Modular services (scoring, ranking, publication as separate services) | Publication spans services, so the recheck needs a saga or distributed lock. Audit rows are written in several databases. | Each service can fail alone; the ranking service still needs scoring data. | Each service changes independently. | Several deployables, a message broker and monitoring at a one-day event. | Rejected: weakens S3 and S4 for availability that paper already provides. |

![Improved architecture with guarded writes and atomic release](../diagrams/design/improved-architecture.png)

Figure 3. Improved architecture: the subsystems of Figure 2 with the checks found by the evaluation and the lock and audit constraints as notes. [Open image](../diagrams/design/improved-architecture.png).

### Concurrent tasks

In COMET, each active task has its own thread of control. Passive objects run in the calling task. Gomaa's criteria cover I/O, internal tasks (periodic, demand driven, control, user interaction) and task clustering.

![Concurrent task architecture](../diagrams/design/task-architecture.png)

Figure 4. Browser, application and database tasks, shared data and off-host WAL archiving. [Open image](../diagrams/design/task-architecture.png).

| Candidate | Criterion | Result | Reason |
|---|---|---|---|
| Each operator's screens | User interaction task, event driven by operator input | ResultsManagerSession, ScorerSession, JudgeSession: one instance per signed-in user | Operators work independently and at the same time; each user's actions are sequential. ScorerSession has the most instances, at the end of each end (S7). |
| Each open scoreboard | User interaction task, event driven by pushed rows | ViewerSession: one instance per open board | A board waits for rows instead of operator input. It needs no sign-in (BR-22). |
| Handling an HTTPS request | Demand driven task, multiple instances | RequestHandler: one instance per request in progress, from a bounded worker pool | Requests from different operators depend on each other only through shared data. A single task would queue 300 submissions one behind another (NFR-02). |
| CommandGateway, coordinators, policies, repositories | Sequential clustering | Passive objects in the request task | Each runs only when the previous one calls it, and the caller waits for the result. Separate tasks would add handovers and no parallelism. |
| ScorecardControl, RankingControl, MatchControl | Control task: rejected | Passive objects in the request task | Each card, ranking and match has its own state, stored in the database. A control task would keep that state in server memory, outside the transaction. The row lock gives the same one-event-at-a-time order per object (DD-03, DD-21). |
| EntryFileReader, ResultExportWriter | Demand driven I/O, clustered | Passive objects in the request task | Files are read or written only when A1 uploads or downloads; no device sends input on its own. |
| Publication and ranking calculation | Separate task fed by a queue: rejected | Run in the request task | A1 needs the published version in the reply (DD-17). |
| Sending scoreboard rows | Event driven task fed by a queue | ScoreFeedPublisher: one task | No actor waits for the push. One task numbers updates in stream order, independently of card revisions (DD-23). |
| Worklist refresh | Periodic task: rejected | None | Lists are queried when opened or reloaded (DD-05); NFR-03 measures reloads. |
| Database access | Demand driven task, multiple instances | PostgreSQL backend: one process per pooled connection | Provided by PostgreSQL, not written in ARS. |
| WAL archiving | Event driven task | PostgreSQL archiver | Copies each completed segment to the separate backup store without waiting for an ARS request (DD-20). |

Session tasks wait for each HTTPS reply (DD-17). After a lost reply, reopen the card (S6). Request tasks share data only through the database. Each uses one pooled SQL connection and one transaction per write command.

Two messages are asynchronous (DD-23). After commit, the request task queues `cardChanged` for each issued card whose data or visibility changed. The publisher reads the round through the same connection pool and streams changes to ViewerSession tasks. A Verified card can disappear without a new revision, so the publisher must process a notification even if it has seen that revision before.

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

Each ISO/IEC/IEEE 42010 viewpoint addresses specific stakeholder questions.

| View | Stakeholders | Questions answered | Model kind | Decisions |
|---|---|---|---|---|
| Logical and structural | Development team | Which components and classes exist, what each depends on, and where rules and permissions are enforced. | UML component, package and class diagrams | DD-01, DD-02, DD-11, DD-16, DD-18, DD-19, DD-24 |
| Dynamic | Development team; Results Manager (A1); Judge (A3) | How a submission competes with a forfeit, which writes commit together, and what happens if the sources change after A1 previews a publication. | UML design-level sequence diagrams | DD-03, DD-04, DD-06, DD-08, DD-17, DD-21, DD-23 |
| Deployment | Organizing committee; data custodian; development team | Which devices run each client, which server reaches the database and where backups survive a server failure. | UML deployment diagram | DD-01, DD-16, DD-20, DD-23 |

### Logical and structural view

The four clients use only the interfaces they need. Operators sign in through ISession and send commands through ICommand. A1 and A4 use IRankingRead, but only A1 may download a file. A4 subscribes to IScoreFeed. Each socket in Figure 5 requires the interface provided by the adjoining ball. Ports on ARSService delegate requests to the modules inside it. The file adapters and ranking repository are libraries in the same executable.

![Logical component dependencies](../diagrams/design/components.png)

Figure 5. Client and service components with required and provided interfaces. [Open image](../diagrams/design/components.png).

![Logical packages and their member classes](../diagrams/design/packages.png)

Figure 6. Package diagram for the ARS system. [Open image](../diagrams/design/packages.png).

![Domain entities](../diagrams/design/design-classes-p1.png)

Figure 7. Domain entities. [Open image](../diagrams/design/design-classes-p1.png).

![Controls and calculation policies](../diagrams/design/design-classes-p2.png)

Figure 8. Controls and calculation policies. [Open image](../diagrams/design/design-classes-p2.png).

![Boundaries and interfaces](../diagrams/design/design-classes-p3.png)

Figure 9. Boundaries and interfaces. [Open image](../diagrams/design/design-classes-p3.png).

### Dynamic view

In Figure 10, [UC-04](02-software-requirements.md#uc-04-enter-scorecard) locks the card and rechecks its state, assignment and revision. For match cards, it locks the event and match first (DD-21). A Void card causes a rollback. ScoreFeedPublisher receives a signal only after commit (DD-23).

Figure 11 refines the [UC-09 publication interaction](03-analysis-model.md#uc-09-publish-official-results). [UC-09](02-software-requirements.md#uc-09-publish-official-results) renders the PDF first. One transaction then locks the event, rechecks preview sources and commits publication with its audit row (DD-06).

![UC-04 submit scorecard at design level](../diagrams/design/design-sequence-uc04-submit.png)

Figure 10. Design sequence for submitting a scorecard: lock, recheck, save and audit in one transaction, then signal the live scoreboard. [Open image](../diagrams/design/design-sequence-uc04-submit.png).

![UC-09 publish results at design level](../diagrams/design/design-sequence-uc09-publish.png)

Figure 11. Design sequence for publishing results: PDF first, then event lock, recheck, save and audit in one transaction. [Open image](../diagrams/design/design-sequence-uc09-publish.png).

Figures 11a and 11b carry [UC-07](03-analysis-model.md#uc-07-finalize-match-result) and [UC-08](03-analysis-model.md#uc-08-correct-verified-score) through the same layers: the Judge's screen calls CommandGateway, which authenticates and forwards to MatchControl or CorrectionCoordinator. Each takes the DD-21 locks in event, match and card-number order, rechecks state, writes through repositories with its audit row in one transaction, and signals the live scoreboard after commit (DD-23).

![UC-07 finalize match result at design level](../diagrams/design/design-sequence-uc07-finalize.png)

Figure 11a. Design sequence for finalizing a match: a forfeit voids outstanding cards and finalizes in one transaction; a scored match finalizes only from two Verified cards. [Open image](../diagrams/design/design-sequence-uc07-finalize.png).

![UC-08 correct verified score at design level](../diagrams/design/design-sequence-uc08-correct.png)

Figure 11b. Design sequence for correcting a verified score: recheck the reviewed impact under locks, store the correction, open the next Provisional version and flag affected matches. [Open image](../diagrams/design/design-sequence-uc08-correct.png).

### Deployment view

The four device types in Figure 12 run the same `ars-web-client` in a browser. A venue screen uses the Viewer view and receives SSE over HTTPS (DD-23). The application server serves the client files and runs `ars-server`. Only that application connects to PostgreSQL. The database server copies WAL segments and base backups to a different machine so the archive survives a host failure (DD-20). Figure 4 assigns tasks to these nodes.

![Client devices, application runtime, PostgreSQL and off-host backups](../diagrams/design/deployment.png)

Figure 12. Devices, execution environments, deployed artifacts and backup path. [Open image](../diagrams/design/deployment.png).

## 5. Detailed class specifications

The signatures in Figures 7–9 use identifiers (`EventId`, `EntryId`, `MatchId`, `CardId`, `RoundId`), versioned references (`CardRef`, `RankingRef`) or value objects (`CardValues`, `ShootOffSide`). They exclude domain entities so callers cannot bypass controls.

### Use-case coordinators

| Signature | Purpose |
|---|---|
| `EventConfigCoordinator.saveEvent`, `reviseEvent`, `openEvent` | Save a Draft with division, gender, age class, type, substitution deadline and round settings (distance, ends, arrows per end). Apply Book 3. Revalidate edits, excluding the Draft itself from duplicate checks. Team and Mixed Team events need a deadline before opening. |
| `EntryCoordinator.checkEntries`, `saveEntries`, `substitute` | Report row errors before confirmation. Recheck on save. Under the event lock, validate both athletes and the Team Manager's written notice before substitution. |
| `ScorecardSetupCoordinator.loadRound`, `recordPairings`, `recordBye`, `createCards`, `reassignScorer` | MatchControl records supplied pairings or a bye with no card. Lock the event and recheck eligibility before issuing numbered cards. A Void card still occupies its original slot. For a transfer, pass the card, replacement Scorer and expected revision to `reassign`. |
| `CorrectionCoordinator.preview`, `apply` | Accept only Verified evidence, both at preview and after locking the event, any affected matches and the cards (DD-21). Reject stale sources. On Judge approval, record the reason and both values, update affected rankings and flag affected finalized matches for review. A correction cannot restore eligibility or reverse a forfeit. |
| `PublicationCoordinator.preview`, `publish` | Preview Official Qualification after cutoff resolution or compile Final ([F-14](03-analysis-model.md#algorithm-specifications)). Show placing reasons and review flags. Under the event lock, recheck sources including outcomes, winners and eligible card revisions. Confirm Qualification remains unpublished or the latest Final unchanged. Save snapshot, PDF and time together on the existing Qualification or next Official Final version (DD-06, DD-08). |
| `LookupCoordinator.find`, `detail`, `export` | `LookupCriteria` filters published versions by event and kind (Qualification or Final). A1 and A4 can read the selected `RankingView`. Only A1 may export, including by direct request. |
| `LiveScoreCoordinator.subscribe`, `cardChanged`, `unsubscribe` | Register the stream before sending all visible rows. On `cardChanged`, reread the round with entry statuses and match outcomes. Compare the rebuilt rows with those last sent to each stream. Send changed rows and removed keys together (DD-23). Unsubscribe on close. |

### Lifecycle controls

ScorecardControl checks role and assignment. For a card edit, compare `expectedVersion` with the locked revision. For automatic closure, RankingControl or MatchControl takes the locks in DD-21, rechecks eligibility and calls `voidCard` for each outstanding card. The decision, card changes and [BR-00](02-software-requirements.md#33-business-rules) audit records commit or roll back together.

Only after commit does ScorecardControl signal `cardChanged` for affected cards, including cards hidden by a match forfeit. In UC-06, RankingControl signals a visibility change for a retained Verified card using its unchanged revision. CorrectionCoordinator sends the signal for UC-08.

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

RankingControl governs only Qualification. Final has no lifecycle (DD-08).

#### MatchControl

| Operation | Allowed when | Result |
|---|---|---|
| `open` | A3; Ready, Scoring, ReadyToFinalize or Bye. | Show the contestants and cards, or just the advancing entry for a Bye. Reject other states without changing the match. |
| `recordForfeit` | A3 confirms a match forfeit and names a contestant as winner; Ready or Scoring; both cards issued ([BR-19](02-software-requirements.md#33-business-rules)). | Check both sides, including the winner. Void each outstanding card with the match forfeit as its reason. Retain Verified evidence. Pass through ReadyToFinalize and finalize the winner and Forfeit in the same transaction, without inventing scores. |
| `recordTieEnds` | A3; ReadyToFinalize; both verified scores tie. | Record ends only for sides that shot. ShootOffComparator resolves absence at the announcement under [F-13](03-analysis-model.md#algorithm-specifications); it does not call `recordForfeit` again. |
| `recordPairing` | A1 in UC-03; the pairing names one or two entries of the event. | Create the Match as Paired. |
| `recordBye` | A1 in UC-03; Paired with one supplied entry; committee bye notice given. | Set status and outcome Bye, the winner and the bye notice reference; no cards. |
| `markReady` | A1 in UC-03; Paired; both contestants' cards issued. | Ready. |
| `finalize` | A3; ReadyToFinalize; two verified cards and any required shoot-off determine a winner, or `recordForfeit` has just confirmed one. | Recheck state and result under the event and match locks. Record the outcome and winner once and set Match.status to Finalized. |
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

### Domain classes

| Class | Key operations | Effect |
|---|---|---|
| Tournament | `covers` | Supplies the tournament name, venue and dates for the results header. |
| Event | `revise`, `open` | Groups entries and rounds for one division, gender, age class and event type. |
| Round | `isMatchPlay` | Distinguishes the Qualification Round from stages of the Match Play Round; supplies distance, ends and arrows per end. |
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

Separate from the fourteen entities, `AuditEntry` records actor, time, target and change in the command transaction ([BR-00](02-software-requirements.md#33-business-rules); [NFR-05](02-software-requirements.md#35-non-functional-requirements)). `SessionService` handles sign-in and expiry outside competition records.

### Server contracts and file boundaries

Each provider implements a stateless interface.

| Interface | Provider |
|---|---|
| ICommand | CommandGateway |
| IRankingRead | LookupCoordinator |
| IScoreFeed | LiveScoreCoordinator |
| ISession | SessionService |
| IEntryFile | EntryFileReader |
| IExport | ResultExportWriter |
| IRankingRepository | Ranking repository (published queries only) |

A published `RankingRef` carries the ranking ID, event, kind, version number and publication time. `RankingView` adds frozen public rows, including status-only entries and the basis for each place. Lookup and export never recalculate places from current cards.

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
| PIM | [Integrated communication](../diagrams/design/integrated-communication.png) to [Preliminary architecture](../diagrams/design/preliminary-architecture.png) | Shared participants and messages define the preliminary subsystems. |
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

Anyone can view live scores and published results. In UC-10, an empty search returns 200. An unknown or unpublished ranking ID returns 404. Only the Results Manager (A1) can export a ranking.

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

## References

- [Archery Recorder: Software Requirements Specification](02-software-requirements.md) and [Archery Recorder: Analysis Model](03-analysis-model.md).
- World Archery, Book 3: Target Archery, [version 2026-01-27](https://extranet.worldarchery.sport/documents/index.php/Rules/Rule_Book_versions/2026-01-27/EN-Book_3_-_2026-01-27_Version.pdf) and [differences 2026-08-15](https://extranet.worldarchery.sport/documents/index.php/Rules/Rule_Book_versions/2026-08-15/EN/EN-Book_3_-_Differences_-_2026-08-15_Version.pdf) (Art. 12.6).
- [ISO/IEC/IEEE 42010:2022, Software, systems and enterprise: Architecture description](https://www.iso.org/standard/74393.html).
- [arc42 architecture documentation template](https://arc42.org/overview).
- Hassan Gomaa, [Software Modeling and Design: UML, Use Cases, Patterns, and Software Architectures](https://www.cambridge.org/core/books/software-modeling-and-design/DA17C2788FE8B1D60CFE0D9E3E2FF213), Cambridge University Press, 2011.
- PostgreSQL 16: [constraints](https://www.postgresql.org/docs/16/ddl-constraints.html), [explicit locking](https://www.postgresql.org/docs/16/explicit-locking.html) and [partial indexes](https://www.postgresql.org/docs/16/indexes-partial.html).
