# Archery Recorder: Software Requirements Specification

## 1. Introduction

### 1.1 Purpose and scope

This specification states the acceptance conditions for the committee's results software: approved inputs, score entry and review, rankings, amendments and numbered editions for about 100 athletes. The committee supplies the rules, schedules and decisions, so the application makes no field rulings.

### 1.2 Definitions and acronyms

| Term | Meaning |
|---|---|
| WA | World Archery. |
| End | A group of arrows scored together; a completed set in set play awards set points. |
| Target butt | The backing that holds the target face; several athletes can share one in a session. |
| M / X | Miss (zero) / inner ten (ten points). Neither is a blank cell. |
| Paired / PaperFallback | A card with one electronic and one paper record / two signed paper records transcribed later. |
| Seed / lineup | Qualification standing used for pairing / athletes confirmed to shoot a match. |
| Boundary | Cutoff between ranks N and N+1 where equal totals need a shoot-off. |
| DNS / DNF / DSQ | Did not start / did not finish / disqualified. These are statuses, not scores. |
| Edition | Numbered official snapshot for a defined event or round. |
| PDF / CSV | Portable Document Format / comma-separated values. |

## 2. Overall description

### 2.1 Product perspective

One browser application serves three operational roles. A modular application server checks permissions and scoring rules, and one database holds the authoritative records. Lists show the authorized records as of opening or reload, and issuing an edition is separate from finalizing a sporting result.

### 2.2 User classes and permissions

| Actor | Permitted work | Restriction |
|---|---|---|
| A1 Results Officer | Configure events, record entries, assign cards, confirm lineups, publish and retrieve editions. | Cannot enter, verify or amend scores. |
| A2 Scorekeeper | Enter, save or submit assigned cards and report a paper mismatch. | Cannot verify or retrieve editions. |
| A3 Judge | Verify cards, certify and finalize results, approve amendments for assigned events. | Cannot verify a card they entered, publish or retrieve editions. |

Operators log in individually, and the server checks the active role and duty on each request. Athletes, managers and field officials supply evidence but have no application account.

### 2.3 Operating environment and constraints

The browser needs a server connection to read or save a record. Each paper blank carries the same identifier as its electronic card, and the server dates transactions. The committee controls the distribution and retention of downloaded results before field use.

### 2.4 Assumptions and limitations

- **Rule configuration:** the officer enters the approved scoring method and thresholds; there is no fixed event profile.
- **Paper evidence:** the card holds no separately signed short-count, and transcription cannot prove the two paper records were kept independently.
- **Judge input:** the judge supplies sanctions, shoot-off outcomes and allowances that the recorded details cannot reconstruct.
- **Completed matches:** a correction never reopens a completed match; the judge reviews its impact only.

## 3. Specific requirements

### 3.1 Use case diagram and owners

Figure 1 separates recording a score (A2), accepting a result (A3) and issuing it (A1).

![Three actors and the eleven Archery Recorder use cases](../diagrams/requirements/use-case.png)

Figure 1. Actor participation in Archery Recorder. [Diagram source](../diagrams/requirements/use-case.drawio)

The owner is the coursework member responsible for the specification, not a software permission.

| ID | Use case | Actor | Owner |
|---|---|---|---|
| UC-01 | Configure Event | A1 | M1 |
| UC-02 | Record Entries | A1 | M1 |
| UC-03 | Prepare Scorecards | A1 | M1 |
| UC-04 | Enter Scorecard | A2 | M2 |
| UC-05 | Verify Scorecard | A3 | M2 |
| UC-06 | Finalize Qualification Result | A3 | M3 |
| UC-07 | Finalize Match Result | A3 | M4 |
| UC-08 | Amend Verified Result | A3 | M4 |
| UC-09 | Publish Official Results | A1 | M5 |
| UC-10 | Look Up Published Results | A1 | M5 |
| UC-11 | Confirm Team Lineup | A1 | M3 |

### 3.2 Use case specifications

Each flow starts with the named actor signed in and acting within their duties. BR-00 and BR-12 apply throughout, and a rejected action leaves the official record unchanged.

