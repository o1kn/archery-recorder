# Architecture and detailed design

This page turns the [analysis model](03-analysis-model.md) into an architecture and a class design.

## 1. From communication diagrams to architecture

The overview groups links from all eleven use cases by subsystem. The four detail pages show which participants share each link. For example, ScorecardControl serves both entry and review, but only review checks that the judge did not enter the card.

Figure 2 groups actor-facing screens into one browser application, the coordinators and controls into one application server, and every module onto the same database.

![Integrated communication by subsystem](../diagrams/design/integrated-communication-p1.png)

Figure 1a. Subsystem links and their use cases. [Draw.io source for Figures 1a–1e](../diagrams/design/integrated-communication.drawio).

![Setup collaborations](../diagrams/design/integrated-communication-p2.png)

Figure 1b. Event setup, entries and lineups (UC-01, UC-02, UC-11).

![Scorecard collaborations](../diagrams/design/integrated-communication-p3.png)

Figure 1c. Scorecard setup, entry and independent review (UC-03–05).

![Ranking and match collaborations](../diagrams/design/integrated-communication-p4.png)

Figure 1d. Qualification rankings and match results (UC-06, UC-07).

![Amendment and edition collaborations](../diagrams/design/integrated-communication-p5.png)

Figure 1e. Amendment, publication and lookup (UC-08–10).

![Preliminary architecture derived from shared participants](../diagrams/design/preliminary-architecture.png)

Figure 2. Preliminary architecture derived from shared participants. [Draw.io source](../diagrams/design/preliminary-architecture.drawio).

## 2. Design decisions and transformations

| ID | Decision | Alternative considered | Rationale |
|---|---|---|---|
| DD-01 | One role-aware browser application calls one modular server. | One application per role. | A1, A2 and A3 share records but not permissions. |
| DD-02 | The server checks session, duty, target and transition. | Trust screen controls. | A direct request must not bypass duty or self-verify. |
| DD-03 | Lock the card and compare its expected revision. | Accept the last arrival. | One stale submission must not overwrite another person’s values. |
| DD-04 | Write the BR-00 audit row in the same transaction. | Write it after commit. | A failed audit write after commit would leave a change with no audit record. |
| DD-05 | Query the database when an authorized list opens or reloads. | Trust the last displayed list. | Duties, submitted cards and edition labels change. |
| DD-06 | Prepare the PDF first, then supersede the predecessor and insert the successor under the scope lock. | Insert the new edition before superseding. | The unique current-edition index rejects two current editions; rollback restores the predecessor. |
| DD-07 | Keep the issued snapshot and PDF unchanged and render downloads from that snapshot. | Recalculate from live scores. | A superseded edition stays readable and keeps its figures. |

| Analysis artifact | Design transformation | Result |
|---|---|---|
| External and boundary classes | One authenticated command or query per screen. | Browser screens and server interfaces. |
| Entity diagram | Map ownership and versions to keys and constraints. | Design classes and database schema. |
| Four control statecharts | Guard each operation with the persisted state and the applicable score policy. | Lifecycle controls and policy classes. |
| UC-04, UC-05, UC-08 and UC-09, UC-10 communications | Carry the target and expected revision; split evaluation, issuance and retrieval. | Conflict rejection (DD-03); versioned editions (DD-05–07). |

## 3. Design evaluation and improved architecture

| Scenario | Problem found | Improvement |
|---|---|---|
| Two UC-04 changes cite one revision (NFR-02). | One must lose; the two sets of arrows cannot merge. | DD-03 rejects the stale write for that card only. |
| A judge tries to verify a card they entered, and A2 requests an edition by ID (NFR-07). | Neither request may be served. | DD-02 checks identity and duty at the server, not in the menu. |
| A3 changes an input after an officer previews it (NFR-01). | Releasing the stale preview would publish wrong figures. | DD-06 compares sources and base edition under the lock and rejects. |
| PDF rendering or the release transaction fails (NFR-08). | No partial file, edition or supersession may appear. | Output is prepared first and the release rolls back. |

![Improved architecture with guarded writes and atomic release](../diagrams/design/improved-architecture.png)

Figure 3. Improved architecture with guarded writes and atomic release. [Draw.io source](../diagrams/design/improved-architecture.drawio).

## 4. Architecture views

### Logical and structural view

Views require session, command and edition-read contracts. Application services provide those contracts and use file adapters and an edition repository. Calculation policies cannot accept a result.

![Logical component dependencies](../diagrams/design/components.png)

Figure 4. Logical component dependencies. [Draw.io source](../diagrams/design/components.drawio).

![Logical packages and their member classes](../diagrams/design/packages.png)

Figure 5. Package diagram for the ARS system. [Draw.io source](../diagrams/design/packages.drawio).

![Domain entities](../diagrams/design/design-classes-p1.png)

Figure 6. Domain entities. [Draw.io source](../diagrams/design/design-classes.drawio).

![Controls and calculation policies](../diagrams/design/design-classes-p2.png)

