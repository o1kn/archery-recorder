"""Sequence diagrams for the ten Archery Recorder use cases."""
from pathlib import Path
import re
from diagram_lib import ACCENT, sequence

OUT = Path(__file__).resolve().parents[1] / "diagrams/analysis/sequence"

A1 = ("a1", "ResultsManager", "actor")
A2 = ("a2", "Scorer", "actor")
A3 = ("a3", "Judge", "actor")
EXPORT = ("writer", "ResultExportWriter", "output file boundary")

SEQ = {}

SEQ["UC-01"] = ("Configure Event", [
    A1, ("ui", "EventConfigUI", "user interaction"), ("co", "EventConfigCoordinator", "coordinator"),
    ("val", "RuleValidator", "business logic"), ("ev", "Event", "entity"), ("rd", "Round", "entity"),
], [
    ("m", "a1", "ui", "1: Add event request"),
    ("r", "ui", "a1", "2: Event form"),
    ("m", "a1", "ui", "3: Select tournament, division, gender and event type"),
    ("m", "a1", "ui", "4: Enter round kind, stage, distance, ends and arrows per end"),
    ("m", "ui", "co", "5: Save event and rounds"),
    ("m", "co", "val", "6: Check uniqueness and round format against Book 3"),
    ("frag", "alt", "valid configuration"),
    ("c", "co", "ev", "7: Open event in tournament"),
    ("frag", "loop", "each configured round"),
    ("c", "co", "rd", "8: Add round to event"),
    ("end",),
    ("r", "co", "ui", "9: Event saved"),
    ("else", "duplicate event or invalid format"),
    ("r", "co", "ui", "10: Show fields to fix; nothing saved"),
    ("end",),
])

SEQ["UC-02"] = ("Record Entries", [
    A1, ("ui", "EntryListUI", "user interaction"), ("file", "EntryFileReader", "input file boundary"),
    ("co", "EntryCoordinator", "coordinator"), ("val", "EntryValidator", "business logic"),
    ("ma", "MemberAssociation", "entity"), ("ath", "Athlete", "entity"), ("en", "Entry", "entity"),
    ("sc", "Scorecard", "entity"),
], [
    ("frag", "alt", "register entries"),
    ("m", "a1", "ui", "1: Select event and supply entry rows or file"),
    ("m", "ui", "co", "2: Check proposed entries"),
    ("frag", "opt", "file supplied"),
    ("m", "co", "file", "3: Parse entry file"),
    ("r", "file", "co", "4: Athlete numbers, names, genders and Member Associations"),
    ("end",),
    ("m", "co", "val", "5: Check eligibility, duplicate entries and team composition"),
    ("r", "co", "ui", "6: Valid rows and errors"),
    ("m", "a1", "ui", "7: Confirm valid entries"),
    ("m", "ui", "co", "8: Save confirmed rows"),
    ("m", "co", "ma", "9: Identify registering Member Association"),
    ("m", "co", "ath", "10: Find or register athlete by athlete number"),
    ("m", "co", "en", "11: Record individual, team or Mixed Team members"),
    ("else", "Substitution"),
    ("m", "a1", "ui", "12: Supply team, outgoing and incoming members and Team Manager's written notice time"),
    ("m", "ui", "co", "13: Request substitution"),
    ("m", "co", "sc", "14: Read Qualification Round participation and any issued team Match Play Round card"),
    ("m", "co", "val", "15: Check written notice, team composition, same Member Association and division, qualification participation and no match card"),
    ("frag", "alt", "eligible replacement before first team match card"),
    ("m", "co", "en", "16: Replace member and record written notice time"),
    ("else", "substitution not permitted"),
    ("r", "co", "ui", "17: Explain refusal; keep original team members"),
    ("end",),
    ("else", "withdraw existing entry"),
    ("m", "a1", "ui", "18: Identify entry and withdrawal reason"),
    ("m", "ui", "co", "19: Record withdrawal"),
    ("m", "co", "en", "20: Set Withdrawn and status note; retain existing cards"),
    ("end",),
])

