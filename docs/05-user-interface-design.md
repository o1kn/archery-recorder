# User interface design

## Screen flow

[Editable screen flow (draw.io)](../diagrams/design/screen-flow.drawio) · [Diagram preview](../diagrams/design/screen-flow.png) · [Figma prototype](https://www.figma.com/proto/ArXyxVt0KNvtNfccux02TM/Archery-Recorder?node-id=1286391002-4&scaling=min-zoom&content-scaling=fixed&page-id=1286391002%3A2&starting-point-node-id=1286391002%3A4)

Each swimlane is one client boundary: ResultsManagerClient, ScorerClient, JudgeClient, or ViewerClient. The arrows show screens reachable from that client's role menu, not execution order. RecoveryCheckUI is the Results Manager's UC-03 alternative after a restore; it compares restored cards with the last acknowledged device receipt and flags missing or uncertain work instead of overwriting it.

## Screen mockups

![The Scorer compares 72 arrow values with the signed card at target 12A.](../figma/Score-entry.png)

Figure 2. Score entry (UC-04, IF-05). The Scorer checks both signatures before submitting Q-0127.

![The Judge compares the electronic total, tens and Xs with the signed original.](../figma/Verification.png)

Figure 3. Verification (UC-05, IF-06). A different official checks the total of 674, including 34 tens and 14 Xs.

![The public board shows each athlete’s progress and distinguishes Draft, Submitted and Verified cards.](../figma/Live-scores.png)

Figure 4. Live scores (UC-11, IF-16). The board shows 674 as Submitted. The standings are unofficial.

![The Judge reviews a tie at 674 above the eight-place qualification cutoff.](../figma/Qualification.png)

Figure 5. Qualification (UC-06, IF-07). At 70 m, Nguyễn Mai Anh places ahead of Li Wen on Xs, 14 to 13.

![The Viewer opens the third-place result and reads how the tie was decided.](../figma/Published-results.png)

Figure 6. Published results (UC-10, IF-11). The Viewer selects an official version and checks the placing basis.

![The Results Manager configures the event and sees why a Team event cannot open yet.](../figma/event-config.png)

Figure 7. Event configuration (UC-01, IF-02). The deadline is required before the event can open.

![The Results Manager validates imported entries and records an approved substitution.](../figma/entry-list.png)

Figure 8. Entry list (UC-02, IF-03). Invalid rows remain excluded until the import passes validation.

![The Results Manager prepares qualification cards and records official byes.](../figma/scorecard-setup.png)

Figure 9. Scorecard setup (UC-03, IF-04). A bye advances one entry without a card or score.

![The Results Manager checks cards after point-in-time recovery.](../figma/recovery-check.png)

Figure 10. Recovery check (UC-03 alternative, IF-17). ARS compares restored state with last acknowledged device receipts; missing or uncertain cards are flagged for manual re-entry, never auto-overwritten.

![The Judge finalizes a match after verified set scores and a shoot-off.](../figma/match-result.png)

Figure 11. Match result (UC-07, IF-08). A finalized result records the winner and outcome; a forfeit is unavailable in ReadyToFinalize.

![The Judge proposes a correction with evidence and previews downstream impact.](../figma/correction.png)

Figure 12. Correction (UC-08, IF-09). Approval stores the reason and affected results for review.

![The Results Manager previews a new Final version with source checks and placing reasons.](../figma/publication.png)

Figure 13. Publication (UC-09, IF-10). Confirming the preview saves version 2 without replacing version 1.

Figures 2–6 are the original Figma screens. Figures 7–13 have editable SVG sources and PNG previews in `figma/`.
## Exceptions and permissions

Scenarios A–F link to the original Figma frames and appear on pages 7–12 of the [offline preview](../figma/Archery-Recorder-Preview.pdf). Scenario G uses the recovery mockup in this appendix.

| Scenario | What the user sees | Available action |
|---|---|---|
| [A. Card closed](https://www.figma.com/design/ArXyxVt0KNvtNfccux02TM/Archery-Recorder?node-id=1286391002-1646) (UC-04) | A withdrawal made Q-0127 Void while the Scorer was editing it. ARS kept the last saved values, not the pending edit. | Return to My scorecards. The closed card is read-only. |
| [B. Missing total](https://www.figma.com/design/ArXyxVt0KNvtNfccux02TM/Archery-Recorder?node-id=1286391002-1898) (UC-05) | The signed card has no written total. The electronic sum of 674 cannot replace it. | Return the card with a reason or put it on hold. Verify is disabled. |
| [C. Reconnecting](https://www.figma.com/design/ArXyxVt0KNvtNfccux02TM/Archery-Recorder?node-id=1286391002-2339) (UC-11) | The public board keeps the last saved scores and shows the time of the last update. | Wait for the full board to refresh when the connection returns. |
| [D. Lost reply](https://www.figma.com/design/ArXyxVt0KNvtNfccux02TM/Archery-Recorder?node-id=1286391002-2536) (UC-04) | The Scorer lost the connection after submitting. The server may already have accepted the card. | Reload. If already submitted, show the receipt. Resend at most once if still assigned, editable and at the original revision. If uncertain, keep the paper and do not retry. |
| [E. Withdrawal](https://www.figma.com/design/ArXyxVt0KNvtNfccux02TM/Archery-Recorder?node-id=1286391002-2878) (UC-06) | The Judge sees that withdrawal will void Q-0129 and remove the entry from live scores, rankings and team seeds. | Give a reason and confirm, or cancel without changing the entry. |
| [F. Official export](https://www.figma.com/design/ArXyxVt0KNvtNfccux02TM/Archery-Recorder?node-id=1286391002-3199) (UC-10) | The Results Manager and Viewer see the same official version. Only the manager sees the export controls. | The manager can download a PDF or CSV of the selected version. |
| G. Recovery check (UC-03) | ARS compares each restored card with the last device receipt. A missing card, conflicting revision or missing receipt requires review. | A1 checks signed evidence and records a decision, never a score. Once every card has a plan, A2 re-enters missing ends or A3 repeats the review or correction. Unresolved evidence keeps the round on hold. |

## Components

![Component variants and linked examples on light and dark backgrounds.](../figma/Components.png)

Figure 14. Buttons, score values, status badges, leaderboard rows and input fields.

## References

- Group 4, Archery Recorder: [Figma design file](https://www.figma.com/design/ArXyxVt0KNvtNfccux02TM/Archery-Recorder), [reusable components](https://www.figma.com/design/ArXyxVt0KNvtNfccux02TM/Archery-Recorder?node-id=1286391015-2) and [interactive prototype](https://www.figma.com/proto/ArXyxVt0KNvtNfccux02TM/Archery-Recorder?node-id=1286391002-4&scaling=min-zoom&content-scaling=fixed&page-id=1286391002%3A2&starting-point-node-id=1286391002%3A4).
