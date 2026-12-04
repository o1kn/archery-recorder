"""Competition-day activities, including manual steps outside the application."""
from pathlib import Path

from diagram_lib import FONT, INK, Page

OUT = Path(__file__).resolve().parents[1] / 'diagrams/requirements/business-process'
LANES = ['A1 · Results Officer', 'Field officials + athletes', 'A2 · Scorekeeper', 'A3 · Judge', 'System']
W, STEP = 240, 88


class Activity:
    def __init__(self, name, note, rows):
        self.p = Page(name, W * 5 + 40, 165 + rows * STEP)
        self.pos = {}
        self.objects = set()
        self.p.vertex(f'<b>{name}</b><br><font style="font-size:13px">{note}</font>', 20, 8, W * 5, 62,
                      'text;align=left;html=1;fontSize=22;' + FONT, kind="title", meta={"name": name, "text": note})
        self.lanes = []
        for i, title in enumerate(LANES):
            self.lanes.append(self.p.vertex(title, 20 + i * W, 78, W, self.p.height - 98,
                'swimlane;horizontal=1;startSize=36;collapsible=0;fontStyle=1;fontSize=15;'
                'fillColor=#dcebe5;swimlaneFillColor=#ffffff;strokeColor=#9eb4ab;' + FONT, kind="partition", meta={"name": title}))

    def node(self, key, lane, row, text='', uc='', kind='action', dx=0, width=None):
        specs = {
            'action': (180, 54, 'rounded=1;arcSize=32;fillColor=#f1f7f4;'),
            'object_node': (170, 46, 'rounded=0;fillColor=#fff4d9;'),
            'decision': (32, 32, 'rhombus;fillColor=#fff4d9;'),
            'merge': (32, 32, 'rhombus;fillColor=#fff4d9;'),
            'activity_initial': (18, 18, f'ellipse;fillColor={INK};'),
            'activity_final': (24, 24, f'shape=endState;fillColor={INK};'),
            'fork': (180, 7, f'fillColor={INK};'),
            'join': (180, 7, f'fillColor={INK};'),
        }
        w, h, style = specs[kind]
        w = width or w
        x, y = W / 2 + dx, 76 + row * STEP
        self.pos[key] = (20 + lane * W + x, 78 + y)
        label = (f'<font color="#116958" style="font-size:10px"><b>{uc}</b></font><br>' if uc else '') + text
        meta = {'name': text, 'uc': uc} if kind == 'action' else {}
        if kind == 'object_node':
            name, _, state = text.partition(' [')
            meta = {'name': name, 'state': state.rstrip(']')}
            self.objects.add(key)
        self.p.vertex(label, x-w/2, y-h/2, w, h, style + 'html=1;whiteSpace=wrap;fontSize=13;spacing=2;strokeColor=' + INK + ';' + FONT, cid=key, parent=self.lanes[lane], kind=kind, meta=meta)

    def edge(self, a, b, guard='', via=None):
        x, y = self.pos[a]; xx, yy = self.pos[b]
        if via is None and x != xx and y != yy:
            via = [(x, (y+yy)/2), (xx, (y+yy)/2)]
        self.p.edge(guard, 'html=1;rounded=0;endArrow=open;endFill=0;fontSize=12;labelBackgroundColor=#ffffff;strokeColor=' + INK + ';' + FONT, a, b, points=via,
                    kind="object_flow" if a in self.objects or b in self.objects else "control_flow",
                    meta={"guard": guard.strip("[]")} if guard else {})

    def chain(self, *keys):
        for a, b in zip(keys, keys[1:]):
            self.edge(a, b)


