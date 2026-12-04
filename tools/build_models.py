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
    p = Page("ScorecardControl statechart", 1180, 760)
    p.vertex("Scorecard: statechart of «state dependent control» ScorecardControl (UC-03, UC-04, UC-05, UC-08)",
             20, 6, 1100, 26, TITLE, kind='title')
    initial(p, "i", 174, 44)
    state(p, "ne", "Not entered", 100, 110, body="card created, no value")
    state(p, "dr", "Draft", 480, 70, body="values saved, not submitted")
    state(p, "su", "Submitted", 470, 300, w=190, h=70, body="listed for assigned judge<br>locked for scorekeeper")
    state(p, "re", "Returned", 900, 300, w=190, h=70, body="entry / show reason to scorekeeper")
    state(p, "oh", "On hold", 60, 300, w=190, h=70, body="not usable for results")
    state(p, "ve", "Verified", 470, 580, w=190, h=70, body="entry / lock card<br>usable for results (BR-06)")
    trans(p, "i", "ne", "/ create card (UC-03)", style_extra="align=left;spacingLeft=40;")
    trans(p, "ne", "dr", "saveDraft<br>[assigned scorekeeper]")
    trans(p, "dr", "dr", "saveDraft<br>[assigned scorekeeper]", points=[(750, 85), (750, 115)], style_extra=ports(1, 0.25, 1, 0.75))
    submit = "submit [signed; played ends complete]<br>/ compute totals; record enterer"
    trans(p, "ne", "su", submit, style_extra=ports(0.7, 1, 0.1, 0))
    trans(p, "dr", "su", submit, style_extra=ports(0.5, 1, 0.75, 0))
    trans(p, "su", "re", "return(reason)<br>[assigned judge,<br>judge is not enterer]<br>/ store reason",
          style_extra=ports(1, 0.2, 0, 0.2) + ABOVE)
    trans(p, "re", "re", "saveDraft / retain return reason", points=[(925, 240), (1060, 240)], style_extra=ports(0.13, 0, 0.84, 0))
    trans(p, "re", "su", submit, style_extra=ports(0, 0.8, 1, 0.8) + BELOW)
    trans(p, "su", "oh", "hold(reason)<br>[assigned judge]", style_extra=ports(0, 0.2, 1, 0.2) + ABOVE)
    trans(p, "oh", "su", "release<br>[assigned judge]", style_extra=ports(1, 0.8, 0, 0.8) + BELOW)
    trans(p, "su", "su", "rescoreArrow(value, reason)<br>[assigned independent judge]<br>/ recompute totals; audit",
          points=[(498, 420), (440, 420), (440, 365)], style_extra=ports(0.15, 1, 0, 0.93))
    trans(p, "su", "ve", "verify [assigned independent judge,<br>paper evidence reconciled]<br>/ record verifier and time",
          style_extra=ports(0.4, 1, 0.4, 0))
    trans(p, "ve", "ve", "amend(values, report no.)<br>[approved in UC-08]<br>/ new card version;<br>mark affected results",
          points=[(400, 595), (400, 635)], style_extra=ports(0, 0.2, 0, 0.8))
    p.vertex("Server checks duty, identity, state and revision. A2 saves or submits only assigned cards. "
             "A3 cannot verify their own entry. Unplayed sets remain absent.<br>"
             "A paired card without a written total may be submitted but must be returned or held. "
             "PaperFallback submission requires references to two distinct signed originals. A3 reviews both; "
             "the recorded total is the lesser of the lower written total and the reconciled arrow sum.",
             755, 520, 390, 162, NOTE, kind='note')
    return p


