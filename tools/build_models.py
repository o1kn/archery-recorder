"""Analysis control classes, external boundaries and state machines."""
from pathlib import Path
from diagram_lib import Page, ports, state, initial, final, trans, ASSOC, FONT, INK, ACCENT

OUT = Path(__file__).resolve().parents[1] / "diagrams/analysis"
TITLE = f"text;html=1;fontSize=15;fontStyle=1;align=left;verticalAlign=middle;fontColor={INK};{FONT}"
NOTE = (f"shape=note;whiteSpace=wrap;html=1;size=10;fontSize=10;align=left;verticalAlign=top;spacingLeft=6;"
        f"spacingTop=2;fillColor=#fff8e6;strokeColor=#b08a3e;{FONT}")


def choice(p, cid, x, y):
    return p.vertex("", x, y, 26, 26, f"rhombus;fillColor=#ffffff;strokeColor={INK};", cid=cid, kind='choice')


# ------------------------------------------------------------------ state machines

ABOVE = "verticalAlign=bottom;"
BELOW = "verticalAlign=top;"


def sm_scorecard():
    p = Page("ScorecardControl statechart", 1180, 830)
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
    trans(p, "i", "un", "/ create card (UC-03)", style_extra=ports(.5, 1, .065, 0) + "align=left;spacingLeft=40;")
    trans(p, "i2", "ne", "")
    trans(p, "ne", "dr", "saveDraft<br>[assigned scorer]")
    trans(p, "dr", "dr", "saveDraft<br>[assigned scorer]", points=[(750, 180), (750, 210)], style_extra=ports(1, 0.25, 1, 0.75))
    submit = "submit [assigned scorer;<br>signed; played ends complete]<br>/ compute totals; record enterer"
    trans(p, "ne", "su", submit, style_extra=ports(0.7, 1, 0.1, 0))
    trans(p, "dr", "su", submit, style_extra=ports(0.5, 1, 0.75, 0))
    trans(p, "su", "re", "returnCard<br>[judge]<br>/ store reason",
          style_extra=ports(1, 0.2, 0, 0.2) + ABOVE)
    trans(p, "re", "re", "saveDraft [assigned scorer]<br>/ retain return reason", points=[(925, 335), (1060, 335)], style_extra=ports(0.13, 0, 0.84, 0))
    trans(p, "re", "su", submit, style_extra=ports(0, 0.8, 1, 0.8) + BELOW)
    trans(p, "su", "oh", "hold [judge]<br>/ store reason", style_extra=ports(0, 0.2, 1, 0.2) + ABOVE)
    trans(p, "oh", "su", "release<br>[judge]", style_extra=ports(1, 0.8, 0, 0.8) + BELOW)
    trans(p, "su", "su", "re-enter arrow as decided<br>[independent judge]<br>/ recompute totals",
          points=[(498, 515), (440, 515), (440, 460)], style_extra=ports(0.15, 1, 0, 0.93))
    trans(p, "un", "vo", "voidCard [Judge confirms withdrawal<br>or disqualification in UC-06, or<br>match forfeit in UC-07]<br>/ record reason; remove from worklists",
          style_extra=ports(.12, 1, .5, 0))
    trans(p, "su", "ve", "verify [judge ≠ enterer;<br>paper evidence reconciled]<br>/ record verifier and time",
          style_extra=ports(0.4, 1, 0.4, 0))
    trans(p, "ve", "ve", "correct verified arrow<br>[judge approves UC-08]<br>/ record Correction;<br>review affected results",
          points=[(400, 735), (400, 775)], style_extra=ports(0, 0.2, 0, 0.8))
    p.vertex("UC-06 closes only the inactive entry’s unverified qualification cards. UC-07 closes either or both unverified cards of the forfeited match. "
             "Verified cards keep their evidence. Void cards never appear on the live board.<br><br>"
             "A forfeited arrow counts as M (F-02). Neither this penalty nor absence at a shoot-off (F-13) voids the card. "
             "For verification use F-05 or F-06.",
             755, 596, 390, 182, NOTE, kind='note')
    return p