#### UC-01 Configure Event

**Owner:** M1  
**Primary actor:** A1 Results Officer  
**Secondary actors:** None  
**Description:** A1 configures an event under the approved regulations.  
**Trigger:** The committee approves an event or revised rules.

**Preconditions:**

- PRE-1. The approved regulations are available.

**Postconditions:**

- POST-1. A new event is open at rule version 1, or an existing event has a new version.

**Normal flow:**

1. A1 selects the event type and enters gender, bow category, distance, ends and arrows per end.
2. A1 selects the scoring method with its threshold or match length, and sets the make-up policy and team notice cutoff.
3. A1 sets the tie order, match chart and default boundary ranks.
4. The system validates the form. A1 saves and receives the version number.

**Alternative flows:**

**A4.1 Revise rules used by a finalized result (Step 4):**

1. A1 gives the basis for the amendment. The system saves the next version, and the finalized result keeps its original.

**Exceptions:**

**E4.1 Invalid event (Step 4):** Missing fields or a duplicate event block creation.

**Priority:** High  
**Business rules:** BR-00, BR-01, BR-03, BR-05, BR-07, BR-08, BR-10, BR-12, BR-13, BR-17, BR-19.

#### UC-02 Record Entries

**Owner:** M1  
**Primary actor:** A1 Results Officer  
**Secondary actors:** None  
**Description:** A1 records approved athletes and delegation entries for an event.  
**Trigger:** An approved entry list arrives.

**Preconditions:**

- PRE-1. The event is configured.

**Postconditions:**

- POST-1. Confirmed valid entries belong to the selected event.

**Normal flow:**

1. A1 selects the event and uploads the entry file or enters rows.
2. The system checks athlete ID, name, gender, delegation and bow category, and previews valid rows and errors.
3. A1 confirms, and the system records the athlete and delegation entries.

**Alternative flows:**

**A2.1 Same name with different IDs (Step 2):**

1. A1 checks the athlete IDs and confirms the distinct entries.

**A3.1 Withdraw an athlete who has a card (Step 3):**

1. A1 withdraws the entry, which keeps its card.

**Exceptions:**

**E2.1 Invalid or duplicate row (Step 2):** A1 corrects or drops the row; a second entry for the same athlete and event is rejected.

**E3.1 Too few eligible members (Step 3):** No team entry is created.

**Priority:** High  
**Business rules:** BR-00, BR-02, BR-03, BR-12.

#### UC-03 Prepare Scorecards

**Owner:** M1  
**Primary actor:** A1 Results Officer  
**Secondary actors:** None  
**Description:** A1 prepares numbered scorecards for the approved session or match.  
**Trigger:** The committee releases a session plan or match pairing.

**Preconditions:**

- PRE-1. The event entries exist.
- PRE-2. The committee has supplied the session plan or match pairing.

**Postconditions:**

- POST-1. Each qualification athlete or contested side has an assigned blank.
- POST-2. A recorded bye has no card.

**Normal flow:**

1. A1 selects a round and places each athlete on a session target, or records the supplied pairing.
2. A1 assigns the scorekeeper. The system checks placement, duty conflicts and, for a team match, both confirmed lineups.
3. The system creates the cards as Not entered and shows the numbered blanks for matching paper codes. Reopening a blank creates no second card.

**Alternative flows:**

**A1.1 Official bye (Step 1):**

1. A1 records the bye. The present side advances without a card or UC-07.

**A3.1 Reassign a scorekeeper (Step 3):**

1. The system keeps the athlete and the identity of the person who entered the card.

**Exceptions:**

**E1.1 Incomplete pairing (Step 1):** A missing opponent is not a bye; A1 completes the pairing or records a bye.

**E2.1 Assignment conflict or missing lineup (Step 2):** Duplicate placement or simultaneous target duties block creation. A missing lineup means A1 must complete UC-11 first.

**Priority:** High  
**Business rules:** BR-00, BR-02, BR-08, BR-12, BR-13, BR-19.

#### UC-04 Enter Scorecard