SEQ["UC-03"] = ("Prepare Scorecards", [
    A1, ("ui", "ScorecardSetupUI", "user interaction"), ("co", "ScorecardSetupCoordinator", "coordinator"),
    ("val", "AssignmentValidator", "business logic"), ("rd", "Round", "entity"),
    ("mt", "Match", "entity"), ("sc", "Scorecard", "entity"),
], [
    ("m", "a1", "ui", "1: Select round"),
    ("m", "ui", "co", "2: Load round sheet"),
    ("m", "co", "rd", "3: Read round and scheduled matches"),
    ("r", "co", "ui", "4: Round sheet"),
    ("frag", "alt", "official bye"),
    ("m", "a1", "ui", "5: Identify entry advancing by bye"),
    ("m", "ui", "co", "6: Record bye"),
    ("m", "co", "mt", "7: Set status and outcome Bye; link advancing entry as winner without cards"),
    ("else", "qualification or two-entry match"),
    ("m", "a1", "ui", "8: Assign target butt, position, detail and scorer to each entry"),
    ("m", "ui", "co", "9: Issue numbered cards"),
    ("m", "co", "val", "10: Check entries, positions and concurrent scorer assignments"),
    ("frag", "alt", "valid assignments"),
    ("frag", "loop", "each qualification entry or each entry in the paired match"),
    ("c", "co", "sc", "11: Issue numbered scorecard for entry and round; link match if applicable and assign scorer"),
    ("end",),
    ("frag", "opt", "individual, team or Mixed Team match"),
    ("m", "co", "mt", "12: Mark match Ready with both assigned cards"),
    ("end",),
    ("r", "co", "ui", "13: Show numbers for matching paper scorecards"),
    ("else", "assignment conflict"),
    ("r", "co", "ui", "14: Identify conflicts; issue no cards"),
    ("end",),
    ("end",),
])

SEQ["UC-04"] = ("Enter Scorecard", [
    A2, ("ui", "ScoreEntryUI", "user interaction"), ("ctl", "ScorecardControl", "state dependent control"),
    ("sc", "Scorecard", "entity"), ("calc", "ScoreCalculator", "algorithm"),
], [
    ("m", "a2", "ui", "1: Select assigned card or type paper card number"),
    ("m", "ui", "ctl", "2: Open scorecard"),
    ("m", "ctl", "sc", "3: Read card assigned to signed-in scorer"),
    ("frag", "alt", "unknown or unassigned card"),
    ("r", "ctl", "ui", "4: No card details"),
    ("else", "assigned card"),
    ("frag", "opt", "returned card"),
    ("r", "ctl", "ui", "4.1: Show return reason and previous values"),
    ("end",),
    ("r", "ui", "a2", "4.2: Check entry and number against paper scorecard"),
    ("frag", "opt", "identity matches the paper card"),
    ("m", "a2", "ui", "5: Enter arrow values in descending order for each end; M for a miss"),
    ("frag", "opt", "arrow score lost under Art. 13.3"),
    ("m", "a2", "ui", "5.1: Keep arrow value and mark forfeited as initialled by the judge"),
    ("end",),
    ("m", "a2", "ui", "6: Record card pair, written total and number of 10s and Xs or 9s"),
    ("m", "ui", "calc", "7: Derive totals and counts; count forfeited arrow as M"),
    ("frag", "alt", "save for later"),
    ("m", "a2", "ui", "7.1: Save draft"),
    ("m", "ui", "ctl", "7.2: Save current values"),
    ("m", "ctl", "sc", "7.3: Retain draft values and forfeited flags"),
    ("else", "prepare to submit"),
    ("m", "a2", "ui", "8: Confirm athlete and scorer signatures"),
    ("m", "ui", "ctl", "9: Submit scorecard"),
    ("m", "ctl", "calc", "10: Validate played ends, arrow values and counts"),
    ("frag", "alt", "assigned editable card, complete arrows and both signatures"),
    ("m", "ctl", "sc", "11: Save signed values, forfeited flags and written figures; set Submitted"),
    ("r", "ctl", "ui", "12: Confirm submission"),
    ("else", "invalid values, missing signature or card no longer editable"),
    ("r", "ctl", "ui", "13: Reject submission and identify errors"),
    ("end",), ("end",), ("end",), ("end",),
])

