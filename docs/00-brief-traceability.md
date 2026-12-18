# Brief Traceability

[Responsibilities by member](#use-case-ownership) · [Brief items](#item-map) · [Use case traceability](#use-case-traceability)

This page maps each item of the [project brief](brief/project-brief.md) to the section that answers it. The documents follow industry structures:

| Document | Structure | Brief items |
|---|---|---|
| [01 Business Requirements](01-business-requirements.md) | Business requirements document (BRD) | 1, 2 |
| [02 Software Requirements Specification](02-software-requirements.md) | ISO/IEC/IEEE 29148 SRS | 3, 4, 5, 6 |
| [03 Analysis Model](03-analysis-model.md) | COMET analysis model | 7 |
| [04 Architecture and Detailed Design](04-architecture-design.md) | ISO/IEC/IEEE 42010 architecture description | 8–13 |

## Item map

| Brief item | Section | Diagrams |
|---|---|---|
| 1. Business requirement document | [01 · Purpose and background](01-business-requirements.md#purpose-and-background), [Business requirements](01-business-requirements.md#business-requirements) | — |
| 2. Business process workflow | [01 · Business process](01-business-requirements.md#business-process) | [business-process](../diagrams/requirements/business-process-p1.png) |
| 3. Use case diagram | [02 · 3.1](02-software-requirements.md#31-use-case-diagram-and-owners) | [use-case](../diagrams/requirements/use-case.png) |
| 4. Use case descriptions | [02 · 3.2](02-software-requirements.md#32-use-case-specifications) | — |
| 5. Product interfaces | [02 · 3.4](02-software-requirements.md#34-external-interfaces) | — |
| 6. Non-functional and quality requirements | [02 · 3.5](02-software-requirements.md#35-non-functional-requirements) | — |
| 7.a.1 Context, external and boundary classes | [03 · Context and external boundaries](03-analysis-model.md#context-and-external-boundaries) | [context](../diagrams/analysis/context.png), [external-boundary-classes](../diagrams/analysis/external-boundary-classes.png) |
| 7.a.2 Entity classes | [03 · Entity classes](03-analysis-model.md#entity-classes) | [Connected entity diagram](../diagrams/analysis/entity-classes.png) |
| 7.a.3 Control class hierarchy | [03 · Control hierarchy](03-analysis-model.md#control-hierarchy) | [control-classes](../diagrams/analysis/control-classes.png) |
| 7.b.1 Communication diagrams | [03 · Sequence and communication diagrams for all eleven use cases](03-analysis-model.md#3-dynamic-model) | [01](../diagrams/analysis/communication/UC-01-configure-event.png) · [02](../diagrams/analysis/communication/UC-02-record-entries.png) · [03](../diagrams/analysis/communication/UC-03-prepare-scorecards.png) · [04](../diagrams/analysis/communication/UC-04-enter-scorecard-p1.png) · [05](../diagrams/analysis/communication/UC-05-verify-scorecard.png) · [06](../diagrams/analysis/communication/UC-06-finalize-qualification-ranking.png) · [07](../diagrams/analysis/communication/UC-07-finalize-match-result.png) · [08](../diagrams/analysis/communication/UC-08-correct-verified-score.png) · [09](../diagrams/analysis/communication/UC-09-publish-official-results.png) · [10](../diagrams/analysis/communication/UC-10-look-up-published-results.png) · [11](../diagrams/analysis/communication/UC-11-view-live-scores.png) |
| 7.b.2 Statecharts | [03 · 4 State-dependent control](03-analysis-model.md#4-state-dependent-control) | [Scorecard](../diagrams/analysis/state/scorecard.png) · [Match](../diagrams/analysis/state/match.png) · [Ranking](../diagrams/analysis/state/ranking.png) |
| 8. Integrated communication, preliminary architecture | [04 · 1](04-architecture-design.md#1-from-communication-diagrams-to-architecture) | [integrated-communication](../diagrams/design/integrated-communication.png), [client-structure](../diagrams/design/client-structure.png), [preliminary-architecture](../diagrams/design/preliminary-architecture.png) |
| 9. Design decisions and transformations | [04 · 2](04-architecture-design.md#2-design-decisions-and-transformations) | [design-classes](../diagrams/design/design-classes-p1.png) |
| 10. Evaluation and improved design | [04 · 3](04-architecture-design.md#3-design-evaluation-and-improved-architecture), [concurrent tasks](04-architecture-design.md#concurrent-tasks) | [improved-architecture](../diagrams/design/improved-architecture.png), [task-architecture](../diagrams/design/task-architecture.png) |
| 11. Architecture views (≥3) | [04 · 4](04-architecture-design.md#4-architecture-views) | [entities by component](../diagrams/design/entity-component-map.png), [components](../diagrams/design/components.png), [packages](../diagrams/design/packages.png), [submit sequence](../diagrams/design/design-sequence-uc04-submit.png), [publish sequence](../diagrams/design/design-sequence-uc09-publish.png), [deployment](../diagrams/design/deployment.png) |
| 12. Detailed class specifications | [04 · 5](04-architecture-design.md#5-detailed-class-specifications), [6 Database design](04-architecture-design.md#6-database-design) | [database-schema](../diagrams/design/database-schema.png) |
| 13. PIM and PSM grouping | [04 · 7](04-architecture-design.md#7-pim-and-psm-grouping) | — |

## Use case traceability

Each row links a use case to the business requirements it serves, the business rules it enforces, the algorithms it calls and its analysis diagrams. BRQ IDs are defined in [01](01-business-requirements.md#business-requirements), BR IDs in [02 · 3.3](02-software-requirements.md#33-business-rules), and F IDs in [03 · Algorithm specifications](03-analysis-model.md#algorithm-specifications).

| Use case | Requirements and rules | Algorithms | Analysis and diagrams |
|---|---|---|---|
| [UC-01](02-software-requirements.md#uc-01-configure-event)<br>Configure Event | BRQ-01, BRQ-12<br>BR-00, BR-01, BR-10, BR-12, BR-17 | — | [03 · UC-01](03-analysis-model.md#uc-01-configure-event)<br>[Sequence](../diagrams/analysis/sequence/UC-01-configure-event.png) · [Communication](../diagrams/analysis/communication/UC-01-configure-event.png) |
| [UC-02](02-software-requirements.md#uc-02-record-entries)<br>Record Entries | BRQ-02, BRQ-07, BRQ-12<br>BR-00, BR-02, BR-03, BR-04, BR-08, BR-12 | — | [03 · UC-02](03-analysis-model.md#uc-02-record-entries)<br>[Sequence](../diagrams/analysis/sequence/UC-02-record-entries.png) · [Communication](../diagrams/analysis/communication/UC-02-record-entries.png) |
| [UC-03](02-software-requirements.md#uc-03-prepare-scorecards)<br>Prepare Scorecards | BRQ-03, BRQ-12, BRQ-14<br>BR-00, BR-02, BR-06, BR-12, BR-13, BR-19, BR-23 | — | [03 · UC-03](03-analysis-model.md#uc-03-prepare-scorecards)<br>[Sequence](../diagrams/analysis/sequence/UC-03-prepare-scorecards.png) · [Communication](../diagrams/analysis/communication/UC-03-prepare-scorecards.png) |
| [UC-04](02-software-requirements.md#uc-04-enter-scorecard)<br>Enter Scorecard | BRQ-04, BRQ-12<br>BR-00, BR-05, BR-06, BR-12, BR-13, BR-14, BR-15, BR-16 | F-01 to F-04<br>`ScoreCalculator.calculate` | [03 · UC-04](03-analysis-model.md#uc-04-enter-scorecard)<br>[Sequence](../diagrams/analysis/sequence/UC-04-enter-scorecard-p1.png) · [Communication](../diagrams/analysis/communication/UC-04-enter-scorecard-p1.png) |
| [UC-05](02-software-requirements.md#uc-05-verify-scorecard)<br>Verify Scorecard | BRQ-05, BRQ-12<br>BR-00, BR-06, BR-09, BR-12, BR-13, BR-14, BR-15, BR-16 | F-01 to F-06<br>`ScoreCalculator.calculate`<br>`ScoreCalculator.reconcile` | [03 · UC-05](03-analysis-model.md#uc-05-verify-scorecard)<br>[Sequence](../diagrams/analysis/sequence/UC-05-verify-scorecard-p1.png) · [Communication](../diagrams/analysis/communication/UC-05-verify-scorecard.png) |
| [UC-06](02-software-requirements.md#uc-06-finalize-qualification-ranking)<br>Finalize Qualification Ranking | BRQ-01, BRQ-06, BRQ-12<br>BR-00, BR-01, BR-04, BR-06, BR-07, BR-12, BR-18, BR-20 | F-07 to F-10, F-13<br>`RankingCalculator.rank`<br>`SeedCalculator.seed`<br>`ShootOffComparator.compare` | [03 · UC-06](03-analysis-model.md#uc-06-finalize-qualification-ranking)<br>[Sequence](../diagrams/analysis/sequence/UC-06-finalize-qualification-ranking.png) · [Communication](../diagrams/analysis/communication/UC-06-finalize-qualification-ranking.png) |
| [UC-07](02-software-requirements.md#uc-07-finalize-match-result)<br>Finalize Match Result | BRQ-01, BRQ-08, BRQ-12<br>BR-00, BR-01, BR-06, BR-10, BR-12, BR-17, BR-18, BR-19 | F-11 to F-13<br>`MatchScoringPolicy.decide`<br>`ShootOffComparator.compare` | [03 · UC-07](03-analysis-model.md#uc-07-finalize-match-result)<br>[Sequence](../diagrams/analysis/sequence/UC-07-finalize-match-result.png) · [Communication](../diagrams/analysis/communication/UC-07-finalize-match-result.png) |
| [UC-08](02-software-requirements.md#uc-08-correct-verified-score)<br>Correct Verified Score | BRQ-09, BRQ-12<br>BR-00, BR-04, BR-06, BR-09, BR-11, BR-12 | `ImpactAnalyzer.analyze` | [03 · UC-08](03-analysis-model.md#uc-08-correct-verified-score)<br>[Sequence](../diagrams/analysis/sequence/UC-08-correct-verified-score.png) · [Communication](../diagrams/analysis/communication/UC-08-correct-verified-score.png) |
| [UC-09](02-software-requirements.md#uc-09-publish-official-results)<br>Publish Official Results | BRQ-08, BRQ-10, BRQ-12<br>BR-00, BR-06, BR-11, BR-12, BR-19, BR-20 | F-14<br>`FinalRankingCalculator.compile` | [03 · UC-09](03-analysis-model.md#uc-09-publish-official-results)<br>[Sequence](../diagrams/analysis/sequence/UC-09-publish-official-results.png) · [Communication](../diagrams/analysis/communication/UC-09-publish-official-results.png) |
| [UC-10](02-software-requirements.md#uc-10-look-up-published-results)<br>Look Up Published Results | BRQ-11<br>BR-11, BR-12, BR-20, BR-22 | — | [03 · UC-10](03-analysis-model.md#uc-10-look-up-published-results)<br>[Sequence](../diagrams/analysis/sequence/UC-10-look-up-published-results.png) · [Communication](../diagrams/analysis/communication/UC-10-look-up-published-results.png) |
| [UC-11](02-software-requirements.md#uc-11-view-live-scores)<br>View Live Scores | BRQ-13<br>BR-06, BR-07, BR-21, BR-22 | F-03, F-04, F-07, F-11, F-12<br>`LiveScoreboard.build` | [03 · UC-11](03-analysis-model.md#uc-11-view-live-scores)<br>[Sequence](../diagrams/analysis/sequence/UC-11-view-live-scores.png) · [Communication](../diagrams/analysis/communication/UC-11-view-live-scores.png) |

## Use case ownership

Select a **member** for their review checklist or a **use case** for its specification. This plan covers the three [project tasks](brief/project-brief.md) and the group defense.

| Member | Assigned use cases | Shared work to lead |
|---|---|---|
| [M1 · Đỗ Khắc Trung](#m1-setup-and-entries) | [UC-01 Configure event](02-software-requirements.md#uc-01-configure-event)<br>[UC-02 Record entries](02-software-requirements.md#uc-02-record-entries)<br>[UC-03 Prepare scorecards](02-software-requirements.md#uc-03-prepare-scorecards) | [BRD](01-business-requirements.md#purpose-and-background), [workflow](01-business-requirements.md#business-process), [actors and use cases](02-software-requirements.md#31-use-case-diagram-and-owners), [system context](03-analysis-model.md#context-and-external-boundaries) |
| [M2 · Lý Văn Hiến](#m2-score-entry-and-verification) | [UC-04 Enter scorecard](02-software-requirements.md#uc-04-enter-scorecard)<br>[UC-05 Verify scorecard](02-software-requirements.md#uc-05-verify-scorecard) | [External and boundary classes](../diagrams/analysis/external-boundary-classes.png), [data requirements](02-software-requirements.md#36-data-requirements-summary), [entity model](03-analysis-model.md#entity-classes) |
| [M3 · Đỗ Trí Quân](#m3-qualification-and-live-scores) | [UC-06 Finalize qualification ranking](02-software-requirements.md#uc-06-finalize-qualification-ranking)<br>[UC-11 View live scores](02-software-requirements.md#uc-11-view-live-scores) | [Quality requirements](02-software-requirements.md#35-non-functional-requirements), [integration](04-architecture-design.md#1-from-communication-diagrams-to-architecture), [design decisions](04-architecture-design.md#2-design-decisions-and-transformations), [evaluation](04-architecture-design.md#3-design-evaluation-and-improved-architecture), [RDS build](../README.md#rds-document) |
| [M4 · Nguyễn Đình Phong](#m4-match-results-and-corrections) | [UC-07 Finalize match result](02-software-requirements.md#uc-07-finalize-match-result)<br>[UC-08 Correct verified score](02-software-requirements.md#uc-08-correct-verified-score) | [Control hierarchy](03-analysis-model.md#control-hierarchy), [components and packages](04-architecture-design.md#logical-and-structural-view), [scoring policies](04-architecture-design.md#validators-and-calculation-policies) |
| [M5 · Nông Tuấn Anh](#m5-publication-and-lookup) | [UC-09 Publish official results](02-software-requirements.md#uc-09-publish-official-results)<br>[UC-10 Look up published results](02-software-requirements.md#uc-10-look-up-published-results) | [Deployment](04-architecture-design.md#deployment-view), [database schema](04-architecture-design.md#6-database-design), [PIM and PSM](04-architecture-design.md#7-pim-and-psm-grouping) |

**Current maintenance:** Khắc Trung maintains UC-01 to UC-03. Quân maintains UC-04 to UC-11 and integrates the shared models and RDS. See the Record of Changes in the [RDS](../rds/G4-Archery-Recorder-RDS.pdf) for completed work.

The checklists use RDS section numbers. Each ID group links to its source table. The lead checks the listed rules and decisions across all affected use cases. Other members use the [traceability table](#use-case-traceability) to find the rules their flows depend on.

### M1 Setup and entries

| RDS | What to review |
|---|---|
| I.1–I.3 · Scope | [Purpose](01-business-requirements.md#purpose-and-background), [stakeholders](01-business-requirements.md#stakeholders), [objectives](01-business-requirements.md#business-objectives), [scope](01-business-requirements.md#scope), [terms](02-software-requirements.md#12-definitions-and-acronyms), [actor responsibilities](02-software-requirements.md#tournament-roles-and-ars-actors) and [assumptions](02-software-requirements.md#24-assumptions-and-limitations). |
| I.1–I.5 · Requirements | [BRQ-01 to BRQ-03, BRQ-07, BRQ-14](01-business-requirements.md#business-requirements) · [BR-01 to BR-03, BR-08, BR-23](02-software-requirements.md#33-business-rules) · [IF-02 to IF-04, IF-12, IF-17](02-software-requirements.md#34-external-interfaces). |
| I.3, I.5 · Diagrams | [Context](../diagrams/analysis/context.png) · [Use cases](../diagrams/requirements/use-case.png) · [Competition day](../diagrams/requirements/business-process-p1.png) · [Corrections, publication and paper fallback](../diagrams/requirements/business-process-p2.png). |
| II.1 · Interactions | [UC-01](03-analysis-model.md#uc-01-configure-event): [sequence](../diagrams/analysis/sequence/UC-01-configure-event.png), [communication](../diagrams/analysis/communication/UC-01-configure-event.png).<br>[UC-02](03-analysis-model.md#uc-02-record-entries): [sequence](../diagrams/analysis/sequence/UC-02-record-entries.png), [communication](../diagrams/analysis/communication/UC-02-record-entries.png).<br>[UC-03](03-analysis-model.md#uc-03-prepare-scorecards): [sequence](../diagrams/analysis/sequence/UC-03-prepare-scorecards.png), [communication](../diagrams/analysis/communication/UC-03-prepare-scorecards.png). |
| III.1–III.2 · Setup | [Integrated communication](../diagrams/design/integrated-communication.png) · [DD-14, DD-22, DD-25 to DD-30](04-architecture-design.md#2-design-decisions-and-transformations). Check age class, team size, substitution deadline and recovery reconciliation. |
| III.4–III.5 · Classes and data | [EventConfigCoordinator, EntryCoordinator, ScorecardSetupCoordinator](04-architecture-design.md#use-case-coordinators) · [RuleValidator, EntryValidator, AssignmentValidator](04-architecture-design.md#validators-and-calculation-policies) · [IEntryFile](04-architecture-design.md#server-contracts-and-file-boundaries) · [tournament, event, round, member_association, athlete, entry, entry_member](04-architecture-design.md#6-database-design). |

**Defense:** Why does a bye create no card? Show [M2](#m2-score-entry-and-verification) where a contested card starts as [NotEntered](03-analysis-model.md#scorecardcontrol) and [M4](#m4-match-results-and-corrections) how a [Paired match becomes Bye or Ready](03-analysis-model.md#matchcontrol).

[Back to members](#use-case-ownership)

### M2 Score entry and verification

| RDS | What to review |
|---|---|
| I.1–I.5 · Requirements | [BRQ-04 to BRQ-05](01-business-requirements.md#business-requirements) · [BR-05 to BR-06, BR-13 to BR-16](02-software-requirements.md#33-business-rules) · [IF-05 to IF-06](02-software-requirements.md#34-external-interfaces) · [NFR-07 to NFR-08, NFR-02, NFR-03](02-software-requirements.md#35-non-functional-requirements). |
| I.3, I.6, II.1 · Static model | [External and boundary classes](../diagrams/analysis/external-boundary-classes.png) · [Object classification](03-analysis-model.md#1-object-structuring) · [Entity diagram](../diagrams/analysis/entity-classes.png) · [Entity attributes](03-analysis-model.md#entity-classes) · [Data dictionary](02-software-requirements.md#36-data-requirements-summary). |
| II.1 · [UC-04](03-analysis-model.md#uc-04-enter-scorecard) | Sequence: [overview](../diagrams/analysis/sequence/UC-04-enter-scorecard-p1.png), [identify](../diagrams/analysis/sequence/UC-04-enter-scorecard-p2.png), [draft](../diagrams/analysis/sequence/UC-04-enter-scorecard-p3.png), [submit](../diagrams/analysis/sequence/UC-04-enter-scorecard-p4.png).<br>Communication: [identify](../diagrams/analysis/communication/UC-04-enter-scorecard-p1.png), [draft](../diagrams/analysis/communication/UC-04-enter-scorecard-p2.png), [submit](../diagrams/analysis/communication/UC-04-enter-scorecard-p3.png). |
| II.1 · [UC-05](03-analysis-model.md#uc-05-verify-scorecard) | Sequence: [overview](../diagrams/analysis/sequence/UC-05-verify-scorecard-p1.png), [open](../diagrams/analysis/sequence/UC-05-verify-scorecard-p2.png), [review evidence](../diagrams/analysis/sequence/UC-05-verify-scorecard-p3.png), [record decision](../diagrams/analysis/sequence/UC-05-verify-scorecard-p4.png).<br>[Communication](../diagrams/analysis/communication/UC-05-verify-scorecard.png). |
| II.1–II.2 · Scoring | [F-01 to F-06: totals and reconciliation](03-analysis-model.md#algorithm-specifications) · [Scorecard states](../diagrams/analysis/state/scorecard.png) · [Transition guards](03-analysis-model.md#scorecardcontrol). |
| III.1–III.2 · Design | [Integrated communication](../diagrams/design/integrated-communication.png) · [Submission transaction](../diagrams/design/design-sequence-uc04-submit.png) · [DD-02 to DD-03, DD-05, DD-20](04-architecture-design.md#2-design-decisions-and-transformations). |
| III.4–III.5 · Classes and data | [Domain classes](../diagrams/design/design-classes-p1.png) · [Boundaries and interfaces](../diagrams/design/design-classes-p3.png) · [ScorecardControl](04-architecture-design.md#scorecardcontrol) · [AuthorizationPolicy, ScoreCalculator](04-architecture-design.md#validators-and-calculation-policies) · [user, scorecard, end, arrow](04-architecture-design.md#6-database-design). |

**Defense:** How does the Judge reconcile two different signed totals? Explain why [M3](#m3-qualification-and-live-scores) can display a draft on the scoreboard but cannot count it in an official ranking.

[Back to members](#use-case-ownership)

### M3 Qualification and live scores

| RDS | What to review |
|---|---|
| I.1–I.5 · Requirements | [BRQ-06, BRQ-12 to BRQ-14](01-business-requirements.md#business-requirements) · [BR-00, BR-04, BR-07, BR-12, BR-21, BR-23](02-software-requirements.md#33-business-rules) · [IF-01, IF-07, IF-15 to IF-17](02-software-requirements.md#34-external-interfaces) · [NFR-01, NFR-04, NFR-06, NFR-09](02-software-requirements.md#35-non-functional-requirements). Check [access by role](02-software-requirements.md#22-user-classes-and-permissions) and consolidate all quality targets. |
| II.1 · Interactions | [UC-06](03-analysis-model.md#uc-06-finalize-qualification-ranking): [sequence](../diagrams/analysis/sequence/UC-06-finalize-qualification-ranking.png), [communication](../diagrams/analysis/communication/UC-06-finalize-qualification-ranking.png).<br>[UC-11](03-analysis-model.md#uc-11-view-live-scores): [sequence](../diagrams/analysis/sequence/UC-11-view-live-scores.png), [communication](../diagrams/analysis/communication/UC-11-view-live-scores.png). |
| II.1–II.2 · Ranking | [F-07 to F-10: ranking, cutoff and seeding](03-analysis-model.md#algorithm-specifications) · [Ranking states](../diagrams/analysis/state/ranking.png) · [Transition guards](03-analysis-model.md#rankingcontrol) · [Qualification example](03-analysis-model.md#qualification-uc-06). |
| III.1 · Integration | Combine all five groups' interactions in the [integrated communication](../diagrams/design/integrated-communication.png). Check the single connected flow, subsystem boundary and [client structure](../diagrams/design/client-structure.png) before the [preliminary architecture](../diagrams/design/preliminary-architecture.png). |
| III.2 · Architecture | [DD-01, DD-04, DD-10, DD-12 to DD-13, DD-16 to DD-17, DD-21, DD-23 to DD-30](04-architecture-design.md#2-design-decisions-and-transformations) · [Evaluation and tradeoffs](04-architecture-design.md#3-design-evaluation-and-improved-architecture) · [Improved design](../diagrams/design/improved-architecture.png) · [Concurrent tasks](../diagrams/design/task-architecture.png) · [Architecture views](04-architecture-design.md#4-architecture-views). |
| III.4–III.5 · Classes and data | [RankingControl](04-architecture-design.md#rankingcontrol) · [RankingCalculator, SeedCalculator, LiveScoreboard](04-architecture-design.md#validators-and-calculation-policies) · [LiveScoreCoordinator](04-architecture-design.md#use-case-coordinators) · [ICommand, ISession, IScoreFeed](04-architecture-design.md#server-contracts-and-file-boundaries) · [ranking, ranking_entry, ranking_entry_card, audit_entry](04-architecture-design.md#6-database-design). |
| III.6 · Integration checks | Check [business sources](01-business-requirements.md#references), [requirements](02-software-requirements.md#references), [analysis](03-analysis-model.md#references) and [design](04-architecture-design.md#references) before the [RDS build](../README.md#rds-document). |

**Defense:** When do equal totals require [M4's shoot-off comparison](#m4-match-results-and-corrections)? Show [M5](#m5-publication-and-lookup) which blockers remain before publication (unresolved cutoff tie, open matches in scope, pending recovery work, a stale preview or repeated confirmation), while review flags are informational. Explain how a reconnect restores the live board.

[Back to members](#use-case-ownership)

### M4 Match results and corrections

| RDS | What to review |
|---|---|
| I.1–I.5 · Requirements | [BRQ-08 to BRQ-09](01-business-requirements.md#business-requirements) · [BR-09 to BR-10, BR-17 to BR-19](02-software-requirements.md#33-business-rules) · [IF-08 to IF-09](02-software-requirements.md#34-external-interfaces). |
| II.1 · Interactions | [UC-07](03-analysis-model.md#uc-07-finalize-match-result): [sequence](../diagrams/analysis/sequence/UC-07-finalize-match-result.png), [communication](../diagrams/analysis/communication/UC-07-finalize-match-result.png).<br>[UC-08](03-analysis-model.md#uc-08-correct-verified-score): [sequence](../diagrams/analysis/sequence/UC-08-correct-verified-score.png), [communication](../diagrams/analysis/communication/UC-08-correct-verified-score.png). |
| II.1–II.2 · Match logic | [Control hierarchy](../diagrams/analysis/control-classes.png) · [F-11 to F-13: set scoring, cumulative scoring and shoot-offs](03-analysis-model.md#algorithm-specifications) · [Match states](../diagrams/analysis/state/match.png) · [Transition guards](03-analysis-model.md#matchcontrol) · [Gold medal match example](03-analysis-model.md#gold-medal-match-176-kim-woojin-kor-v-ellison-brady-usa). |
| III.1–III.3 · Design | Review match outcomes with [M3](#m3-qualification-and-live-scores) and correction effects with [M5](#m5-publication-and-lookup). Cover [DD-09, DD-11, DD-18](04-architecture-design.md#2-design-decisions-and-transformations): review flags, shared tie resolution and the Strategy pattern for match scoring. Check the [components](../diagrams/design/components.png) and [packages](../diagrams/design/packages.png). Design sequences: [finalize match](../diagrams/design/design-sequence-uc07-finalize.png), [correct score](../diagrams/design/design-sequence-uc08-correct.png). |
| III.4–III.5 · Classes and data | [Controls and policies](../diagrams/design/design-classes-p2.png) · [MatchControl](04-architecture-design.md#matchcontrol) · [CorrectionCoordinator](04-architecture-design.md#use-case-coordinators) · [MatchScoringPolicy, SetSystemPolicy, CumulativeScorePolicy, ShootOffComparator, ImpactAnalyzer](04-architecture-design.md#validators-and-calculation-policies) · [match, correction](04-architecture-design.md#6-database-design). |

**Defense:** Trace a correction after a match is finalized. Which result stays unchanged, which ranking gets a new version and what does the Results Manager see before publication?

[Back to members](#use-case-ownership)

### M5 Publication and lookup

| RDS | What to review |
|---|---|
| I.1–I.5 · Requirements | [BRQ-10 to BRQ-11](01-business-requirements.md#business-requirements) · [BR-11, BR-20, BR-22](02-software-requirements.md#33-business-rules) · [IF-10 to IF-11, IF-13 to IF-14](02-software-requirements.md#34-external-interfaces) · [NFR-01, NFR-04 to NFR-06, NFR-09](02-software-requirements.md#35-non-functional-requirements). |
| II.1 · Interactions | [UC-09](03-analysis-model.md#uc-09-publish-official-results): [sequence](../diagrams/analysis/sequence/UC-09-publish-official-results.png), [communication](../diagrams/analysis/communication/UC-09-publish-official-results.png).<br>[UC-10](03-analysis-model.md#uc-10-look-up-published-results): [sequence](../diagrams/analysis/sequence/UC-10-look-up-published-results.png), [communication](../diagrams/analysis/communication/UC-10-look-up-published-results.png). |
| II.1–II.2 · Publication | [F-14: final places](03-analysis-model.md#algorithm-specifications) · [Worked example](03-analysis-model.md#final-ranking-below-the-medals-f-14-constructed) · [Publication on the RankingControl lifecycle](03-analysis-model.md#rankingcontrol). |
| III.1–III.2 · Design | [Integrated communication](../diagrams/design/integrated-communication.png) · [Publication transaction](../diagrams/design/design-sequence-uc09-publish.png) · [DD-06 to DD-08, DD-15, DD-19, DD-25 to DD-30](04-architecture-design.md#2-design-decisions-and-transformations) · [Deployment](../diagrams/design/deployment.png) · [PIM and PSM classification](04-architecture-design.md#7-pim-and-psm-grouping). |
| III.4–III.5 · Classes and data | [PublicationCoordinator, LookupCoordinator](04-architecture-design.md#use-case-coordinators) · [FinalRankingCalculator](04-architecture-design.md#validators-and-calculation-policies) · [IRankingRead, IRankingRepository, IExport](04-architecture-design.md#server-contracts-and-file-boundaries) · [Database schema](../diagrams/design/database-schema.png) · [Keys, constraints and frozen ranking fields](04-architecture-design.md#6-database-design). |

**Defense:** After [M4](#m4-match-results-and-corrections) approves a correction, why must a download of an earlier version still show the original rows? Explain who can view a result and who can export it.

[Back to members](#use-case-ownership)