**Owner:** M2  
**Primary actor:** A2 Scorekeeper  
**Secondary actors:** None  
**Description:** A2 submits an assigned scorecard for verification.  
**Trigger:** An assigned card is ready for entry or has been returned.

**Preconditions:**

- PRE-1. The assigned card is Not entered, Draft or Returned.

**Postconditions:**

- POST-1. On submission, the card is Submitted.
- POST-2. The card appears when the assigned judge next loads the worklist.

**Normal flow:**

1. A2 identifies the card by paper code or assignment. The system checks the assignment and shows the athlete or team, session, ends and any return reason.
2. A2 checks the identity against the paper and enters each played end's arrows in called order. Qualification uses individual cards; a team match card covers the whole side.
3. A2 enters the written paper total and counts and confirms the required signatures.
4. A2 submits. The server checks assignment, state, revision, values, played ends and signatures, and reports the committed state.

**Alternative flows:**

**A2.1 Save partial entry (Step 2):**

1. A2 saves without a signature; Not entered or Draft becomes Draft, while Returned keeps its state and reason.

**A2.2 Paper discrepancy (Step 3):**

1. A2 rechecks the figures and leaves missing paper figures blank, flagged for the judge.

**A2.3 Two signed paper originals (Step 3):**

1. A2 records both original references on the PaperFallback revision with the lower disputed arrows and lower written total.
2. A2 submits for review under BR-14.

**Exceptions:**

**E1.1 Unknown or unassigned code (Step 1):** The system reveals no card details.

**E2.1 Paper identity mismatch (Step 2):** A2 stops entry and records a reason, which A1 sees on the next setup-list load.

**E4.1 Invalid arrow or missing signature (Step 4):** A blank in a played end blocks submission; an actual miss is M and an unplayed set stays absent.

**E4.2 Duplicate, stale or lost reply (Step 4):** A second submission is refused. After a rejection or lost reply, A2 reloads the card.

**Priority:** High  
**Business rules:** BR-00, BR-05, BR-12, BR-13, BR-14, BR-15.

#### UC-05 Verify Scorecard

**Owner:** M2  
**Primary actor:** A3 Judge  
**Secondary actors:** None  
**Description:** A3 verifies a submitted scorecard against its signed evidence.  
**Trigger:** A submitted card appears in the assigned event worklist.

**Preconditions:**

- PRE-1. The card is Submitted in the assigned event.
- PRE-2. A3 did not enter the card.

**Postconditions:**

- POST-1. A verified card is locked and names its verifier and time.

**Normal flow:**

1. A3 checks the selected card's code, arrows, totals, paper figures and notes against the signed original.
2. A3 selects Verify. The server checks the duty, the actual enterer, the state and the reviewed revision.
3. On success the card is locked with its verifier and time.

**Alternative flows:**

**A2.1 PaperFallback review (Step 2):**

1. The system shows both original references, and A3 checks both originals and the capped total.

**A2.2 Scoring call (Step 2):**

1. A3 records the end, call type, original and awarded values, reason and rule reference. The system recalculates and keeps the card Submitted.

**A2.3 Penalty (Step 2):**

1. A3 records the offence, end, forfeited value and rule reference. The system applies it to the scoring end and keeps the originals.

**A2.4 Interruption or late arrival (Step 2):**

1. A3 checks the event allowance and records the reason, authorizing official and arrows; a late arrival needs the chair's separate decision.

**Exceptions:**

**E2.1 Incorrect entry or missing written total (Step 2):** A3 returns the card with a reason. A computed total never replaces a missing written one.

**E2.2 Insufficient evidence (Step 2):** A3 holds the card with a reason, and an assigned judge may release it to Submitted.

**E3.1 Self-verification (Step 3):** The server rejects the actual enterer, even after reassignment or a role change.

**E3.2 Stale review (Step 3):** Each command carries the reviewed revision; a changed revision is rejected and A3 reopens the card.

**Priority:** High  
**Business rules:** BR-00, BR-06, BR-09, BR-12, BR-13, BR-14, BR-15, BR-16, BR-19.

#### UC-06 Finalize Qualification Result