SEQ["UC-05"] = ("Verify Scorecard", [
    A3, ("ui", "VerificationUI", "user interaction"), ("ctl", "ScorecardControl", "state dependent control"),
    ("auth", "AuthorizationPolicy", "business logic"), ("calc", "ScoreCalculator", "algorithm"),
    ("sc", "Scorecard", "entity"),
], [
    ("m", "a3", "ui", "1: Select submitted scorecard"),
    ("m", "ui", "ctl", "2: Open card for verification"),
    ("m", "ctl", "auth", "3: Check judge authorization and independence from scorer"),
    ("frag", "alt", "not authorized"),
    ("r", "ctl", "ui", "4: Verification denied"),
    ("else", "authorized judge"),
    ("m", "ctl", "sc", "5: Read submitted values, written figures and signatures"),
    ("r", "ui", "a3", "9.1: Compare both signed scorecards"),
    ("frag", "opt", "submitted arrow value needs changing"),
    ("m", "a3", "ui", "9.2: Re-enter final arrow value as decided"),
    ("m", "ui", "ctl", "9.3: Apply re-entered value before verification"),
    ("m", "ctl", "sc", "9.4: Save re-entered value; retain Submitted"),
    ("end",),
    ("m", "ui", "ctl", "10: Reconcile reviewed records"),
    ("frag", "alt", "electronic and paper scorecard"),
    ("m", "ctl", "calc", "10.1: Use paper arrow values and apply written-total rule (F-05)"),
    ("else", "two paper scorecards"),
    ("m", "ctl", "calc", "10.2: Take lower disputed arrow values; cap total at lower written total (F-06)"),
    ("end",),
    ("r", "ctl", "ui", "10.3: Reconciled totals and missing written figures"),
    ("frag", "alt", "complete signed evidence including written total"),
    ("m", "a3", "ui", "11: Verify reviewed values"),
    ("m", "ui", "ctl", "12: Verify reviewed scorecard"),
    ("m", "ctl", "sc", "13: Set Verified and link verifying judge"),
    ("else", "return for scorer action"),
    ("m", "a3", "ui", "14: Supply return reason"),
    ("m", "ui", "ctl", "15: Return scorecard"),
    ("m", "ctl", "sc", "16: Set Returned; notify scorer of reason"),
    ("else", "insufficient evidence"),
    ("m", "a3", "ui", "17: Hold for review"),
    ("m", "ui", "ctl", "18: Hold scorecard"),
    ("m", "ctl", "sc", "19: Set OnHold"),
    ("frag", "opt", "assigned judge later releases held card"),
    ("m", "a3", "ui", "20: Release held card"),
    ("m", "ui", "ctl", "21: Release for verification"),
    ("m", "ctl", "sc", "22: Restore Submitted"),
    ("end",), ("end",), ("end",),
])

SEQ["UC-06"] = ("Finalize Qualification Ranking", [
    A3, ("ui", "RankingUI", "user interaction"), ("ctl", "RankingControl", "state dependent control"),
    ("en", "Entry", "entity"), ("sc", "Scorecard", "entity"), ("end", "End", "entity"),
    ("rank", "RankingCalculator", "algorithm"), ("seed", "SeedCalculator", "algorithm"),
    ("rt", "Ranking", "entity"), ("row", "RankingEntry", "entity"),
], [
    ("m", "a3", "ui", "1: Select Qualification Round"),
    ("frag", "opt", "withdrawal or disqualification"),
    ("m", "a3", "ui", "2: Supply entry status and reason"),
    ("m", "ui", "ctl", "3: Record status"),
    ("m", "ctl", "en", "4: Set Withdrawn or Disqualified with status note"),
    ("end",),
    ("m", "ui", "ctl", "5: Compute qualification ranking"),
    ("m", "ctl", "en", "6: Read entry status and team members"),
    ("m", "ctl", "sc", "7: Read verified qualification scorecards"),
    ("frag", "alt", "required card missing or unverified"),
    ("r", "ctl", "ui", "8: Identify missing evidence; computation blocked"),
    ("else", "required evidence complete"),
    ("m", "ctl", "rank", "9: Rank eligible entries and flag equal totals at advancement boundaries (F-07 to F-09)"),
    ("m", "ctl", "seed", "10: Compute team and Mixed Team seeds from eligible members (F-10)"),
    ("m", "ctl", "rt", "11: Save Provisional Qualification ranking"),
    ("m", "ctl", "row", "12: Link placed entries and counted cards; list Withdrawn, Disqualified and ShortTeam without rank"),
    ("r", "ctl", "ui", "13: List pending boundary ties"),
    ("frag", "loop", "boundary shoot-off evidence available"),
    ("m", "a3", "ui", "14: Enter shoot-off result"),
    ("m", "ui", "ctl", "15: Submit shoot-off arrows and order closest to the centre"),
    ("m", "ctl", "end", "16: Record shoot-off end on each affected card"),
    ("m", "ctl", "rank", "17: Resolve tied positions using shoot-off evidence"),
    ("m", "ctl", "row", "18: Update affected positions"),
    ("end",),
    ("m", "a3", "ui", "19: Confirm qualification ranking"),
    ("m", "ui", "ctl", "20: Finalize reviewed ranking"),
    ("frag", "alt", "all boundary ties resolved"),
    ("m", "ctl", "rt", "21: Set qualification ranking Official"),
    ("else", "boundary tie unresolved"),
    ("r", "ctl", "ui", "22: Keep ranking Provisional"),
    ("end",), ("end",),
])

