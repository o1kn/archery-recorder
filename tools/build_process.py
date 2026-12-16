"""Competition-day activities, including manual steps outside the application."""
from pathlib import Path

from diagram_lib import FONT, INK, Page

OUT = Path(__file__).resolve().parents[1] / 'diagrams/requirements/business-process'
LANES = ['A1 · Results Manager', 'Field officials + athletes', 'A2 · Scorer', 'A3 · Judge', 'System', 'A4 · Viewer']
W, STEP = 240, 88


class Activity:
    def __init__(self, name, note, rows):
        self.p = Page(name, W * len(LANES) + 40, 165 + rows * STEP)
        self.pos = {}
        self.objects = set()
        self.p.vertex(f'<b>{name}</b><br><font style="font-size:13px">{note}</font>', 20, 8, W * len(LANES), 62,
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
            'flow_final': (24, 24, 'ellipse;fillColor=#ffffff;'),
            'accept_event': (180, 54, 'shape=mxgraph.sysml.accEvent;fillColor=#f1f7f4;'),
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
        self.p.vertex(label, x-w/2, y-h/2, w, h, 'html=1;whiteSpace=wrap;fontSize=13;spacing=2;' + style + 'strokeColor=' + INK + ';' + FONT, cid=key, parent=self.lanes[lane], kind=kind, meta=meta)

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
    g = Activity('01 · Competition day', 'Withdrawal or disqualification can interrupt any entry before Qualification is Official. A forfeit can end a match in Ready or Scoring. Verified cards stay unchanged.', 20)
    n, e = g.node, g.edge
    n('start',0,0,kind='activity_initial')
    n('config',0,.8,'Configure event and rounds','UC-01')
    n('entries',0,1.7,'Register athletes and team members','UC-02')
    n('eligible',2,1.7,kind='decision')
    n('status',3,1.7,'Record withdrawal or disqualification and reason','UC-06')
    n('qvoid',4,1.7,"Save status; void this entry's unverified cards",'UC-06')
    n('prep',0,2.6,'Assign target butt, position and scorer','UC-03')
    n('blank',4,2.6,'Scorecard [numbered]',kind='object_node')
    n('shoot',1,3.5,'Shoot Qualification Round ends','Field')
    n('paper',1,4.4,'Sign paper scorecard with scorer','Field')
    n('merge',2,4.4,kind='merge')
    n('enter',2,5.3,'Enter arrows, written figures and signatures','UC-04')
    n('changed',4,4.0,'Card or visibility change committed','UC-11',kind='accept_event')
    n('live',4,5.0,'Push changed rows and removed row keys','UC-11')
    n('watch',5,5.0,'View rows labelled Unofficial','UC-11')
    n('liveend',5,5.8,'×',kind='flow_final')
    n('review',3,5.3,'Reconcile the two scorecards','UC-05')
    n('ok',3,6.2,kind='decision',dx=80)
    n('reason',3,6.2,'Return with reason','UC-05',dx=-60,width=110)
    n('verify',3,7.1,'Verify card','UC-05')
    n('ready',4,7.1,kind='merge')
    n('rank',4,8.1,'Compute Provisional ranks and team seeds','UC-06')
    n('finalq',3,8.1,'Review and finalize qualification ranking','UC-06')
    n('ties',3,9,kind='decision')
    n('off',1,9,'Shoot cutoff tie-break ends','Field')
    n('record',3,10,'Record shoot-off ends; keep qualification scores','UC-06')
    n('bracket',0,10,'Record supplied match pairing','UC-03')
    n('bye',0,10.9,kind='decision')
    n('advance',4,10.9,'Record bye and advance sole entry','UC-03')
    n('byeend',4,11.7,kind='activity_final')
    n('notice',0,11.9,kind='decision')
    n('replace',0,12.8,'Check eligibility and written notice; replace member','UC-02 · Substitution')
    n('pair',0,13.7,kind='merge')
    n('bcards',0,14.6,'Prepare both match scorecards','UC-03')
    n('result',1,14.6,kind='decision')
    n('forfeit',3,13.7,'Confirm forfeit and name the winner','UC-07')
    n('mvoid',4,13.7,'Save Forfeit and winner; void all unverified cards','UC-07')
    n('forfeitend',4,14.6,kind='activity_final')
    n('play',1,15.5,'Shoot contested match','Field')
    n('cards',2,15.5,'Submit each match scorecard','UC-04')
    n('vcards',3,15.5,'Verify both scorecards','UC-05')
    n('score',4,15.5,'Compare set points or cumulative scores','UC-07')
    n('tie',3,16.4,kind='decision')
    n('moff',1,16.4,'Shoot tie-break arrows','Field')
    n('mrec',3,17.3,'Record scores and nearest arrows','UC-07')
    n('mfinal',3,18.4,'Record match winner and outcome','UC-07')
    n('end',3,19.3,kind='activity_final')
    g.chain('start','config','entries','eligible')
    e('eligible','status','[inactive]')
    e('status','qvoid')
    e('qvoid','ready',via=[(1450,g.pos['qvoid'][1]),(1450,g.pos['ready'][1])])
    e('eligible','prep','[active]')
    g.chain('prep','blank','shoot','paper','merge','enter','review','ok')
    e('ok','reason','[incorrect]')
    g.chain('changed','live','watch','liveend')
    e('reason','merge',via=[(710,g.pos['reason'][1]),(710,g.pos['merge'][1])])
    e('ok','verify','[accepted]')
    e('verify','ready')
    e('ready','rank','[all entries accounted for]')
    g.chain('rank','finalq','ties')
    e('ties','off','[cutoff tie pending]')
    g.chain('off','record')
    e('record','ties',via=[(975,g.pos['record'][1]),(975,g.pos['ties'][1])])
    e('ties','bracket','[cutoff resolved]',via=[(g.pos['ties'][0]-35,g.pos['ties'][1]+36),(g.pos['bracket'][0],g.pos['ties'][1]+36)])
    e('bracket','bye')
    e('bye','advance','[official bye]')
    e('advance','byeend')
    e('bye','notice','[two competing entries]')
    e('notice','replace','[eligible substitution requested before first team match card]')
    e('notice','pair','[no change]',via=[(30,g.pos['notice'][1]),(30,g.pos['pair'][1])])
    g.chain('replace','pair','bcards','result')
    e('result','forfeit','[match forfeited]')
    g.chain('forfeit','mvoid','forfeitend')
    e('result','play','[played out]')
    g.chain('play','cards','vcards','score','tie')
    e('tie','moff','[tied]')
    g.chain('moff','mrec','tie')
    e('tie','mfinal','[winner known]',via=[(975,g.pos['tie'][1]),(975,g.pos['mfinal'][1])])
    e('mfinal','end')
    return g.p


def publication():
    g = Activity('02 · Correction and publication', 'An affected Official qualification ranking gets a new Provisional version. Published Finals stay unchanged; republishing compiles the next version. Match flags are informational.', 23)
    n, e = g.node, g.edge
    n('start',3,0,kind='activity_initial')
    n('change',3,.7,kind='decision')
    n('propose',3,1.6,'Identify verified arrow, new value and reason','UC-08')
    n('impact',4,1.6,'Preview ranking, seed and match impacts; show review flags','UC-08')
    n('approve',3,2.5,'Approve correction','UC-08')
    n('flag',4,2.5,'Apply correction; flag matches and report outdated Finals','UC-08')
    n('affected',4,3.5,kind='decision')
    n('ref',3,3.5,'Review new Provisional qualification version','UC-06')
    n('finalq',3,4.4,'Finalize qualification ranking','UC-06')
    n('ties',3,5.3,'Resolve any pending cutoff shoot-off','UC-06')
    n('rankReady',3,6.2,kind='merge')
    n('merge',0,6.2,kind='merge')
    n('scope',0,7.1,'Select event and ranking kind','UC-09')
    n('gate',4,7.1,kind='decision')
    n('blocked',4,8,'List blockers; do not publish','UC-09')
    n('stop',4,8.8,kind='activity_final')
    n('compile',4,9.3,'For Final, compile preview rows in memory (F-14)','UC-09')
    n('preview',0,9.3,'Preview rows and match review flags','UC-09')
    n('publish',0,10.2,'Publish selected results','UC-09')
    n('lock',4,10.2,'Lock event; recheck source versions','UC-09')
    n('current',4,11,kind='decision')
    n('issue',4,11.9,'Save Official version and publishedAt atomically','UC-09')
    n('result',4,12.7,'Ranking [published]',kind='object_node')
    n('lookup',0,12.7,'Select published ranking version','UC-10')
    n('want',0,13.5,kind='decision')
    n('export',0,14.4,'Download selected version as PDF or CSV','UC-10')
    n('done',0,15.3,kind='merge')
    n('end',0,16,kind='activity_final')
    e('start','change')
    e('change','propose','[verified arrow needs correction]')
    g.chain('propose','impact','approve','flag','affected')
    e('affected','ref','[qualification ranking affected]')
    g.chain('ref','finalq','ties','rankReady','merge')
    e('affected','rankReady','[qualification unaffected]',via=[(g.pos['affected'][0],g.pos['rankReady'][1])])
    e('change','merge','[no correction]',via=[(140,g.pos['change'][1])])
    g.chain('merge','scope','gate')
    e('gate','blocked','[else]')
    e('blocked','stop')
    gate_y = g.pos['gate'][1]
    e('gate','compile','[qualification Official and cutoff resolved; for Final, all contested matches Finalized and byes recorded]',
      via=[(980,gate_y+35),(980,g.pos['compile'][1])])
    g.chain('compile','preview','publish','lock','current')
    e('current','scope','[sources changed: preview again]',via=[(950,g.pos['current'][1]),(950,gate_y+60),(140,gate_y+60)])
    e('current','issue','[sources current]')
    g.chain('issue','result','lookup','want')
    e('want','export','[export requested]')
    e('export','done')
    e('want','done','[otherwise]',via=[(30,g.pos['want'][1]),(30,g.pos['done'][1])])
    e('done','end')
    g.p.vertex('<b>Separate activities · Two paper scorecards at one target butt (Field to A3) · Viewer lookup (A4)</b>',20,g.pos['end'][1]+30,len(LANES)*W,32,'html=1;align=left;spacingLeft=12;fillColor=#dcebe5;strokeColor=#9eb4ab;fontSize=15;' + FONT, kind='text')
    n('out',1,17.1,kind='activity_initial')
    n('fork',1,17.8,kind='fork')
    n('a',1,18.8,'Keep signed paper card A','Field · UC-04',dx=-57,width=106)
    n('b',1,18.8,'Keep signed paper card B','Field · UC-04',dx=57,width=106)
    n('join',1,19.8,kind='join')
    n('pair',1,20.7,'Paper scorecards [signed pair]',kind='object_node')
    n('later',2,20.7,'Enter both signed records','UC-04')
    n('sum',4,21.6,'Use lower disputed arrows; cap sum at lower written total','UC-05 · F-06')
    n('judge',3,22.4,'Verify against both signed originals','UC-05')
    n('closed',2,22.4,kind='activity_final')
    n('vstart',5,17.1,kind='activity_initial')
    n('vlookup',5,18.0,'Look up a stored published ranking version; no export','UC-10')
    n('vend',5,18.9,kind='activity_final')
    g.chain('vstart','vlookup','vend')
    e('out','fork')
    for k in ('a','b'):
        x,y=g.pos[k]
        e('fork',k,via=[(x,g.pos['fork'][1]+5)])
        e(k,'join',via=[(x,g.pos['join'][1]-5)])
    g.chain('join','pair','later','sum','judge','closed')
    return g.p


def build():
    return [(OUT, [competition(), publication()])]