**Owner:** M3  
**Primary actor:** A3 Judge  
**Secondary actors:** None  
**Description:** A3 certifies qualification scores and finalizes the seed order.  
**Trigger:** Qualification ends or an affected ranking needs recomputation.

**Preconditions:**

- PRE-1. The round's entries and their card or disposition records are available.

**Postconditions:**

- POST-1. The finalized ranking names its rule version, counted card revisions and seed contributors.

**Normal flow:**

1. The system checks entries against verified cards and official dispositions, orders eligible totals by the event tie rules and appends status-only entries.
2. A3 checks totals and counts, then certifies the scores. Certification is official but does not finalize the seed order.
3. The system lists equal totals across boundaries. A3 records the last-distance shoot-off outcomes and the entries reorder.
4. A3 finalizes the ranking once no boundary tie remains.

**Alternative flows:**

**A1.1 Status without score (Step 1):**

1. DNS, DNF, DSQ and incomplete teams are listed after ranked entries with empty rank, seed and total.

**A1.2 Ordinary tie (Step 1):**

1. Entries still tied after countback share a rank; A3 may note an external disk toss for bracket position.

**A1.3 Correction after computation (Step 1):**

1. The previous table stays as history, and A3 recomputes, certifies again and reviews the boundaries.

**Exceptions:**

**E1.1 Missing evidence (Step 1):** The system lists the unverified cards or missing dispositions and computes nothing.

**E4.1 Unresolved boundary tie (Step 4):** The tie blocks finalization but not certification.

**Priority:** High  
**Business rules:** BR-00, BR-01, BR-04, BR-06, BR-07, BR-12, BR-18, BR-20.

#### UC-07 Finalize Match Result

**Owner:** M4  
**Primary actor:** A3 Judge  
**Secondary actors:** None  
**Description:** A3 confirms the outcome for each side of a contested match.  
**Trigger:** A contested match ends or a numbered exceptional decision arrives.

**Preconditions:**

- PRE-1. A contested match exists in A3's assigned event.

**Postconditions:**

- POST-1. Both sides have confirmed outcomes.
- POST-2. The match records any applicable placing basis.

**Normal flow:**

1. A3 selects the match and checks both sides for a numbered exceptional decision first.
2. Without one, the system needs two verified cards and compares set points with the threshold, or cumulative totals after the match length.
3. A3 reviews the proposed outcome and finalizes both sides against the applied rule version.
4. A scored elimination loss records the round lost and the one-arrow average rounded up to three decimals. A medal match records eligible placings, and team medals belong to the athletes who shot that round.

**Alternative flows:**

**A1.1 Forfeit or no-show (Step 1):**

1. A3 records the decision number, affected side and grounds; the present side wins with no arrow scores.

**A1.2 Disqualification (Step 1):**

1. A3 records the decision number, affected side and grounds, including any unauthorized team member, and records dispositions instead of scores.

**A2.1 Tied score (Step 2):**

1. A3 records the shoot-off arrows and closest order. A persisting tie repeats the shoot-off, and absence at the announcement forfeits it.

**Exceptions:**

**E2.1 Missing verified card (Step 2):** Without a numbered decision, either side lacking a verified card blocks a scored outcome.

**Priority:** High  
**Business rules:** BR-00, BR-06, BR-07, BR-10, BR-12, BR-17, BR-18, BR-19, BR-20.

#### UC-08 Amend Verified Result

**Owner:** M4  
**Primary actor:** A3 Judge  
**Secondary actors:** None  
**Description:** A3 amends a verified score or published placing on official evidence.  
**Trigger:** An official report supports a correction or a post-publication DSQ.

**Preconditions:**

- PRE-1. A verified card or published placing exists in the assigned event.

**Postconditions:**

- POST-1. The approved correction is versioned.
- POST-2. Affected active rankings need recomputation.
- POST-3. Affected current editions are under amendment.

**Normal flow:**

1. A3 selects the card and enters the proposed value, reason and report number.
2. The system previews the impact on rankings, team seeds, matches and editions; the seed review covers all eligible members.
3. A3 approves. A new card version is saved, affected rankings become NeedsRecompute and current editions are flagged. Issued snapshots do not change.