def sm_match():
    p = Page("MatchControl statechart", 1180, 780)
    p.vertex("Match: statechart of «state dependent control» MatchControl (UC-03, UC-07, UC-08, UC-11)",
             20, 6, 1100, 26, TITLE, kind='title')
    initial(p, "i", 30, 266)
    choice(p, "c", 100, 264)
    state(p, "aw", "Awaiting lineup", 220, 60, body="contested team or mixed match")
    state(p, "rd", "Ready", 220, 250, body="both assigned cards exist")
    state(p, "by", "Bye", 220, 610, body="official bye; no card")
    state(p, "sc", "Scoring", 540, 250, body="cards being entered or verified")
    state(p, "rf", "Ready to finalize", 530, 450, w=205, h=68, body="entry / propose winner (BR-10, BR-17)")
    state(p, "so", "Shoot-off pending", 965, 450, h=68, body="tie at match end (BR-18)")
    state(p, "fi", "Finalized", 480, 650, w=290, h=75, body="amendmentApproved / mark affected editions")
    final(p, "f", 291, 730)
    trans(p, "i", "c", "")
    trans(p, "c", "aw", "[team / mixed;<br>lineup outstanding]", points=[(113, 89)])
    trans(p, "c", "rd", "[two sides;<br>lineups ready or<br>not required]<br>/ create both cards", style_extra=ABOVE)
    trans(p, "c", "by", "[A1 records official bye]", points=[(113, 639)])
    trans(p, "aw", "rd", "UC-03 creates both assigned cards<br>[both lineups confirmed]")
    trans(p, "aw", "rf", "decisionRecorded<br>[numbered decision resolves both sides]",
          points=[(765, 89), (765, 390), (635, 390)], style_extra=ports(1, .5, .55, 0))
    trans(p, "rd", "sc", "firstCardSubmitted")
    trans(p, "sc", "rf", "cardVerified<br>[both cards verified]", style_extra=ports(0.3, 1, 0.3, 0))
    trans(p, "sc", "rf", "decisionRecorded<br>[decision number given]", style_extra=ports(0.9, 1, 0.9, 0))
    trans(p, "rd", "rf", "decisionRecorded<br>[decision number given]<br>(forfeit, no-show, DQ)", points=[(305, 480)], style_extra=ports(0.5, 1, 0, 0.5))
    trans(p, "rf", "so", "evaluate [tied at match end]", style_extra=ports(1, .23, 0, .23) + ABOVE)
    trans(p, "so", "rf", "shootOffRecorded [decided under BR-18]", style_extra=ports(0, .78, 1, .78) + BELOW)
    trans(p, "so", "rf", "decisionRecorded<br>[numbered shoot-off forfeit]",
          points=[(1050, 568), (707, 568)], style_extra=ports(.5, 1, .86, 1))
    trans(p, "rf", "fi", "finalize [winner determined]<br>/ save official result;<br>record eligible placings if medal match",
          style_extra=ports(.34, 1, .41, 0))
    p.vertex("BR-17 · Set play: use RuleSet.setPointsToWin (individual 6; team or mixed 5). "
             "Cumulative play: compare totals after RuleSet.matchEnds (individual 5; team or mixed 4). "
             "<br>A recorded forfeit bypasses arrow scoring (BR-19).", 855, 185, 310, 88, NOTE, kind='note')
    trans(p, "by", "f", "/ other side advances")
    p.vertex("UC-11 records a default or eligible substituted lineup. It creates no cards. An incomplete pairing is not a bye.",
             925, 625, 245, 86, NOTE, kind='note')
    return p


def sm_ranking():
    p = Page("RankingControl statechart", 1600, 680)
    p.vertex("Qualification ranking (UC-06, UC-08)", 20, 6, 1000, 26, TITLE, kind='title')
    initial(p, "i", 95, 68)
    state(p, "op", "Open", 25, 170, body="round running")
    state(p, "co", "Computed", 350, 170, body="rank entries; seed teams")
    state(p, "of", "Scores official", 700, 170, body="list unresolved boundary ties")
    state(p, "ti", "Tie pending", 1150, 55, body="certified; boundary unresolved")
    state(p, "fi", "Finalized", 1380, 170, body="official ranking available")
    state(p, "nr", "Needs recompute", 655, 565, w=260, h=76, body="discard certification and tie decisions;<br>previous table is read-only history")
    trans(p, "i", "op", "")
    coverage = "[every required entry has<br>a verified card or an<br>official disposition]"
    trans(p, "op", "co", "compute<br>" + coverage)
    trans(p, "co", "of", "certify scores")
    trans(p, "of", "ti", "[unresolved boundary tie]", points=[(785, 85)])
    trans(p, "ti", "of", "record shoot-off / re-rank", points=[(1235, 145), (840, 145)], style_extra=ports(.5, 1, .82, 0))
    trans(p, "of", "fi", "finalize [no unresolved boundary tie]")
    for key, port, level in [('op', .06, 370), ('co', .25, 325), ('of', .5, 290), ('ti', .75, 325), ('fi', .94, 370)]:
        x = {'op': 110, 'co': 435, 'of': 785, 'ti': 1286, 'fi': 1465}[key]
        trans(p, key, 'nr', 'input corrected', points=[(x, level), (655 + 260 * port, level)],
              style_extra=ports(.8 if key == 'ti' else .5, 1, port, 0) + ABOVE)
    trans(p, 'nr', 'co', 'recompute<br>' + coverage, points=[(552, 603), (552, 256), (486, 256)],
          style_extra=ports(0, .5, .8, 1))
    p.vertex("An approved score change or disqualification invalidates affected inputs. Status-only rows follow ranked rows and have no rank or seed.",
             965, 565, 430, 74, NOTE, kind='note')
    return p


