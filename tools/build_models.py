"""Analysis control classes, external boundaries and state machines."""
from pathlib import Path
from diagram_lib import Page, ports, state, initial, final, trans, ASSOC, FONT, INK, ACCENT

OUT = Path(__file__).resolve().parents[1] / "diagrams/analysis"
TITLE = f"text;html=1;fontSize=15;fontStyle=1;align=left;verticalAlign=middle;fontColor={INK};{FONT}"
NOTE = (f"shape=note;whiteSpace=wrap;html=1;size=10;fontSize=10;align=left;verticalAlign=top;spacingLeft=6;"
        f"spacingTop=2;fillColor=#fff8e6;strokeColor=#b08a3e;{FONT}")


# ------------------------------------------------------------------ state machines

ABOVE = "verticalAlign=bottom;"
BELOW = "verticalAlign=top;"


def sm_scorecard():
    p = Page("ScorecardControl statechart", 1180, 900)
    p.vertex("Scorecard: statechart of «state dependent control» ScorecardControl (UC-03 to UC-08)",
             20, 6, 1100, 26, TITLE, kind='title')
    # Composite first so its fill stays behind the substates drawn over it.
    p.vertex("", 40, 96, 1100, 464, "arcSize=3;verticalAlign=top;align=left;spacingLeft=12;spacingTop=6;fillColor=#fbfdfc;",
             cid="un", kind='state',
             meta={'name': "Unverified", 'body': "reassign [Results Manager; new user holds the Scorer role; "
                                                 "revision current] / change the assigned Scorer; keep the recorded enterer"})
    p.edge("", "endArrow=none;", sp=(40, 150), tp=(1140, 150), kind='line')
    initial(p, "i", 100, 48)
    initial(p, "i2", 174, 160)
    state(p, "ne", "NotEntered", 100, 205, body="numbered card; no values")
    state(p, "dr", "Draft", 480, 165, body="values saved, not submitted")
    state(p, "su", "Submitted", 470, 395, w=190, h=70, body="awaiting judge review")
    state(p, "re", "Returned", 900, 395, w=190, h=70, body="show reason to scorer")
    state(p, "oh", "OnHold", 60, 395, w=190, h=70, body="not usable for results")
    state(p, "vo", "Void", 62, 720, w=220, h=70, body="reason and evidence retained<br>no further action or score")
    state(p, "ve", "Verified", 470, 720, w=190, h=70, body="entry / lock card<br>retain verified evidence")
    trans(p, "i", "un", "/ create card (UC-03)", style_extra=ports(.5, 1, 71 / 1100, 0) + "align=left;spacingLeft=40;")
    trans(p, "i2", "ne", "")
    trans(p, "ne", "dr", "saveDraft<br>[assigned scorer]")
    trans(p, "dr", "dr", "saveDraft<br>[assigned scorer]", points=[(750, 179.5), (750, 208.5)],
          style_extra=ports(1, 0.25, 1, 0.75) + "align=left;spacingLeft=8;")
    submit = "submit [assigned scorer;<br>signed; played ends complete]<br>/ compute totals; record enterer"
    trans(p, "ne", "su", submit, style_extra=ports(0.7, 1, 0.1, 0))
    trans(p, "dr", "su", submit, style_extra=ports(0.5, 1, 0.75, 0))
    trans(p, "su", "re", "returnCard<br>[judge]<br>/ store reason",
          style_extra=ports(1, 0.2, 0, 0.2) + ABOVE)
    trans(p, "re", "re", "saveDraft [assigned scorer]<br>/ retain return reason", points=[(924.7, 335), (1059.6, 335)],
          style_extra=ports(0.13, 0, 0.84, 0) + ABOVE)
    trans(p, "re", "su", submit, style_extra=ports(0, 0.8, 1, 0.8) + BELOW)
    trans(p, "su", "oh", "hold [judge]<br>/ store reason", style_extra=ports(0, 0.2, 1, 0.2) + ABOVE)
    trans(p, "oh", "su", "release<br>[judge]", style_extra=ports(1, 0.8, 0, 0.8) + BELOW)
    trans(p, "su", "su", "enterDecidedValue<br>[independent judge]<br>/ recompute totals",
          points=[(479.5, 500), (527, 500)], style_extra=ports(0.05, 1, 0.3, 1) + BELOW)
    trans(p, "un", "vo", "voidCard [Judge confirms withdrawal<br>or disqualification in UC-06, or<br>match forfeit in UC-07]<br>/ record reason; remove from worklists",
          style_extra=ports(.12, 1, .5, 0))
    trans(p, "su", "ve", "verify [judge ≠ enterer;<br>paper evidence reconciled]<br>/ record verifier and time",
          style_extra=ports(0.7, 1, 0.7, 0))
    trans(p, "ve", "ve", "correct<br>[judge approves UC-08]<br>/ record Correction;<br>review affected results",
          points=[(517.5, 830), (612.5, 830)], style_extra=ports(0.25, 1, 0.75, 1) + BELOW)
    p.vertex("UC-06 closes only the inactive entry’s unverified qualification cards. UC-07 closes either or both unverified cards of the forfeited match. "
             "Verified cards keep their evidence. Void cards never appear on the live board.<br><br>"
             "A forfeited arrow counts as M (F-02). Neither this penalty nor absence at a shoot-off (F-13) voids the card. "
             "For verification use F-05 or F-06.",
             755, 596, 390, 182, NOTE, kind='note')
    return p


