# Brief Traceability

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
| 8. Integrated communication, preliminary architecture | [04 · 1](04-architecture-design.md#1-from-communication-diagrams-to-architecture) | [integrated-communication](../diagrams/design/integrated-communication-p1.png), [preliminary-architecture](../diagrams/design/preliminary-architecture.png) |
| 9. Design decisions and transformations | [04 · 2](04-architecture-design.md#2-design-decisions-and-transformations) | [design-classes](../diagrams/design/design-classes-p1.png) |
| 10. Evaluation and improved design | [04 · 3](04-architecture-design.md#3-design-evaluation-and-improved-architecture), [concurrent tasks](04-architecture-design.md#concurrent-tasks) | [improved-architecture](../diagrams/design/improved-architecture.png), [task-architecture](../diagrams/design/task-architecture.png) |
| 11. Architecture views (≥3) | [04 · 4](04-architecture-design.md#4-architecture-views) | [components](../diagrams/design/components.png), [packages](../diagrams/design/packages.png), [submit sequence](../diagrams/design/design-sequence-uc04-submit.png), [publish sequence](../diagrams/design/design-sequence-uc09-publish.png), [deployment](../diagrams/design/deployment.png) |
| 12. Detailed class specifications | [04 · 5](04-architecture-design.md#5-detailed-class-specifications), [6 Database design](04-architecture-design.md#6-database-design) | [database-schema](../diagrams/design/database-schema.png) |
| 13. PIM and PSM grouping | [04 · 7](04-architecture-design.md#7-pim-and-psm-grouping) | — |

## Use case traceability

Each row links a use case to the business requirements it serves, the business rules it enforces, the algorithms it calls and its analysis diagrams. The middle columns give ID numbers only: "BR 02–04" means BR-02, BR-03 and BR-04, and "F 01–04" means F-01 to F-04. BRQ IDs are defined in [01](01-business-requirements.md#business-requirements), BR IDs in [02 · 3.3](02-software-requirements.md#33-business-rules), and F IDs in [03 · Algorithm specifications](03-analysis-model.md#algorithm-specifications).

| Use case | Requirements and rules | Algorithms | Analysis and diagrams |
|---|---|---|---|
| [UC-01](02-software-requirements.md#uc-01-configure-event)<br>Configure Event | BRQ 01, 12<br>BR 00, 01, 10, 12, 17 | — | [03 · UC-01](03-analysis-model.md#uc-01-configure-event)<br>[Sequence](../diagrams/analysis/sequence/UC-01-configure-event.png) · [Communication](../diagrams/analysis/communication/UC-01-configure-event.png) |
| [UC-02](02-software-requirements.md#uc-02-record-entries)<br>Record Entries | BRQ 02, 07, 12<br>BR 00, 02–04, 08, 12 | — | [03 · UC-02](03-analysis-model.md#uc-02-record-entries)<br>[Sequence](../diagrams/analysis/sequence/UC-02-record-entries.png) · [Communication](../diagrams/analysis/communication/UC-02-record-entries.png) |
| [UC-03](02-software-requirements.md#uc-03-prepare-scorecards)<br>Prepare Scorecards | BRQ 03, 12<br>BR 00, 02, 12, 13, 19 | — | [03 · UC-03](03-analysis-model.md#uc-03-prepare-scorecards)<br>[Sequence](../diagrams/analysis/sequence/UC-03-prepare-scorecards.png) · [Communication](../diagrams/analysis/communication/UC-03-prepare-scorecards.png) |
| [UC-04](02-software-requirements.md#uc-04-enter-scorecard)<br>Enter Scorecard | BRQ 04, 12<br>BR 00, 05, 12–16 | F 01–04<br>`ScoreCalculator.calculate` | [03 · UC-04](03-analysis-model.md#uc-04-enter-scorecard)<br>[Sequence](../diagrams/analysis/sequence/UC-04-enter-scorecard-p1.png) · [Communication](../diagrams/analysis/communication/UC-04-enter-scorecard-p1.png) |
| [UC-05](02-software-requirements.md#uc-05-verify-scorecard)<br>Verify Scorecard | BRQ 05, 12<br>BR 00, 06, 09, 12–16 | F 01–06<br>`ScoreCalculator.calculate`<br>`ScoreCalculator.reconcile` | [03 · UC-05](03-analysis-model.md#uc-05-verify-scorecard)<br>[Sequence](../diagrams/analysis/sequence/UC-05-verify-scorecard-p1.png) · [Communication](../diagrams/analysis/communication/UC-05-verify-scorecard.png) |
| [UC-06](02-software-requirements.md#uc-06-finalize-qualification-ranking)<br>Finalize Qualification Ranking | BRQ 01, 06, 12<br>BR 00, 01, 04, 06, 07, 12, 18, 20 | F 07–10, 13<br>`RankingCalculator.rank`<br>`SeedCalculator.seed`<br>`ShootOffComparator.compare` | [03 · UC-06](03-analysis-model.md#uc-06-finalize-qualification-ranking)<br>[Sequence](../diagrams/analysis/sequence/UC-06-finalize-qualification-ranking.png) · [Communication](../diagrams/analysis/communication/UC-06-finalize-qualification-ranking.png) |
| [UC-07](02-software-requirements.md#uc-07-finalize-match-result)<br>Finalize Match Result | BRQ 01, 08, 12<br>BR 00, 01, 06, 10, 12, 17–19 | F 11–13<br>`MatchScoringPolicy.decide`<br>`ShootOffComparator.compare` | [03 · UC-07](03-analysis-model.md#uc-07-finalize-match-result)<br>[Sequence](../diagrams/analysis/sequence/UC-07-finalize-match-result.png) · [Communication](../diagrams/analysis/communication/UC-07-finalize-match-result.png) |
| [UC-08](02-software-requirements.md#uc-08-correct-verified-score)<br>Correct Verified Score | BRQ 09, 12<br>BR 00, 04, 09, 11, 12 | `ImpactAnalyzer.analyze` | [03 · UC-08](03-analysis-model.md#uc-08-correct-verified-score)<br>[Sequence](../diagrams/analysis/sequence/UC-08-correct-verified-score.png) · [Communication](../diagrams/analysis/communication/UC-08-correct-verified-score.png) |
| [UC-09](02-software-requirements.md#uc-09-publish-official-results)<br>Publish Official Results | BRQ 08, 10, 12<br>BR 00, 11, 12, 20 | F 14<br>`FinalRankingCalculator.compile` | [03 · UC-09](03-analysis-model.md#uc-09-publish-official-results)<br>[Sequence](../diagrams/analysis/sequence/UC-09-publish-official-results.png) · [Communication](../diagrams/analysis/communication/UC-09-publish-official-results.png) |
| [UC-10](02-software-requirements.md#uc-10-look-up-published-results)<br>Look Up Published Results | BRQ 11<br>BR 11, 12, 20, 22 | — | [03 · UC-10](03-analysis-model.md#uc-10-look-up-published-results)<br>[Sequence](../diagrams/analysis/sequence/UC-10-look-up-published-results.png) · [Communication](../diagrams/analysis/communication/UC-10-look-up-published-results.png) |
| [UC-11](02-software-requirements.md#uc-11-view-live-scores)<br>View Live Scores | BRQ 13<br>BR 07, 21, 22 | F 03, 04, 07, 11, 12<br>`LiveScoreboard.build` | [03 · UC-11](03-analysis-model.md#uc-11-view-live-scores)<br>[Sequence](../diagrams/analysis/sequence/UC-11-view-live-scores.png) · [Communication](../diagrams/analysis/communication/UC-11-view-live-scores.png) |

## Use case ownership

Khắc Trung (M1) maintains UC-01 to UC-03. Quân (M3) maintains UC-04 to UC-11 and integrates the shared models and RDS. Each use case includes its specification, sequence diagram and communication diagram.

The table shows the original allocation, not individual contributions.

| Slot | Member | Use cases |
|---|---|---|
| M1 | Khắc Trung | UC-01, UC-02, UC-03 |
| M2 | | UC-04, UC-05 |
| M3 | Quân | UC-06, UC-11 |
| M4 | | UC-07, UC-08 |
| M5 | Tuấn | UC-09, UC-10 |