SEQ["UC-07"] = ("Finalize Match Result", [
    A3, ("ui", "MatchResultUI", "user interaction"), ("ctl", "MatchControl", "state dependent control"),
    ("sc", "Scorecard", "entity"), ("pol", "MatchScoringPolicy", "algorithm"),
    ("end", "End", "entity"), ("arrow", "Arrow", "entity"), ("mt", "Match", "entity"),
], [
    ("m", "a3", "ui", "1: Select match"),
    ("m", "ui", "ctl", "2: Open match"),
    ("m", "ctl", "mt", "3: Read competing entries and match status"),
    ("frag", "alt", "bye"),
    ("m", "ctl", "mt", "4: Read outcome Bye and advancing entry; no scores required"),
    ("else", "forfeited match"),
    ("m", "a3", "ui", "5: Confirm forfeit and winning entry"),
    ("m", "ui", "ctl", "6: Finalize without scores"),
    ("m", "ctl", "mt", "7: Record outcome Forfeit, link winner and set Finalized"),
    ("else", "scored match"),
    ("m", "ctl", "sc", "8: Read both match scorecards"),
    ("frag", "alt", "both cards verified"),
    ("m", "ctl", "pol", "9: Compare set points or cumulative totals for the division and event type (F-11, F-12)"),
    ("r", "pol", "ctl", "10: Winning entry or tie"),
    ("frag", "loop", "match remains tied"),
    ("m", "a3", "ui", "11: Enter shoot-off arrow values and order closest to the centre"),
    ("m", "ui", "ctl", "12: Submit shoot-off evidence"),
    ("m", "ctl", "end", "13: Add end of kind ShootOff to each scorecard"),
    ("m", "ctl", "arrow", "14: Record shoot-off arrow values and closestRank"),
    ("m", "ctl", "pol", "15: Compare shoot-off totals then closest arrows; repeat if unresolved (F-13)"),
    ("end",),
    ("r", "ctl", "ui", "16: Show winning entry and basis"),
    ("m", "a3", "ui", "17: Confirm winner"),
    ("m", "ui", "ctl", "18: Finalize reviewed match"),
    ("m", "ctl", "mt", "19: Record outcome Score or ShootOff, link winner and set Finalized"),
    ("else", "card missing or not verified"),
    ("r", "ctl", "ui", "20: Block score-based finalization"),
    ("end",), ("end",),
])