def sm_match():
    p = Page("MatchControl statechart", 1370, 635)
    p.vertex("MatchControl · Match Play Round (UC-03 to UC-05, UC-07, UC-08)", 20, 6, 1300, 28, TITLE, kind='title')
    initial(p, "i", 22, 144)
    state(p, "pa", "Paired", 70, 126, w=150, body="supplied pairing recorded")
    choice(p, "c", 352, 142)
    state(p, "rd", "Ready", 445, 122, w=180, body="two entries; cards prepared")
    state(p, "by", "Bye", 445, 378, w=180, body="one entry advances; no cards")
    state(p, "sc", "Scoring", 798, 122, w=195, body="cards being entered or verified")
    state(p, "rf", "ReadyToFinalize", 775, 365, w=225, h=80, body="compare verified scores")
    state(p, "fi", "Finalized", 1132, 365, w=200, h=80, body="winner and outcome recorded")
    trans(p, "i", "pa", "")
    trans(p, "pa", "c", "cards or bye", style_extra=ABOVE)
    trans(p, "c", "rd", "[two entries]", style_extra=ABOVE)
    trans(p, "c", "by", "[official bye]<br>/ set winner and outcome Bye", points=[(365, 407)])
    trans(p, "rd", "sc", "first match card submitted")
    trans(p, "rd", "fi", "judge confirms forfeit<br>[winner is a contestant]<br>/ void unverified cards; set winner and Forfeit",
          points=[(535, 300), (1080, 300)], style_extra=ports(.5, 1, 0, .5))
    trans(p, "sc", "rf", "both cards verified<br>/ compare scores", style_extra=ports(.65, 1, .65, 0))
    trans(p, "sc", "fi", "judge confirms forfeit<br>[winner is a contestant]<br>/ void unverified cards; set winner and Forfeit",
          points=[(1090, 162), (1090, 345)], style_extra=ports(1, .5, 0, .5))
    trans(p, "rf", "rf", "record shoot-off [tied]<br>/ compare F-13; repeat tied sides",
          points=[(807, 527), (967, 527)], style_extra=ports(.14, 1, .85, 1) + BELOW)
    trans(p, "rf", "fi", "finalize [winner known]<br>/ set outcome and winner", style_extra=ABOVE)
    # A finalized match may carry a review_required flag; that is an attribute update,
    # not a new lifecycle transition.
    final(p, "fb", 522, 468)
    final(p, "ff", 1219, 505)
    trans(p, "by", "fb", "", style_extra=ports(.5, 1, .5, 0))
    trans(p, "fi", "ff", "", style_extra=ports(.5, 1, .5, 0))
    p.vertex("A confirmed match forfeit goes directly from Ready or Scoring to Finalized: outstanding cards are voided and the winner and Forfeit outcome are committed together. "
             "For a scored match, F-11/F-12 decide the outcome. F-13 resolves ties, including absence at the announcement. "
             "That absence does not void either card.",
             35, 508, 360, 110, NOTE, kind='note')
    p.vertex("Bye: a match with one entry because the bracket (8, 16, 32…) has more slots than entries. "
             "The committee assigns byes to the highest Qualification ranks and supplies the bye notice. "
             "The entry advances without cards or scores. Bye then ends.",
             410, 508, 380, 110, NOTE, kind='note')
    return p


