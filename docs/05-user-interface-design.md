# User interface design

## Screen flow

[Editable screen flow (draw.io)](../diagrams/design/screen-flow.drawio) · [Diagram preview](../diagrams/design/screen-flow.png) · [Figma prototype](https://www.figma.com/proto/ArXyxVt0KNvtNfccux02TM/Archery-Recorder?node-id=1286391002-4&scaling=min-zoom&content-scaling=fixed&page-id=1286391002%3A2&starting-point-node-id=1286391002%3A4)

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

## Exceptions and permissions

Each link opens the corresponding Figma frame. The [offline preview](../figma/Archery-Recorder-Preview.pdf) shows all six cases on pages 7–12.

| Scenario | What the user sees | Available action |
|---|---|---|
| [A. Card closed](https://www.figma.com/design/ArXyxVt0KNvtNfccux02TM/Archery-Recorder?node-id=1286391002-1646) (UC-04) | A withdrawal made Q-0127 Void while the Scorer was editing it. ARS kept the last saved values, not the pending edit. | Return to My scorecards. The closed card is read-only. |
| [B. Missing total](https://www.figma.com/design/ArXyxVt0KNvtNfccux02TM/Archery-Recorder?node-id=1286391002-1898) (UC-05) | The signed card has no written total. The electronic sum of 674 cannot replace it. | Return the card with a reason or put it on hold. Verify is disabled. |
| [C. Reconnecting](https://www.figma.com/design/ArXyxVt0KNvtNfccux02TM/Archery-Recorder?node-id=1286391002-2339) (UC-11) | The public board keeps the last saved scores and shows the time of the last update. | Wait for the full board to refresh when the connection returns. |
| [D. Lost reply](https://www.figma.com/design/ArXyxVt0KNvtNfccux02TM/Archery-Recorder?node-id=1286391002-2536) (UC-04) | The Scorer lost the connection after submitting. The server may already have accepted the card. | Reload the card and check its status before trying again. |
| [E. Withdrawal](https://www.figma.com/design/ArXyxVt0KNvtNfccux02TM/Archery-Recorder?node-id=1286391002-2878) (UC-06) | The Judge sees that withdrawal will void Q-0129 and remove the entry from live scores, rankings and team seeds. | Give a reason and confirm, or cancel without changing the entry. |
| [F. Official export](https://www.figma.com/design/ArXyxVt0KNvtNfccux02TM/Archery-Recorder?node-id=1286391002-3199) (UC-10) | The Results Manager and Viewer see the same official version. Only the manager sees the export controls. | The manager can download a PDF or CSV of the selected version. |

## Components

![Component variants and linked examples on light and dark backgrounds.](../figma/Components.png)

Figure 7. Buttons, score values, status badges, leaderboard rows and input fields.

## References

- Group 4, Archery Recorder: [Figma design file](https://www.figma.com/design/ArXyxVt0KNvtNfccux02TM/Archery-Recorder), [reusable components](https://www.figma.com/design/ArXyxVt0KNvtNfccux02TM/Archery-Recorder?node-id=1286391015-2) and [interactive prototype](https://www.figma.com/proto/ArXyxVt0KNvtNfccux02TM/Archery-Recorder?node-id=1286391002-4&scaling=min-zoom&content-scaling=fixed&page-id=1286391002%3A2&starting-point-node-id=1286391002%3A4).