def competition():
    g = Activity('01 · Competition day', 'Normal field operation. Follow each card through verification. Repeat the pairing procedure for each official bracket round.', 21)
    n, e = g.node, g.edge
    n('start',0,0,kind='activity_initial')
    n('config',0,0.7,'Configure event rules','UC-01')
    n('entries',0,1.5,'Register approved entries','UC-02')
    n('prep',0,2.3,'Assign qualification cards','UC-03')
    n('provide',4,2.3,'Provide numbered blank','UC-03')
    n('mark',0,3.2,'Put the same code on the paper card','Field preparation')
    n('blank',0,4,'Paper scorecard [blank]',kind='object_node')
    n('shoot',1,3.2,'Shoot qualification ends','Field · UC-04 context')
    n('paper',1,4,'Record called arrows on paper; obtain signatures','Field · UC-04 evidence')
    n('merge',2,4,kind='merge')
    n('enter',2,5,'Identify assigned card by code; submit signed values','UC-04')
    n('review',3,5,'Compare submission with signed paper','UC-05')
    n('ok',3,6,kind='decision',dx=56)
    n('reason',3,6, 'Return card with reason','UC-05',dx=-56,width=110)
    n('verify',3,7,'Verify card','UC-05')
    n('rank',4,7.9,'Compute qualification ranking','UC-06')
    n('cert',3,8.7,'Certify qualification scores','UC-06')
    n('checkties',3,9.5,kind='decision')
    n('off',1,9.5,'Shoot at last distance','Field · UC-06 context')
    n('record',3,10.4,'Record boundary shoot-off','UC-06')
    n('rerank',4,10.4,'Re-rank tied entries','UC-06')
    n('finalq',3,11.4,'Finalize qualification ranking','UC-06')
    n('bracket',0,11.4,'Record supplied pairing or official bye','UC-03')
    n('bye',0,12.3,kind='decision')
    n('advance',4,12.3,'Advance without a card','UC-03 · bye')
    n('team',0,13.2,kind='decision')
    n('lineup',0,14.2,'Confirm both eligible lineups','UC-11')
    n('pair',0,15.1,kind='merge')
    n('bcards',0,16,'Prepare both match cards','UC-03')
    n('play',1,16,'Shoot contested match','Field · UC-07 context')
    n('cards',2,16,'Submit each match card','UC-04')
    n('vcards',3,16,'Verify both cards as above','UC-05')
    n('score',4,16.9,'Compare set points (recurve) or totals (compound)','UC-07')
    n('tie',3,17.8,kind='decision')
    n('moff',1,17.8,'Shoot tie-break arrows','Field · UC-07 context')
    n('mrec',3,18.8,'Record shoot-off evidence','UC-07')
    n('mfinal',3,19.9,'Finalize both sides’ outcomes','UC-07')
    n('end',3,20.7,kind='activity_final')
    n('byeend',4,13.1,kind='activity_final')
    g.chain('start','config','entries','prep','provide','mark','blank','shoot','paper','merge','enter','review','ok')
    e('ok','reason','[wrong]')
    e('reason','merge',via=[(718,682),(718,506)])
    e('ok','verify','[accepted]',via=[(916,741),(860,741)])
    e('verify','rank','[every required entry has a verified card\nor an official disposition]')
    g.chain('rank','cert','checkties')
    e('checkties','off','[boundary tie]')
    g.chain('off','record','rerank')
    e('rerank','checkties',via=[(1100,957),(860,957)])
    e('checkties','finalq','[no boundary tie]',via=[(860,984),(972,984),(972,1157)])
    g.chain('finalq','bracket','bye')
    e('bye','advance','[A1 recorded official bye]')
    e('advance','byeend')
    e('bye','team','[two competing sides]')
    e('team','lineup','[team / mixed]')
    e('team','pair','[individual]',via=[(30,1316),(30,1483)])
    g.chain('lineup','pair','bcards')
    g.chain('bcards','play','cards','vcards','score','tie')
    e('tie','moff','[tied]')
    e('moff','mrec')
    e('mrec','tie',via=[(970,1808),(970,1720)])
    e('tie','mfinal','[decided]',via=[(860,1745),(743,1745),(743,1905)])
    e('mfinal','end')
    return g.p