**Alternative flows:**

**A1.1 Post-publication disqualification (Step 1):**

1. A3 selects the entry, supplies the decision, grounds and report number, and approves. The entry loses its gained position and the results need re-finalization.

**A2.1 Completed match affected (Step 2):**

1. The match is flagged for review and its outcome stands.

**A3.1 Cancel before approval (Step 3):**

1. A3 cancels the proposal and nothing changes.

**Exceptions:** None.

**Priority:** High  
**Business rules:** BR-00, BR-04, BR-09, BR-11, BR-12, BR-20.

#### UC-09 Publish Official Results

**Owner:** M5  
**Primary actor:** A1 Results Officer  
**Secondary actors:** None  
**Description:** A1 issues a numbered edition of official results for an event or round.  
**Trigger:** The committee requests an official issue for an event or round.

**Preconditions:**

- PRE-1. A1 has identified the event or round to publish.

**Postconditions:**

- POST-1. The scope has a numbered, timestamped edition.
- POST-2. The new edition supersedes its predecessor, if any.

**Normal flow:**

1. A1 selects the scope. The system checks that qualification in scope and every contested match are final and that every bye is recorded; a bye needs no card or result. The preview fixes the source revisions and current edition, and only an event-end preview includes placings and their basis.
2. A1 approves. The server prepares the output, locks the scope and rechecks eligibility against the approved revisions. In one transaction it marks the predecessor Superseded, inserts the edition and records the release.
3. A1 receives the edition number and PDF; CSV comes from the same snapshot.

**Alternative flows:**

**A1.1 Cancel preview (Step 1):**

1. A1 cancels before approval and only the preview is discarded.

**Exceptions:**

**E1.1 Open results (Step 1):** The system lists the outstanding results and blocks issue.

**E2.1 Stale preview or repeated confirmation (Step 2):** Changed sources, an intervening issue or a second confirmation create no edition; A1 prepares a fresh preview. A failure before issue leaves the previous edition intact.

**E3.1 Delivery failure after issue (Step 3):** A1 retrieves the same edition through UC-10.

**Priority:** High  
**Business rules:** BR-00, BR-01, BR-11, BR-12, BR-20.

#### UC-10 Look Up Published Results

**Owner:** M5  
**Primary actor:** A1 Results Officer  
**Secondary actors:** None  
**Description:** A1 retrieves an official result from a previously issued edition.  
**Trigger:** The office needs a previously issued result.

**Preconditions:**

- PRE-1. An officer session is active.

**Postconditions:**

- POST-1. Lookup and download leave results unchanged and issue no edition.

**Normal flow:**

1. A1 searches by event, round, match, athlete ID or team ID, and the system lists the matching editions with their numbers and statuses.
2. A1 selects one. The system shows its saved contents, separates seed contributors from actual shooters and names the placing basis.
3. A1 may download a PDF or CSV rendered from that snapshot with its current status. The stored issue-time PDF does not change.

**Alternative flows:**

**A2.1 Selected edition (Step 2):**

1. A status-only entry shows its disposition without a score or rank; a superseded edition shows itself, not its replacement.

**Exceptions:**

**E1.1 No match (Step 1):** The system reports that no official edition or matching result exists.

**Priority:** Medium  
**Business rules:** BR-00, BR-11, BR-12, BR-20.

#### UC-11 Confirm Team Lineup

**Owner:** M3  
**Primary actor:** A1 Results Officer  
**Secondary actors:** None  
**Description:** A1 confirms the eligible athletes who will shoot a team match.  
**Trigger:** A team needs its lineup confirmed or a written substitution is received.

**Preconditions:**

- PRE-1. The team entry exists.
- PRE-2. Qualification ranks are available.

**Postconditions:**

- POST-1. The system records a lineup version separate from the team seed.
- POST-2. Confirmation creates no cards; UC-03 prepares match cards only after both lineups are confirmed.

**Normal flow:**