SEQ["UC-08"] = ("Correct Verified Score", [
    A3, ("ui", "CorrectionUI", "user interaction"), ("co", "CorrectionCoordinator", "coordinator"),
    ("imp", "ImpactAnalyzer", "algorithm"), ("arrow", "Arrow", "entity"), ("corr", "Correction", "entity"),
    ("rctl", "RankingControl", "state dependent control"), ("mctl", "MatchControl", "state dependent control"),
], [
    ("m", "a3", "ui", "1: Select verified scorecard and identify arrows, new values and reason"),
    ("m", "ui", "co", "2: Preview correction"),
    ("m", "co", "arrow", "3: Read current arrow values"),
    ("m", "co", "imp", "4: Compare ranks and seeds across all eligible members; identify affected rankings and finalized matches"),
    ("r", "imp", "co", "5: Preview of old and new values, affected entries, versions and matches"),
    ("r", "co", "ui", "6: Display impact before any change"),
    ("frag", "alt", "judge approves reviewed correction"),
    ("m", "a3", "ui", "7: Approve correction"),
    ("m", "ui", "co", "8: Apply reviewed changes"),
    ("frag", "loop", "each changed arrow"),
    ("c", "co", "corr", "9: Record old and new values, reason, time, arrow and approving judge"),
    ("m", "co", "arrow", "10: Apply approved value"),
    ("end",),
    ("frag", "loop", "each affected Official ranking"),
    ("m", "co", "rctl", "11: Open next Provisional version; retain previous published version"),
    ("end",),
    ("frag", "loop", "each affected finalized match"),
    ("m", "co", "mctl", "12: Flag match for review; official match result stands"),
    ("end",),
    ("else", "judge cancels"),
    ("m", "a3", "ui", "13: Discard preview without changing scores or results"),
    ("end",),
])

SEQ["UC-09"] = ("Publish Official Results", [
    A1, ("ui", "PublicationUI", "user interaction"), ("co", "PublicationCoordinator", "coordinator"),
    ("rt", "Ranking", "entity"), ("mt", "Match", "entity"),
    ("final", "FinalRankingCalculator", "algorithm"), EXPORT,
], [
    ("m", "a1", "ui", "1: Select event and Qualification or Final results"),
    ("m", "ui", "co", "2: Prepare official results"),
    ("m", "co", "rt", "3: Read Official qualification ranking and publication history"),
    ("frag", "opt", "Final ranking requested"),
    ("m", "co", "mt", "4: Read finalized matches, verified scores and recorded byes"),
    ("end",),
    ("frag", "alt", "required ranking or match results incomplete"),
    ("r", "co", "ui", "5: List blockers; no publication"),
    ("else", "all required results official"),
    ("frag", "opt", "Final ranking requested"),
    ("m", "co", "final", "6: Compile medal places, round lost and one-arrow averages, then qualification places (F-14)"),
    ("r", "final", "co", "7: Final positions; disqualified entries have no rank"),
    ("end",),
    ("r", "co", "ui", "8: Show ranking and version for approval"),
    ("frag", "alt", "Results Manager confirms"),
    ("m", "a1", "ui", "9: Publish reviewed ranking"),
    ("m", "ui", "co", "10: Publish approved version"),
    ("m", "co", "writer", "11: Render PDF from approved ranking snapshot"),
    ("frag", "alt", "export succeeds and approved inputs are still current"),
    ("m", "co", "rt", "12: Save Official ranking with publishedAt; use next version for corrected results"),
    ("r", "co", "ui", "13: Published version and download"),
    ("else", "export failed or basis changed"),
    ("r", "co", "ui", "14: No new publication; previous version remains available"),
    ("end",),
    ("else", "Results Manager cancels"),
    ("m", "a1", "ui", "15: Discard preview"),
    ("end",), ("end",),
])

SEQ["UC-10"] = ("Look Up Published Results", [
    A1, ("ui", "LookupUI", "user interaction"), ("co", "LookupCoordinator", "coordinator"),
    ("rt", "Ranking", "entity"), EXPORT,
], [
    ("m", "a1", "ui", "1: Search by event, round or entry"),
    ("m", "ui", "co", "2: Find published rankings"),
    ("m", "co", "rt", "3: Read matching Official versions with publishedAt"),
    ("frag", "alt", "no published version matches"),
    ("r", "co", "ui", "4: No matching published result"),
    ("else", "published versions available"),
    ("r", "co", "ui", "5: Matching versions and publication times"),
    ("m", "a1", "ui", "6: Select ranking version"),
    ("m", "ui", "co", "7: Request ranking detail"),
    ("m", "co", "rt", "8: Read selected published snapshot, including status-only entries"),
    ("r", "co", "ui", "9: Display recorded ranking without recalculation"),
    ("frag", "opt", "download requested"),
    ("m", "a1", "ui", "10: Choose PDF or CSV"),
    ("m", "ui", "co", "11: Request export of selected version"),
    ("m", "co", "writer", "12: Write PDF or CSV from selected snapshot"),
    ("r", "co", "ui", "13: Download file labelled with version and publication time"),
    ("end",), ("end",),
])