def sm_match():
    p = Page("MatchControl statechart", 1400, 635)
    p.vertex("MatchControl · Match Play Round (UC-03, UC-07, UC-08)", 20, 6, 1300, 28, TITLE, kind='title')
    initial(p, "i", 22, 140)
    state(p, "pa", "Paired", 70, 122, w=150, body="supplied pairing recorded")
    state(p, "rd", "Ready", 445, 122, w=180, body="two entries; cards prepared")
    state(p, "by", "Bye", 55, 300, w=180, body="one entry advances; no cards")
    state(p, "sc", "Scoring", 790, 122, w=195, body="cards being entered or verified")
    state(p, "rf", "ReadyToFinalize", 775, 365, w=225, h=80, body="compare verified scores")
    state(p, "fi", "Finalized", 1132, 365, w=200, h=80, body="winner and outcome recorded")
    forfeit = "recordForfeit [winner is a contestant]<br>/ void unverified cards;<br>set winner and Forfeit"
    trans(p, "i", "pa", "")
    trans(p, "pa", "rd", "markReady [two entries;<br>both cards issued]", style_extra=ABOVE)
    trans(p, "pa", "by", "recordBye [committee bye notice]<br>/ set winner and outcome Bye", style_extra=ports(.5, 1, .5, 0))
    trans(p, "rd", "sc", "cardSubmitted", style_extra=ABOVE)
    # Each forfeit enters Finalized through its own side, clear of the scored path.
    trans(p, "rd", "fi", forfeit, points=[(535, 88), (1355, 88), (1355, 385)],
          style_extra=ports(.5, 0, 1, .25) + ABOVE)
    trans(p, "sc", "rf", "cardVerified [both cards Verified]", style_extra=ports(.5, 1, .5, 0))
    trans(p, "sc", "fi", forfeit, points=[(1232, 151)], style_extra=ports(1, .5, .5, 0) + ABOVE)
    trans(p, "rf", "rf", "recordTieEnds [tied]<br>/ compare F-13; repeat tied sides",
          points=[(820, 527), (955, 527)], style_extra=ports(.2, 1, .8, 1) + BELOW)
    trans(p, "rf", "fi", "finalize [winner known]<br>/ set outcome and winner", style_extra=ABOVE)
    # A finalized match may carry a review_required flag; that is an attribute update,
    # not a new lifecycle transition.
    final(p, "fb", 132, 400)
    final(p, "ff", 1219, 505)
    trans(p, "by", "fb", "", style_extra=ports(.5, 1, .5, 0))
    trans(p, "fi", "ff", "", style_extra=ports(.5, 1, .5, 0))
    p.vertex("A confirmed match forfeit goes directly from Ready or Scoring to Finalized: outstanding cards are voided and the winner and Forfeit outcome are committed together. "
             "For a scored match, F-11/F-12 decide the outcome. F-13 resolves ties, including absence at the announcement. "
             "That absence does not void either card.",
             20, 508, 360, 110, NOTE, kind='note')
    p.vertex("Bye: a match with one entry because the bracket (8, 16, 32…) has more slots than entries. "
             "The committee assigns byes to the highest Qualification ranks and supplies the bye notice. "
             "The entry advances without cards or scores. Bye then ends.",
             395, 508, 375, 110, NOTE, kind='note')
    return p


