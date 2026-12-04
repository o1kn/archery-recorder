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
| 2. Business process workflow | [01 · Business process](01-business-requirements.md#business-process) | [business-process.drawio](../diagrams/requirements/business-process.drawio) |
| 3. Use case diagram | [02 · 3.1](02-software-requirements.md#31-use-case-diagram-and-owners) | [use-case.drawio](../diagrams/requirements/use-case.drawio) |
| 4. Use case descriptions | [02 · 3.2](02-software-requirements.md#32-use-case-specifications) | — |
| 5. Product interfaces | [02 · 3.4](02-software-requirements.md#34-external-interfaces) | — |
| 6. Non-functional and quality requirements | [02 · 3.5](02-software-requirements.md#35-non-functional-requirements) | — |
| 7.a.1 Context, external and boundary classes | [03 · Context and external boundaries](03-analysis-model.md#context-and-external-boundaries) | [context.drawio](../diagrams/analysis/context.drawio), [external-boundary-classes.drawio](../diagrams/analysis/external-boundary-classes.drawio) |
| 7.a.2 Entity classes | [03 · Entity classes](03-analysis-model.md#entity-classes) | [entity-classes.drawio](../diagrams/analysis/entity-classes.drawio) · [Overview](../diagrams/analysis/entity-classes-p1.png) · [Ownership detail](../diagrams/analysis/entity-classes-p2.png) |
| 7.a.3 Control class hierarchy | [03 · Control hierarchy](03-analysis-model.md#control-hierarchy) | [control-classes.drawio](../diagrams/analysis/control-classes.drawio) |
| 7.b.1 Communication diagrams | [03 · UC index: sequence and communication drawings for all 11 use cases](03-analysis-model.md#3-dynamic-model) | [01](../diagrams/analysis/communication/UC-01-configure-event.drawio) · [02](../diagrams/analysis/communication/UC-02-record-entries.drawio) · [03](../diagrams/analysis/communication/UC-03-prepare-scorecards.drawio) · [04](../diagrams/analysis/communication/UC-04-enter-scorecard.drawio) · [05](../diagrams/analysis/communication/UC-05-verify-scorecard.drawio) · [06](../diagrams/analysis/communication/UC-06-finalize-qualification-result.drawio) · [07](../diagrams/analysis/communication/UC-07-finalize-match-result.drawio) · [08](../diagrams/analysis/communication/UC-08-amend-verified-result.drawio) · [09](../diagrams/analysis/communication/UC-09-publish-official-results.drawio) · [10](../diagrams/analysis/communication/UC-10-look-up-published-results.drawio) · [11](../diagrams/analysis/communication/UC-11-confirm-team-lineup.drawio) |
| 7.b.2 Statecharts | [03 · 4 State-dependent control](03-analysis-model.md#4-state-dependent-control) | [Scorecard](../diagrams/analysis/state/scorecard.drawio) · [Match](../diagrams/analysis/state/match.drawio) · [Qualification ranking](../diagrams/analysis/state/qualification-ranking.drawio) · [Result edition](../diagrams/analysis/state/result-edition.drawio) |
| 8. Integrated communication, preliminary architecture | [04 · 1](04-architecture-design.md#1-from-communication-diagrams-to-architecture) | [integrated-communication.drawio](../diagrams/design/integrated-communication.drawio), [preliminary-architecture.drawio](../diagrams/design/preliminary-architecture.drawio) |
| 9. Design decisions and transformations | [04 · 2](04-architecture-design.md#2-design-decisions-and-transformations) | [design-classes.drawio](../diagrams/design/design-classes.drawio) |
| 10. Evaluation and improved design | [04 · 3](04-architecture-design.md#3-design-evaluation-and-improved-architecture) | [improved-architecture.drawio](../diagrams/design/improved-architecture.drawio) |
| 11. Architecture views (≥3) | [04 · 4](04-architecture-design.md#4-architecture-views) | [components.drawio](../diagrams/design/components.drawio), [deployment.drawio](../diagrams/design/deployment.drawio) |
| 12. Detailed class specifications | [04 · 5](04-architecture-design.md#5-detailed-class-specifications), [6 Database design](04-architecture-design.md#6-database-design) | [database-schema.drawio](../diagrams/design/database-schema.drawio) |
| 13. PIM and PSM grouping | [04 · 7](04-architecture-design.md#7-pim-and-psm-grouping) | — |

## Use case ownership

Each member owns the use case specification, the sequence diagram, and the communication diagram of the use cases below. Members write their names in the M1–M5 slots.

| Slot | Member | Use cases |
|---|---|---|
| M1 | | UC-01, UC-02, UC-03 |
| M2 | | UC-04, UC-05 |
| M3 | | UC-06, UC-11 |
| M4 | | UC-07, UC-08 |
| M5 | | UC-09, UC-10 |