1. A1 selects the team and the system proposes the eligible qualification-based lineup.
2. The system checks team composition and eligibility, and A1 confirms.
3. The system rechecks eligibility, substitution conditions and card existence, then saves the version with its confirmation time.

**Alternative flows:**

**A2.1 Written substitution (Step 2):**

1. A1 records the substitute, form number and receipt time; receipt at or before cutoff qualifies even if confirmation is later.

**Exceptions:**

**E2.1 Invalid notice or member (Step 2):** A missing or late notice, or an ineligible member, blocks the lineup.

**E3.1 Existing match card (Step 3):** The change is blocked after match card creation.

**Priority:** High  
**Business rules:** BR-00, BR-03, BR-04, BR-08, BR-12.

### 3.3 Business rules

| ID | Rule | Source |
|---|---|---|
| BR-00 | Every persisted business write and its AuditEntry commit in one transaction, naming actor, server time, target and old/new values. Previews, cancellation and downloads change no business history. | Project audit policy |
| BR-01 | Each event has versioned rules, and a finalized result keeps the version applied to it. | Committee configuration policy |
| BR-02 | Identify athletes by ID. An athlete may enter several events but only once per event. | Approved entry list |
| BR-03 | A team is three athletes of one delegation, gender and bow category. A mixed team is one eligible man and one eligible woman of the same delegation and category. One delegation team per event. | Tournament entry conditions |
| BR-04 | A team seed sums its delegation's three highest eligible verified scores; a mixed-team seed uses the highest man and woman. Retain the counted members. A short team has no seed. | Tournament seeding rules |
| BR-05 | Accept M, 1–10 or X, and never convert an empty cell to zero. Require all arrows of played ends only. | WA Book 3, scoring; project completeness policy |
| BR-06 | Only verified cards contribute scores to a finalized result. A numbered official decision can supply a status instead. | Project verification policy |
| BR-07 | Use the applied version's tie order; the 2026 defaults are Xs then 10s at long distance and 10s then 9s at 18/25 m. Surviving ordinary ties share a rank. Equal totals across a boundary need a shoot-off, not counts. Chart size sets the entry boundary, and the 104-athlete and 24-athlete/team charts with byes also use rank 8. | WA Book 3 Art. 12.5; Book 2 Appendix 3 |
| BR-08 | Default to the three highest-ranked eligible athletes, or the highest eligible man and woman. A substitute must have shot qualification for the same delegation and bow category and meet gender eligibility. Require the manager's form number and documented receipt by the approved results verifier or judges' chair at or before cutoff, default 15 minutes before official practice for the first team match. No change after card creation. | WA Book 3 Art. 11.4.5; approved event rules |
| BR-09 | Lock verified cards; change a verified value only through an approved, versioned amendment. | Project correction policy |
| BR-10 | Use set scoring for recurve and cumulative scoring for compound. | WA Book 3, match scoring |
| BR-11 | Issue only when qualification in scope is final, every contested match is final and every bye is recorded. Keep the issued snapshot and original PDF unchanged, and supersede only the current edition for the same scope. | Committee publication policy |
| BR-12 | Enforce role and assignment on the server. Record assignedTo, enteredBy and verifiedBy separately. A judge must not verify a card they entered, and reassignment keeps entry provenance. | Project duty policy |
| BR-13 | Normally use one electronic and one paper card, with paper deciding a disputed arrow. Without electronic entry, keep two independently signed paper originals. The scorer and athlete sign; another athlete on the same butt signs the scorer's own card. A missing signature or total may be corrected before the next stage. | WA Book 3 Art. 12.4; field procedure |
| BR-14 | For Paired cards reconcile arrows to paper. A written total is required for verification, not submission, and unwritten paper 10s or Xs are not registered. For PaperFallback only, take the lower disputed arrow values and accept the lesser of the lower written total and the reconciled arrow sum. Missing evidence is not zero. | WA Book 3 Art. 12.4.1 |
| BR-15 | Record calls in descending order within an end. A line cutter scores higher, and excess arrows count at the lowest required values. Wrong face, outside the scoring zone or an unshot required team arrow in a played end scores M. A judge rules on bouncers, pass-throughs, hanging or concealed arrows, using the lowest unmarked hole when ambiguous. | WA Book 3 Arts. 12.1–12.2 |
| BR-16 | Keep original values. For early, late, out-of-sequence or excess-turn shots, record the judge's highest-arrow forfeiture as M in the applicable end, and apply a next-end penalty to that scoring end. Multiple arrows in one spot on a multi-spot face count the lowest. Identify the judge. | WA Book 3 Art. 13.3 |
| BR-17 | A won set earns 2 points and a tie 1 per side. The threshold is 6 points for individuals and 5 for team or mixed team; for compound compare cumulative totals after 5 individual or 4 team ends. | WA Book 3 Art. 12.1.4 |
| BR-18 | Individual shoot-off: one arrow each, compare score then closeness, repeat for equal distance or two misses. Team or mixed: one arrow per member, compare totals then closest arrows in order, repeat if unresolved. Absence at the official announcement forfeits the shoot-off. | WA Book 3 Art. 12.5.2 |
| BR-19 | A bye advances without scoring. Absence at order determination or match start forfeits the match without arrows. A late arrival forfeits missed arrows unless the judges' chair accepts force majeure, then allowing up to 12 make-up arrows after the distance. Where the event level permits, verified equipment failure or confirmed medical need allows about 15 minutes or two 6-arrow or three 3-arrow ends, excluding world-ranking and international events. | WA Book 3 Arts. 11.4.1–11.4.3 |
| BR-20 | Medal matches decide medal placings. Rank nonqualifiers by qualification score and other eligible eliminated entries by losing-round one-arrow average rounded up to 0.001. A DSQ removes gained position. List status-only entries after ranked entries without rank, seed or countable total. | WA Book 3 Arts. 12.6, 13.1, 13.5; results display policy |