def sm_ranking():
    p = Page("RankingControl statechart", 1460, 640)
    p.vertex("RankingControl · Qualification versions (UC-06, UC-08, UC-09)", 20, 6, 1400, 28, TITLE, kind='title')
    initial(p, "i", 24, 275)
    state(p, "op", "Open", 80, 250, w=210, h=72, body="no version computed")
    state(p, "pr", "Provisional", 540, 250, w=360, h=72, body="review rows and seeds")
    state(p, "of", "Official", 1130, 250, w=240, h=72, body="judge confirmed; cutoff may be pending")

    def loop(sid, x, w, a, b, depth, label, top):
        """Self-transition leaving and re-entering one side; its label sits outside the loop."""
        y = 250 + (0 if top else 72) + (-depth if top else depth)
        trans(p, sid, sid, label, points=[(x + a * w, y), (x + b * w, y)],
              style_extra=ports(a, 0 if top else 1, b, 0 if top else 1) + (ABOVE if top else BELOW))

    status = "recordStatus [entry active; reason given]<br>/ set entry status; void the entry’s<br>unverified qualification cards"
    trans(p, "i", "op", "")
    loop("op", 80, 210, .2, .8, 60, status, True)
    loop("op", 80, 210, .2, .8, 58, "compute [required card missing<br>or unverified] / report missing evidence", False)
    trans(p, "op", "pr", "compute [inputs ready]<br>/ apply statuses; rank and seed", style_extra=ABOVE)
    loop("pr", 540, 360, .08, .36, 60, status, True)
    loop("pr", 540, 360, .64, .92, 60, "compute [inputs ready]<br>/ replace Provisional version", True)
    loop("pr", 540, 360, .15, .45, 58, "finalize [inputs changed]<br>/ report recomputation required", False)
    trans(p, "pr", "of", "finalize [judge; inputs current]", style_extra=ABOVE)
    loop("of", 1130, 240, .175, .825, 100, "recordCutoff [unpublished;<br>not cutoffResolved] / apply F-13 order;<br>keep Qualification scores unchanged", True)
    loop("of", 1130, 240, .55, .9, 68, "publish [unpublished; cutoffResolved;<br>inputs current] / set publishedAt;<br>freeze snapshot and PDF", False)
    trans(p, "of", "pr", "nextVersion (UC-08)<br>/ create next Provisional version;<br>leave published version immutable",
          points=[(1158.8, 470), (864, 470)], style_extra=ports(.12, 1, .9, 1) + BELOW)
    p.vertex("Open is a control state. Before Qualification becomes Official, withdrawal or disqualification voids the entry’s unverified qualification cards. Recompute if inputs change. Publication requires the latest Official version and a resolved cutoff.",
             24, 545, 674, 72, NOTE, kind='note')
    p.vertex("Final has no Provisional state. UC-09 compiles the preview in memory from cutoff-resolved Official Qualification, finalized contested matches and recorded byes. Approval rechecks sources under the event lock and saves Official Final with publishedAt atomically.",
             735, 545, 701, 72, NOTE, kind='note')
    return p