SLUG = {uc: title.lower().replace(" ", "-") for uc, (title, _, _) in SEQ.items()}


# Keep scenario join keys separate from the execution numbers printed on both views.
STEP = {}
for uc, (_, _, rows) in SEQ.items():
    keys = STEP[uc] = {}
    for i, (kind, *args) in enumerate(rows):
        if kind in ('m', 'r', 'a', 'c'):
            src, dst, message = args
            key, body = message.split(': ', 1)
            if key in keys:
                raise ValueError(f'{uc}: duplicate step {key}')
            keys[key] = number = str(len(keys) + 1)
            args = [src, dst, f'{number}: {body}']
        if kind in ('m', 'r', 'a', 'c', 'frag', 'else'):
            # The old scenario branch keys are not UML message numbers or SRS step IDs.
            args[-1] = re.sub(r'(?<![\w-])\d+[a-z](?:/\d*[a-z])?: ', '', args[-1])
            rows[i] = (kind, *args)


# Each start key names the first message in a referenced interaction.
PHASES = {
    'UC-04': (('1', 'Identify card'), ('5', 'Draft the scorecard'),
              ('8', 'Check signatures and submit')),
    'UC-05': (('1', 'Open card'), ('9.1', 'Review signed evidence'),
              ('11', 'Record disposition')),
}


def phases(uc):
    starts = [(int(STEP[uc][key]), title) for key, title in PHASES[uc]]
    for i, (first, title) in enumerate(starts):
        last = starts[i + 1][0] - 1 if i + 1 < len(starts) else len(STEP[uc])
        yield title, first, last


def excerpt(rows, first, last):
    """Keep only the operands that enclose messages on this detail page."""
    output, stack = [], []
    for kind, *args in rows:
        if kind == 'frag':
            stack.append((args[0], [(args[1], [])]))
        elif kind == 'else':
            stack[-1][1].append((args[0], []))
        elif kind == 'end':
            op, operands = stack.pop()
            operands = [(g, body) for g, body in operands if body]
            target = stack[-1][1][-1][1] if stack else output
            for i, (guard, body) in enumerate(operands):
                target.append(('else', guard) if i else
                              ('frag', 'opt' if op == 'alt' and len(operands) == 1 else op, guard))
                target.extend(body)
            if operands:
                target.append(('end',))
        elif first <= int(args[-1].partition(':')[0]) <= last:
            (stack[-1][1][-1][1] if stack else output).append((kind, *args))
    return output


def sequence_pages(uc, title, parts, rows):
    if uc not in PHASES:
        return [sequence(f'{uc} {title}: sequence diagram', parts, rows)]
    sections = list(phases(uc))
    # Interaction uses are opaque UML frames, not guards or message exchanges.
    overview = sequence(f'{uc} {title}: interaction overview', parts, [])
    conditions = {
        'UC-04': ('', 'If the assigned identity matches the paper', 'If preparing to submit'),
        'UC-05': ('', 'If the judge is authorized', 'After evidence review'),
    }[uc]
    for i, ((name, _, _), condition) in enumerate(zip(sections, conditions)):
        x, y, w = 22, 144 + i * 102, overview.width - 100
        if condition:
            overview.vertex(condition, x + 8, y - 27, w - 16, 24,
                            'labelBackgroundColor=#ffffff;fontSize=12;fontStyle=2;', kind='text')
        overview.vertex('ref', x, y, w, 64,
                        f'shape=umlFrame;width=48;height=20;fillColor=#ffffff;strokeColor={ACCENT};',
                        kind='frame')
        overview.vertex(f'<b>{name}</b> · page {i+2}', x + 56, y + 18, w - 112, 28,
                        'labelBackgroundColor=#ffffff;align=center;fontSize=15;', kind='text')
    overview.height = 465
    for item in overview.items:
        if item['kind'] == 'lifeline':
            item['h'] = overview.height - item['y'] - 18
    return [overview] + [
        sequence(f'{uc} {name} · messages {first}–{last}', parts, excerpt(rows, first, last))
        for name, first, last in sections
    ]


def build():
    return [(OUT / f"{uc}-{SLUG[uc]}", sequence_pages(uc, name, parts, rows))
            for uc, (name, parts, rows) in SEQ.items()]


if __name__ == "__main__":
    for f in build():
        print(f)