Figure 7. Controls and calculation policies. [Draw.io source](../diagrams/design/design-classes.drawio).

![Boundaries and interfaces](../diagrams/design/design-classes-p3.png)

Figure 8. Boundaries and interfaces. [Draw.io source](../diagrams/design/design-classes.drawio).

### Dynamic view

The [UC-09 publication interaction](03-analysis-model.md#uc-09-publish-official-results) shows what A1 sees when the sources change after preview. Figure 3 shows where the server compares those sources under the scope lock.

### Deployment view

Figure 9 places the browser, application server and database server. Only the application server reaches the database.

![Browser, application server and database server](../diagrams/design/deployment.png)

Figure 9. Browser, application server and database server. [Draw.io source](../diagrams/design/deployment.drawio).

## 5. Detailed class specifications

### Use-case coordinators

| Signature | Purpose |
|---|---|
| `EventConfigCoordinator.saveEvent`, `changeRules` | Save settings; a justified change adds a rule version. |
| `EntryCoordinator.checkEntries`, `saveEntries` | Preview row errors; save only confirmed valid rows. |
| `ScorecardSetupCoordinator.createCards` | One card per valid slot or side; a bye needs none. |
| `LineupCoordinator.eligibleAthletes`, `confirmLineup` | Confirm eligible members; a substitution needs timely documented receipt. |
| `AmendmentCoordinator.preview`, `apply` | Preview impact; approval revises sources and editions, never replaying matches. |
| `LookupCoordinator.find`, `detail`, `export` | A1 searches, reads and exports released editions; no previews. |

### Lifecycle controls

Every ScorecardControl operation checks the assigned duty and compares `expectedVersion` with the stored revision under the card lock.

#### ScorecardControl

| Operation | Allowed when | Result |
|---|---|---|
| `saveDraft` | A2; NotEntered, Draft or Returned. | Draft saved; a Returned card keeps its reason. |
| `submit` | A2; same states; values valid for all played ends. | Submitted with both signatures and paper evidence; missing written figures flagged. |
| `verify` | A3, not the enterer; Submitted; signed evidence reconciled (BR-14). | Verified and locked; judge and server time recorded. |
| `returnCard` | A3; Submitted; a correction reason is given. | Returned; the scorekeeper sees the reason. |
| `hold` | A3; Submitted; a reason for holding is given. | OnHold; the card contributes no score. |
| `release` | A3; OnHold. | Submitted for another review; release does not verify. |
| `rescoreArrow` | A3; Submitted; end, values, reason and rule are given. | The judge’s call is recorded and totals recalculated; stays Submitted. |

#### RankingControl

| Operation | Allowed when | Result |
|---|---|---|
| `compute` | A3; Open or NeedsRecompute; every required entry has a verified card or an official disposition. | Verified scores ranked and seeded, then status-only entries listed below. |
| `certifyScores` | A3; Computed; counted revisions checked. | Scores certified; unresolved boundary ties reported. |
| `recordShootOff` | A3; scores certified; a boundary tie awaits a decision. | The official resolution is recorded; countback cannot settle a boundary tie. |
| `finalize` | A3; certified, with no unresolved boundary. | Finalized with rule version, positions and eligible seeds. |
| `invalidate` | A3 approved a UC-08 change to an input. | NeedsRecompute; the previous version stays as history. |

#### MatchControl

| Operation | Allowed when | Result |
|---|---|---|
| `open` | A3; contested match; verified cards are not required. | Sides, evidence and any decision shown; a bye needs no UC-07. |
| `recordDecision` | A3; numbered forfeit, no-show or DSQ, with grounds. | The side is resolved without inventing arrow scores. |
| `recordShootOff` | A3; verified scores tied, shoot-off pending. | Arrow evidence recorded; an unresolved attempt blocks finalization. |
| `finalize` | A3; ReadyToFinalize through a decision or resolved scored cards. | Both outcomes and applied rules recorded; only eligible placings kept. |

#### EditionControl

| Operation | Allowed when | Result |
|---|---|---|
| `checkScope` | A1; qualification finalized, contested matches Finalized, byes recorded. | A preview pinned to sources and base edition, or a list of blockers. |
| `publish` | A1 approved a preview; input checks repeat under the scope lock. | The old edition is superseded, then the new edition and audit inserted. |
| `markUnderAmendment` | A3 approved an in-scope correction to the current edition. | UnderAmendment; the snapshot and issued PDF stay unchanged. |

### Validators and calculation policies

| Class | Operation | Purpose |
|---|---|---|
| RuleValidator | `validate` | Check settings in the tournament context; creates no version. |
| EntryValidator | `validate` | Check IDs, duplicates and eligibility; report errors per row. |
| AssignmentValidator | `check` | Detect duplicate slots and incompatible duties. |
| LineupValidator | `check` | Check composition, eligibility and the substitution notice by the cutoff. |
| AuthorizationPolicy | `mayVerify` | Check duty and enterer; reassignment never authorizes self-verification. |
| ImpactAnalyzer | `analyze` | Find the tables, matches and editions a change affects. |
| ScoreCalculator | `calculate`, `reconcile` | Score arrows; X is ten points with its own count; paper uses the lower total. |
| PenaltyApplier | `apply` | Apply a recorded penalty to the named end. |
| RankingCalculator | `rank` | Order verified scores under the rules; flag boundary ties. |
| SeedCalculator | `seed` | Count three per team; one man and one woman for mixed. |
| MatchScoringPolicy | `decide` | Decide both sides from two verified cards and any tie. |
| SetSystemPolicy | `decide` | Decide by set points; raw totals do not decide. |
| CumulativeScorePolicy | `decide` | Compare aggregate scores at the configured length. |
| FinalRankingCalculator | `compile` | Compile placings under BR-20; a DSQ removes the place. |

### Domain classes

| Class | Key operations | Effect |
|---|---|---|
| CompetitionEvent | `currentRules` | Exposes its own current rules. |
| RuleSet | `nextVersion` | A validated change adds a version; earlier rules stay. |
| RankingTable | `certifyScores`, `finalize` | Needs verified counted revisions; finalize also needs certification. |
| RankingRow | `hasBoundaryTie` | Uses the applied chart; status-only rows have no rank. |
| TargetAssignment | `matches` | Links a qualification card to its athlete and slot. |
| Scorecard | `submit`, `verify` | One owner per card; controls check authority, state and revision. |
| End | `sumArrows` | Sums scored arrows; an absent arrow is not a miss. |
| Arrow | `rescore` | Authorized, reasoned change only; the prior value stays in history. |
| Match | `finalize` | Records both outcomes; an explicit bye ends without a result. |
| MatchSide | `isBye` | Checks the official bye; a team side pins its lineup version. |
| MatchResult | `appliedRules` | Keeps the rules and the scored elimination-loss evidence. |
| Lineup | `contains` | Membership is per version; later substitutions do not rewrite earlier versions. |
| ResultEdition | `markUnderAmendment`, `supersede` | The status changes; snapshot and issued PDF never do. |
| FinalPlacing | `describeBasis` | Explains the place; a disqualified place is not kept. |
| AuditEntry | `changes` | Append-only evidence of a committed change (BR-00). |

### Server contracts and file boundaries

Each interface is a stateless contract; the provider holds the signature.

| Interface | Provider |
|---|---|
| ICommand | CommandGateway |
| IEditionRead | LookupCoordinator |
| ISession | SessionService |
| IEntryFile | EntryFileReader |
| IExport | ResultExportWriter |

## 6. Database design

Figure 10 shows how a ranking refers to one card revision and a match side to one lineup version.

![Selected PostgreSQL tables, keys and constraints](../diagrams/design/database-schema.png)

Figure 10. Selected PostgreSQL tables, keys and constraints. [Draw.io source](../diagrams/design/database-schema.drawio).

| Tables | Keys and integrity boundary |
|---|---|
| competition_event, rule_set | Rules are keyed by event and version; results cite the applied pair. |
| scorecard, scorecard_revision, arrow_value | One owner per card; revisions keyed by (card, version); NULL is not M; the verifier differs from the enterer. |
| ranking_table, ranking_input, match_result | A ranking input pins the counted revision; one official result per match; the loss average rounds up to three decimals. |
| lineup, lineup_member, match_side | A lineup is keyed by (team, version); a team side cites the confirmed lineup version used for its cards; notice receipt differs from confirmation. |
| decision, scoring_call | Each decision targets exactly one record. Qualification status, eligibility and entry DSQ name an entry. Forfeit (including shoot-off forfeit), no-show and match DSQ name a match side. A scoring call keeps the judge, end, values, reason and rule. |
| audit_entry | Append-only, written under BR-00 and DD-04. |
| publication_scope, result_edition, final_placing | Unique by scope and version; a partial unique index allows one current edition per scope; equal ranks are valid. |

## 7. PIM and PSM grouping

A PIM describes behavior or logical structure without a runtime. A PSM binds the design to protocols, nodes or a database.

| Group | Contents |
|---|---|
| PIM | Use case and business process; context, class, sequence, communication and state diagrams; integrated communication, preliminary and improved architecture, components, packages and design classes. |
| PSM | Deployment (browser, application server, database server over HTTPS and SQL) and the PostgreSQL database schema. |

## References

- [Software requirements](02-software-requirements.md) and [analysis model](03-analysis-model.md).
- ISO/IEC/IEEE 42010:2022, *Software, systems and enterprise — Architecture description*.
- [arc42 architecture documentation template](https://arc42.org/overview).
- Hassan Gomaa, *Software Modeling and Design: UML, Use Cases, Patterns, and Software Architectures*, Cambridge University Press, 2011.
- PostgreSQL 16: [constraints](https://www.postgresql.org/docs/16/ddl-constraints.html), [explicit locking](https://www.postgresql.org/docs/16/explicit-locking.html) and [partial indexes](https://www.postgresql.org/docs/16/indexes-partial.html).