def control_tree():
    """COMET classification tree: control and application-logic classes taken from the interactions."""
    from build_sequences import SEQ
    tree = [("control", ["coordinator", "state dependent control"]),
            ("application logic", ["business logic", "algorithm"])]
    members = {}
    for uc, (_, parts, _) in sorted(SEQ.items()):
        for _, name, stereo in parts:
            members.setdefault(stereo, {}).setdefault(name, []).append(uc)
    col, w, gap = 270, 250, 10

    def leaf_h(ucs):
        # Name line plus the UC list wrapped at about 30 characters (12 px font in a 210 px box).
        return 16 + 16 * (1 + -(-len(', '.join(ucs)) // 30))

    tallest = max(sum(leaf_h(u) + gap for u in members[c].values()) for _, cats in tree for c in cats)
    p = Page("Control class hierarchy", 4 * col + 20, 330 + tallest)
    p.vertex("Classification of control and application-logic classes", 20, 6, 4 * col - 20, 30, TITLE, kind='title')
    line = "endArrow=none;edgeStyle=orthogonalEdgeStyle;rounded=0;"
    head = "fontStyle=1;fillColor=#dcebe5;strokeColor=#9eb4ab;"
    p.vertex("<b>Control and application-logic classes</b>", 2 * col - 140 + 10, 50, 280, 50, head, cid="root", kind="shape")
    i = 0
    for top, cats in tree:
        tx = i * col + 20 + col - w // 2
        p.vertex(f"«{top}»", tx, 140, w, 40, head, cid=top, kind="shape")
        p.edge("", line + "exitX=0.5;exitY=1;entryX=0.5;entryY=0;", source="root", target=top, kind="line")
        for cat in cats:
            x = i * col + 20
            p.vertex(f"«{cat}»", x, 225, w, 40, head, cid=cat, kind="shape")
            p.edge("", line, source=top, target=cat, kind="line")
            y = 290
            for name, ucs in sorted(members[cat].items()):
                h = leaf_h(ucs)
                cid = f"{cat}-{name}"
                p.vertex(f"<b>{name}</b><br>{', '.join(ucs)}", x + 40, y, w - 40, h, "fontSize=12;",
                         cid=cid, kind="class", meta=dict(name=name, stereotype=cat, body=', '.join(ucs)))
                p.edge("", line + "exitX=0.08;exitY=1;entryX=0;entryY=0.5;", source=cat, target=cid,
                       points=[(x + 20, y + h / 2)], kind="line")
                y += h + gap
            i += 1
    return p


def class_context():
    p = Page("Context: external and boundary classes", 1030, 1030)
    p.vertex("External and boundary classes", 20, 6, 990, 26, TITLE, kind='title')
    system = (f"rounded=0;html=1;align=center;verticalAlign=top;spacingTop=10;fontSize=15;"
              f"fillColor=#f7faf8;strokeColor={ACCENT};strokeWidth=2;{FONT}")
    box = f"rounded=0;html=1;whiteSpace=wrap;fontSize=11;fillColor=#ffffff;strokeColor={INK};{FONT}"
    p.vertex("«software system»<br><b>Archery Recorder</b>", 308, 48, 710, 950, system, kind='boundary', meta={'name':'Archery Recorder'})
    p.vertex("USER INTERACTION", 335, 100, 260, 26, TITLE, kind='text')
    p.vertex("FILE BOUNDARIES", 715, 100, 285, 26, TITLE, kind='text')

    def class_box(cid, stereo, name, x, y, w, h):
        p.vertex(f"«{stereo}»<br><b>{name}</b>", x, y, w, h, box, cid=cid, kind='class', meta=dict(name=name, stereotype=stereo))

    # One column of views; a shared view sits between the groups of the actors that use it.
    views = {name: (y, 42) for name, y in [
        ("ScoreboardUI", 144), ("LookupUI", 198), ("EventConfigUI", 276), ("EntryListUI", 330),
        ("ScorecardSetupUI", 384), ("RecoveryCheckUI", 438), ("PublicationUI", 492),
        ("ScoreEntryUI", 660), ("VerificationUI", 740), ("RankingUI", 794), ("MatchResultUI", 848),
        ("CorrectionUI", 902)]}
    views["LoginUI"] = (570, 60)
    for name, (y, h) in views.items():
        class_box(name, "user interaction", name, 340, y, 210, h)
    actor_x, view_x = 90, 340

    def link(role, ay, trunk, view, fy, src_mult="1", side=None):
        """Orthogonal association: actor stub, the actor's own vertical trunk, then a branch into the view."""
        y, h = views[view]
        uy = y + fy * h
        route = [(actor_x, ay), (trunk, ay), (trunk, uy), (view_x, uy)] if side is None else \
            [(actor_x, ay), (trunk, ay), *side, (view_x + 210, uy)]
        lengths = [abs(bx - axx) + abs(by - ayy) for (axx, ayy), (bx, by) in zip(route, route[1:])]
        total = sum(lengths)
        # Source multiplicity just past the trunk on this association's own branch; target one before the view.
        own = sum(lengths[:2]) + (14 if side is None else 30)
        p.edge("", ASSOC + "endArrow=open;endFill=0;" + ports(1, .5, 1 if side else 0, fy), source=role, target=view,
               points=route[1:-1], labels=((src_mult, 2 * own / total - 1), ("0..*", 1 - (50 if side else 32) / total)),
               kind='association', meta=dict(src_mult=src_mult, dst_mult="0..*", navigable=True))

    for role, client, ay in [("Viewer", "ViewerClient", 188), ("ResultsManager", "ResultsManagerClient", 400),
                             ("Scorer", "ScorerClient", 643), ("Judge", "JudgeClient", 842)]:
        p.vertex(f"«external user»<br><b>{role}</b><br>«client» {client}", actor_x - 30, ay - 28, 30, 56,
                 cid=role, kind='actor', meta=dict(name=role, stereotype='external user'))
    # Within a signed-in session, each open view has a single user.
    link("Viewer", 188, 190, "ScoreboardUI", .5)
    link("Viewer", 188, 190, "LookupUI", .3, "0..1")
    link("ResultsManager", 400, 210, "LookupUI", .7, "0..1")
    for view in ["EventConfigUI", "EntryListUI", "ScorecardSetupUI", "RecoveryCheckUI", "PublicationUI"]:
        link("ResultsManager", 400, 210, view, .5)
    link("ResultsManager", 400, 210, "LoginUI", .25)
    link("Scorer", 643, 230, "LoginUI", .6)
    link("Scorer", 643, 230, "ScoreEntryUI", .5)
    for view in ["VerificationUI", "RankingUI", "MatchResultUI", "CorrectionUI"]:
        link("Judge", 842, 250, view, .5)
    # The Judge reaches LoginUI round the end of the column, so no association crosses another.
    link("Judge", 842, 250, "LoginUI", .5, side=[(250, 966), (600, 966), (600, 600)])
    p.vertex("Results Manager, Scorer and Judge sign in. Viewers (athletes, Team Managers, spectators) read without an account; "
             "a venue screen is a browser showing ScoreboardUI. Each LookupUI view has one user: a Results Manager or a Viewer. "
             "RecoveryCheckUI is the UC-03 alternative after restore; it compares restored cards with acknowledged device receipts and never auto-overwrites uncertain data.",
             715, 470, 285, 100, NOTE, kind='note')

    for i, (proxy_type, proxy) in enumerate([
        ('input file boundary', 'EntryFileReader'),
        ('output file boundary', 'ResultExportWriter'),
    ]):
        class_box(proxy, proxy_type, proxy, 730, 144 + 103 * i, 250, 52)
    p.vertex("The Results Manager supplies or receives the files. Application coordinators use the file boundaries; views do not call them directly.",
             715, 360, 285, 84, kind='note', meta={'text': 'files'})

    return p


def build():
    return [(OUT / name, pages) for name, pages in [
        ("state/scorecard", [sm_scorecard()]), ("state/match", [sm_match()]),
        ("state/ranking", [sm_ranking()]),
        ("control-classes", [control_tree()]), ("external-boundary-classes", [class_context()]),
    ]]


if __name__ == "__main__":
    for f in build():
        print(f)