def publication():
    g = Activity('02 · Amendment and publication', 'An amendment preserves completed match outcomes and issued snapshots. The lower activity shows how two signed paper cards are reconciled.', 21)
    n, e = g.node, g.edge
    n('start',3,0,kind='activity_initial')
    n('change',3,.7,kind='decision')
    n('amend',3,1.6,'Propose correction with report number','UC-08')
    n('impact',4,1.6,'Preview impact on seeds, matches and editions','UC-08')
    n('approve',3,2.5,'Approve supported amendment','UC-08')
    n('flag',4,2.5,'Flag affected results and editions','UC-08')
    n('affected',4,3.5,kind='decision')
    n('ref',3,3.5,'Recompute and certify scores','UC-06')
    n('ties',3,4.4,'Resolve any boundary ties','UC-06')
    n('finalq',3,5.3,'Finalize qualification ranking','UC-06')
    n('rankReady',3,6.2,kind='merge')
    n('merge',0,6.2,kind='merge')
    n('scope',0,7.1,'Select event or round','UC-09')
    n('gate',4,7.1,kind='decision')
    n('blocked',4,8,'List blockers; do not publish','UC-09')
    n('stop',4,8.8,kind='activity_final')
    n('preview',0,8,'Review official edition preview','UC-09')
    n('publish',0,8.8,'Authorize publication','UC-09')
    n('issue',4,9.8,'Save numbered snapshot; supersede prior edition','UC-09')
    n('edition',4,10.7,'Official edition [published]',kind='object_node')
    n('lookup',0,10.7,'Look up published edition','UC-10')
    n('want',0,11.5,kind='decision')
    n('export',0,12.4,'Export selected edition as PDF/CSV','UC-10')
    n('done',0,13.3,kind='merge')
    n('end',0,14,kind='activity_final')
    g.chain('start','change')
    e('change','amend','[official report]')
    g.chain('amend','impact','approve','flag','affected')
    e('affected','ref','[ranking affected]')
    g.chain('ref','ties','finalq','rankReady','merge')
    e('affected','rankReady','[ranking unaffected]',via=[(g.pos['affected'][0],g.pos['rankReady'][1])])
    e('change','merge','[no amendment]',via=[(140,216)])
    g.chain('merge','scope','gate')
    e('gate','blocked','[else]')
    e('blocked','stop')
    gate_y = g.pos['gate'][1]
    e('gate','preview','[qualification finalized, contested matches finalized, byes recorded]',
      via=[(1060,gate_y+37),(g.pos['preview'][0],gate_y+37)])
    g.chain('preview','publish','issue','edition','lookup','want')
    e('want','export','[export requested]')
    e('export','done')
    e('want','done','[otherwise]',via=[(30,g.pos['want'][1]),(30,g.pos['done'][1])])
    e('done','end')
    g.p.vertex('<b>Alternate activity · Two-paper fallback at one target</b>',20,g.pos['end'][1]+30,5*W,32,'html=1;align=left;spacingLeft=12;fillColor=#dcebe5;strokeColor=#9eb4ab;fontSize=15;' + FONT, kind="text", meta={"text": "Alternate activity · Two-paper fallback at one target"})
    n('out',1,15.1,kind='activity_initial')
    n('fork',1,15.8,kind='fork')
    n('a',1,16.8,'Keep signed paper card A','Field · UC-04',dx=-57,width=106)
    n('b',1,16.8,'Keep signed paper card B','Field · UC-04',dx=57,width=106)
    n('join',1,17.8,kind='join')
    n('pair',1,18.7,'Paper scorecards [signed pair]',kind='object_node')
    n('later',2,18.7,'Enter lower disputed arrows and lower written total','UC-04 · after restoration')
    n('sum',4,19.6,'Accept lower of written total and arrow sum','UC-04')
    n('judge',3,20.4,'Verify against both signed originals','UC-05')
    n('closed',2,20.4,kind='activity_final')
    e('out','fork')
    for k in ('a','b'):
        x,y=g.pos[k]
        e('fork',k,via=[(x,g.pos['fork'][1]+5)])
        e(k,'join',via=[(x,g.pos['join'][1]-5)])
    g.chain('join','pair','later','sum','judge','closed')
    return g.p


def build():
    return [(OUT, [competition(), publication()])]