### 3.4 External interfaces

| ID | Interface | Input, action and response |
|---|---|---|
| IF-01 | LoginUI: all actors | Accept operator ID and masked PIN; show the active identity and its duties only. |
| IF-02 | EventConfigUI: A1 | Edit event parameters and cutoffs; show validation errors and the saved rule version. |
| IF-03 | EntryListUI: A1 | Upload or enter rows; preview row errors, confirm entries and mark withdrawals. |
| IF-04 | ScorecardSetupUI: A1 | Assign targets, record byes and retrieve numbered blanks; show conflicts, missing lineups and reported mismatches. |
| IF-05 | ScoreEntryUI: A2 | Identify an assigned card by code, enter arrows, signatures and paper figures; save, report a mismatch or submit. Distinguish acceptance from rejection or an unknown outcome. |
| IF-06 | VerificationUI: A3 | Compare source records, calls, penalties and allowances; verify, hold or return with a reason. |
| IF-07 | RankingUI: A3 | Show verified totals, seed contributors and boundary ties; certify, record shoot-offs and finalize. |
| IF-08 | MatchResultUI: A3 | Show both sides and the scoring basis; record shoot-offs or numbered decisions and confirm both outcomes. |
| IF-09 | AmendmentUI: A3 | Accept the report number, grounds and proposed change; show affected results before approval or cancellation. |
| IF-10 | PublicationUI: A1 | Select a scope, list blockers, preview, cancel or issue; return the edition number, time and download. |
| IF-11 | LookupUI: A1 | Search editions, select a version, inspect its status and placing basis, and download PDF or CSV. |
| IF-12 | LineupUI: A1 | Show seed contributors apart from proposed shooters; accept form and receipt time, validate and confirm. |
| IF-13 | Software: entry file | A1 supplies an approved file with athlete ID, name, gender, delegation and bow category. Validate and preview before writing entries. |
| IF-14 | Software: result files | Render downloads from the authorized edition's frozen results and current status, naming its scope and number in both formats. The original issued PDF stays unchanged; there is no external results API. |
| IF-15 | Hardware | Use a standard browser device with display, keyboard or touch input and ordinary file upload and download. No special hardware is needed. |
| IF-16 | Communications | Use authenticated HTTPS request and reply for commands, queries and file transfer. Reject stale writes and return the current state or a reason. |