def sm_ranking():
    p = Page("RankingControl statechart", 1480, 550)
    p.vertex("RankingControl · Qualification versions (UC-06, UC-08, UC-09)", 20, 6, 1400, 28, TITLE, kind='title')
    initial(p, "i", 24, 220)
    state(p, "op", "Open", 94, 196, w=170, h=72, body="no version computed")
    state(p, "pr", "Provisional", 508, 196, w=190, h=72, body="review rows and seeds")
    state(p, "of", "Official", 955, 196, w=200, h=72, body="judge confirmed; cutoff may be pending")
    trans(p, "i", "op", "")
    trans(p, "op", "pr", "compute [inputs ready]<br>/ apply statuses; rank and seed", style_extra=ABOVE)
    trans(p, "pr", "of", "confirm [judge; inputs current]", style_extra=ABOVE)
    trans(p, "of", "of", "record cutoff shoot-off [unpublished;<br>not cutoffResolved] / apply F-13 order;<br>keep Qualification scores unchanged",
          points=[(990, 120), (1120, 120)], style_extra=ports(.175, 0, .825, 0) + ABOVE)
    trans(p, "of", "of", "publish [unpublished; cutoffResolved;<br>inputs current] / set publishedAt;<br>freeze snapshot and PDF",
          points=[(1310, 210), (1310, 340), (1115, 340)], style_extra=ports(1, .2, .8, 1))
    trans(p, "of", "pr", "correct contributing arrow (UC-08)<br>/ create next Provisional version; leave published version immutable",
          points=[(1000, 367), (603, 367)], style_extra=ports(.225, 1, .5, 1) + BELOW)
    p.vertex("Open is a control state. Before Qualification becomes Official, withdrawal or disqualification voids the entry’s unverified qualification cards. Recompute if inputs change. Publication requires the latest Official version and a resolved cutoff.",
             24, 450, 674, 72, NOTE, kind='note')
    p.vertex("Final has no Provisional state. UC-09 compiles the preview in memory from cutoff-resolved Official Qualification, finalized contested matches and recorded byes. Approval rechecks sources under the event lock and saves Official Final with publishedAt atomically.",
             735, 450, 701, 72, NOTE, kind='note')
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
    col, w, leaf_h, gap = 270, 250, 44, 10
    tallest = max(len(members[c]) for _, cats in tree for c in cats)
    p = Page("Control class hierarchy", 4 * col + 20, 330 + tallest * (leaf_h + gap))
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
            for j, (name, ucs) in enumerate(sorted(members[cat].items())):
                y = 290 + j * (leaf_h + gap)
                cid = f"{cat}-{name}"
                p.vertex(f"<b>{name}</b><br>{', '.join(ucs)}", x + 40, y, w - 40, leaf_h, "fontSize=12;",
                         cid=cid, kind="class", meta=dict(name=name, stereotype=cat, body=', '.join(ucs)))
                p.edge("", line + "exitX=0.08;exitY=1;entryX=0;entryY=0.5;", source=cat, target=cid,
                       points=[(x + 20, y + leaf_h / 2)], kind="line")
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

    def class_box(cid, stereo, name, x, y, w, h, external=False):
        style = box + ("fillColor=#edf3f6;" if external else "")
        p.vertex(f"«{stereo}»<br><b>{name}</b>", x, y, w, h, style, cid=cid, kind='class', meta=dict(name=name, stereotype=stereo))

    def link(src, dst, attachment, src_mult, dst_mult, label_offset):
        p.edge("", ASSOC + "endArrow=open;endFill=0;" + attachment, source=src, target=dst,
               labels=((src_mult, -label_offset), (dst_mult, label_offset)), kind='association', meta=dict(src_mult=src_mult, dst_mult=dst_mult, navigable=True))

    # Within a signed-in session, each open view has a single user.
    for role, uis, y in [
        ("ResultsManager", ["EventConfigUI", "EntryListUI", "ScorecardSetupUI", "RecoveryCheckUI", "PublicationUI", "LookupUI"], 144),
        ("Scorer", ["ScoreEntryUI"], 535),
        ("Judge", ["VerificationUI", "RankingUI", "MatchResultUI", "CorrectionUI"], 666),
        ("Viewer", ["ScoreboardUI"], 900),
    ]:
        cid = role
        h = (len(uis) - 1) * 54 + 42
        client = {
            "ResultsManager": "ResultsManagerClient",
            "Scorer": "ScorerClient",
            "Judge": "JudgeClient",
            "Viewer": "ViewerClient",
        }[role]
        class_box(cid, "external user", f"{role}<br><small>«client» {client}</small>", 20, y, 145, h, True)
        for i, name in enumerate(uis):
            class_box(name, "user interaction", name, 340, y + 54 * i, 210, 42)
            link(cid, name, ports(1, (21 + 54 * i) / h, 0, 0.5), "0..1" if name == "LookupUI" else "1", "0..*", 0.86)
    class_box('LoginUI', 'user interaction', 'LoginUI', 340, 461, 210, 42)
    for role, sy, dy in [('ResultsManager', 1, .15), ('Scorer', .5, .5), ('Judge', 0, .85)]:
        link(role, 'LoginUI', ports(1, sy, 0, dy), '1', '0..*', .78)
    # Viewers read published versions too; LookupUI is shared with the Results Manager.
    p.edge("", ASSOC + "endArrow=open;endFill=0;edgeStyle=none;" + ports(1, .25, 0, .75), source='Viewer', target='LookupUI',
           points=[(300, 910), (300, 391)], labels=(("0..1", -0.9), ("0..*", 0.9)), kind='association',
           meta=dict(src_mult="0..1", dst_mult="0..*", navigable=True))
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