def sm_edition():
    p = Page("EditionControl statechart", 1510, 480)
    p.vertex("Result edition: statechart of «state dependent control» EditionControl (UC-08, UC-09, UC-10)",
             20, 6, 1100, 26, TITLE, kind='title')
    initial(p, "i", 20, 127)
    state(p, "un", "Unissued", 85, 109, w=140, body="no edition for this request")
    choice(p, "c", 405, 125)
    state(p, "pv", "Preview", 690, 109, body="entry / build preview")
    state(p, "pu", "Published", 1050, 103, w=190, h=70, body="numbered immutable snapshot")
    state(p, "ua", "Under amendment", 1050, 325, w=190, body="still the valid edition, labelled")
    state(p, "sp", "Superseded", 1320, 225, body="kept for lookup")
    final(p, "f", 762, 330)
    trans(p, "i", "un", "")
    trans(p, "un", "c", "publishRequest", style_extra=ABOVE)
    trans(p, "c", "pv", "[qualification finalized,<br>contested matches finalized,<br>byes recorded]")
    trans(p, "c", "un", "[else] / list blockers", points=[(418, 237), (191, 237)],
          style_extra=ports(.5, 1, .76, 1))
    trans(p, "pv", "pu", "issue [scope and versions current]<br>/ save edition; supersede predecessor")
    trans(p, "pv", "un", "stale preview or release failed<br>/ discard preview; keep prior edition",
          points=[(724, 290), (120, 290)], style_extra=ports(.2, 1, .25, 1))
    trans(p, "pv", "f", "cancel")
    trans(p, "pu", "ua", "amendmentApproved (UC-08)")
    trans(p, "pu", "sp", "new edition issued<br>[same scope]", points=[(1405, 138)])
    trans(p, "ua", "sp", "new edition issued<br>[same scope]", points=[(1405, 354)])
    p.vertex("UC-10 shows the version and state label for Published, Under amendment and Superseded editions only.",
             1045, 418, 445, 48, NOTE, kind='note')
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
    p = Page("Context: external and boundary classes", 1030, 940)
    p.vertex("External and boundary classes", 20, 6, 990, 26, TITLE, kind='title')
    system = (f"rounded=0;html=1;align=center;verticalAlign=top;spacingTop=10;fontSize=15;"
              f"fillColor=#f7faf8;strokeColor={ACCENT};strokeWidth=2;{FONT}")
    box = f"rounded=0;html=1;whiteSpace=wrap;fontSize=11;fillColor=#ffffff;strokeColor={INK};{FONT}"
    p.vertex("«software system»<br><b>Archery Recorder</b>", 308, 48, 710, 860, system, kind='boundary', meta={'name':'Archery Recorder'})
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
        ("Results Officer", ["EventConfigUI", "EntryListUI", "ScorecardSetupUI", "LineupUI", "PublicationUI", "LookupUI"], 144),
        ("Scorekeeper", ["ScoreEntryUI"], 535),
        ("Judge", ["VerificationUI", "RankingUI", "MatchResultUI", "AmendmentUI"], 666),
    ]:
        cid = role.replace(" ", "")
        h = (len(uis) - 1) * 54 + 42
        class_box(cid, "external user", role, 20, y, 145, h, True)
        for i, name in enumerate(uis):
            class_box(name, "user interaction", name, 340, y + 54 * i, 210, 42)
            link(cid, name, ports(1, (21 + 54 * i) / h, 0, 0.5), "1", "0..*", 0.86)
    p.vertex("«external user»<br><b><i>System user</i></b>", 20, 480, 145, 42, box + "fillColor=#edf3f6;",
             cid="SystemUser", kind="class", meta=dict(name="System user", stereotype="external user", abstract=True))
    class_box('LoginUI', 'user interaction', 'LoginUI', 340, 480, 210, 42)
    link('SystemUser', 'LoginUI', ports(1, .5, 0, .5), '1', '0..*', .86)
    p.vertex("System user is the common type of Results Officer, Scorekeeper and Judge. Each login view serves one user in one role.",
             715, 470, 285, 66, NOTE, kind='note')

    for i, (proxy_type, proxy) in enumerate([
        ('input file boundary', 'EntryFileReader'),
        ('output file boundary', 'ResultExportWriter'),
    ]):
        class_box(proxy, proxy_type, proxy, 730, 144 + 103 * i, 250, 52)
    p.vertex("The Results Officer supplies or receives the files. Application coordinators use the file boundaries; views do not call them directly.",
             715, 360, 285, 84, kind='note', meta={'text': 'files'})

    return p


def build():
    return [(OUT / name, pages) for name, pages in [
        ("state/scorecard", [sm_scorecard()]), ("state/match", [sm_match()]),
        ("state/qualification-ranking", [sm_ranking()]), ("state/result-edition", [sm_edition()]),
        ("control-classes", [control_tree()]), ("external-boundary-classes", [class_context()]),
    ]]


if __name__ == "__main__":
    for f in build():
        print(f)