### 3.5 Non-functional requirements

Correct scores, independent authorization and an attributable history outrank response time. Timing tests use a round of about 100 cards of 72 arrows, with 30 distinct scorekeepers submitting in two minutes, repeated ten times with eligible cards. These are acceptance targets, not measured results.

| ID | Acceptance criterion | How to measure |
|---|---|---|
| NFR-01 | Match the judge-approved answer sheet completely: boundary and ordinary ties, short team, substitution, forfeit, penalty, two-paper reconciliation and post-issue DSQ. | Compare both outcomes, seed contributors and edition placings. Include written totals of 57 and 60 with reconciled arrows summing to 58: accept 57. A Paired card without a total must not verify. |
| NFR-02 | At peak, p95 from Submit to committed response is at most 2 seconds. | Time 300 valid submissions at the browser; count timeouts as failures. |
| NFR-03 | At least 95% of authorized worklist reloads at peak finish within 3 seconds, and each successful load contains every in-scope submission awaiting verification at query start. | Time requests from reload to displayed list and compare rows with committed records at query start. Exclude operator delay. |
| NFR-07 | Zero unauthorized reads or writes in the role and duty test matrix. | Exercise direct requests and screens for cross-event access, reassignment, own-entry verification, officer-only edition access and account changes. |
| NFR-08 | All tested write types satisfy BR-00 with zero unmatched records. | Compare committed writes with their audit entries, including drafts, certifications and tie decisions. Force a failure before commit and verify neither change survives. |
| NFR-09 | Five of five operators pick the correct assigned card and tell saved draft, committed submission, rejection and unknown outcome apart without help. | Present similar paper codes and each outcome, including a lost reply. Observe identification and recovery by reload. |
| NFR-11 | No PINs, signature images or private contact fields appear in PDF or CSV, and every rehearsal recipient has a designated custodian. | Inspect both formats and reconcile the distribution list with the committee's authorized recipients. |
| NFR-12 | All before, at and after cutoff decisions use the documented receipt time, unaffected by browser clock or later confirmation. | Test identical requests received one second before, at and one second after cutoff; accept the first two and reject the last. Repeat with a changed browser clock. |

NFR-04 through NFR-06 and NFR-10 are retired identifiers and have not been reassigned.

### 3.6 Data requirements summary

| Records | Required distinction or relationship |
|---|---|
| Event, rule version, round, entry and athlete | Stable athlete ID across events; the rule version retained by official results. |
| Target assignment, match and lineup | Supplied pairing, actual shooters and seed contributors kept apart. Store noticeReceivedAt separately from confirmedAt. |
| Scorecard, ends, arrows and decisions | Retain provenance, written and computed figures, signatures and operator identities per card history. A PaperFallback revision names both originals, and a call keeps its reason and rule reference. A qualification decision targets an entry; a match decision names the affected side. |
| Qualification ranking and match result | Name the counted cards, seed contributors, tie decisions, status-only entries and each side's outcome and placing basis. |
| Edition and audit history | Keep scoped, numbered snapshots and supersession history, linked to the operator and the affected record. |

See the [analysis entity diagram](../diagrams/analysis/entity-classes.drawio), [entity overview](../diagrams/analysis/entity-classes-p1.png) and [scorecard ownership detail](../diagrams/analysis/entity-classes-p2.png).

## References

- [SWD392 project brief](brief/project-brief.md) and [business requirements](01-business-requirements.md).
- [ISO/IEC/IEEE 29148:2018, Requirements engineering](https://www.iso.org/standard/72089.html).
- [ISO/IEC 25010:2023, Product quality model](https://www.iso.org/standard/78176.html).
- [World Archery, Book 3: Target Archery, 27 January 2026](https://extranet.worldarchery.sport/documents/index.php/Rules/Rule_Book_versions/2026-01-27/EN-Book_3_-_2026-01-27_Version.pdf) and [World Archery rulebooks, including Book 2 match charts](https://www.worldarchery.sport/rulebook).
