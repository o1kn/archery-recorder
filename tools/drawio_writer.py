"""Render the shared UML page model as editable, uncompressed diagrams.net XML."""
from html import escape
import os
from pathlib import Path
import subprocess
import tempfile
import xml.etree.ElementTree as ET

from diagram_lib import FONT, INK, ACCENT

DRAWIO = Path(os.environ.get('DRAWIO_EXE', Path(os.environ.get('LOCALAPPDATA', '')) / 'Programs/draw.io/draw.io.exe'))
BASE = f'html=1;whiteSpace=wrap;fontSize=11;fillColor=#f3f8f5;strokeColor={INK};fontColor={INK};{FONT}'
TEXT = 'shape=text;strokeColor=none;fillColor=none;align=left;spacing=0;'
EDGE = f'html=1;fontSize=10;strokeColor={INK};fontColor={INK};labelBackgroundColor=#ffffff;rounded=0;{FONT}'
TOP = 'align=left;verticalAlign=top;spacingLeft=8;spacingTop=4;'
ACTOR = 'shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;fontStyle=1;whiteSpace=nowrap;'
DIAMOND = 'shape=rhombus;perimeter=rhombusPerimeter;'
START = f'shape=ellipse;perimeter=ellipsePerimeter;aspect=fixed;fillColor={INK};'
END = f'shape=endState;aspect=fixed;fillColor={INK};'
BOX = 'rounded=0;'
FOLDER = f'shape=folder;tabWidth=190;tabHeight=24;tabPosition=left;{TOP}fontStyle=1;fillColor=#fafbfa;strokeColor={ACCENT};'
SHAPES = {
    'class': BOX, 'interface': BOX, 'enum': BOX, 'table': BOX, 'shape': BOX,
    'actor': ACTOR, 'usecase': 'shape=ellipse;perimeter=ellipsePerimeter;spacingLeft=10;spacingRight=10;',
    'boundary': 'container=1;verticalAlign=top;spacingTop=6;fontSize=16;fontStyle=1;fillColor=#fafcfb;',
    'package': FOLDER, 'frame': 'shape=umlFrame;fillColor=none;',
    'title': TEXT+'fontSize=16;fontStyle=1;', 'text': TEXT,
    'note': 'shape=note;size=12;'+TOP+'spacingRight=10;fillColor=#fff8e6;strokeColor=#b08a3e;fontSize=10;',
    'initial': START, 'junction': START, 'activity_initial': START, 'final': END, 'activity_final': END,
    'choice': DIAMOND, 'decision': DIAMOND, 'merge': DIAMOND,
    'state': 'rounded=1;arcSize=18;', 'action': 'rounded=1;arcSize=30;',
    'fork': f'fillColor={INK};', 'join': f'fillColor={INK};',
    'flow_final': 'shape=ellipse;perimeter=ellipsePerimeter;aspect=fixed;fillColor=#ffffff;',
    'accept_event': 'shape=mxgraph.sysml.accEvent;',
    'object_node': BOX, 'object': BOX,
    'partition': 'shape=swimlane;horizontal=1;startSize=36;collapsible=0;swimlaneFillColor=#ffffff;',
    'activation': 'fillColor=#e0ece7;', 'port': 'fillColor=#ffffff;',
    'provided_interface': 'shape=ellipse;perimeter=ellipsePerimeter;aspect=fixed;verticalLabelPosition=bottom;verticalAlign=top;fillColor=#ffffff;',
    'required_interface': 'shape=requiredInterface;fillColor=none;verticalLabelPosition=bottom;verticalAlign=top;',
    'component': 'shape=component;jettyWidth=10;jettyHeight=8;',
    'node': 'shape=cube;size=10;direction=south;', 'artifact': 'shape=note;size=12;',
}
OPEN = 'endArrow=open;endFill=0;'
DEP = 'dashed=1;'+OPEN
TRIANGLE = 'endArrow=block;endFill=0;endSize=12;'
NONE = 'endArrow=none;'
HEADS = {
    'association': NONE, 'line': NONE, 'link': NONE, 'connector': NONE, 'communication_path': NONE,
    'composition': NONE+'startArrow=diamondThin;startFill=1;startSize=14;',
    'aggregation': NONE+'startArrow=diamondThin;startFill=0;startSize=14;',
    'generalization': TRIANGLE, 'realization': 'dashed=1;'+TRIANGLE,
    'dependency': DEP, 'include': DEP, 'extend': DEP, 'fk': DEP,
    'anchor': NONE+'dashed=1;', 'transition': OPEN, 'control_flow': OPEN, 'object_flow': OPEN,
}
MESSAGE = {'sync': 'endArrow=block;endFill=1;', 'self': 'endArrow=block;endFill=1;',
           'async': OPEN, 'reply': DEP, 'create': DEP}


def html(text):
    return escape(str(text), quote=False).replace('\n', '<br>')


def point(parent, xy, role=None):
    return ET.SubElement(parent, 'mxPoint', x=str(xy[0]), y=str(xy[1]), **({'as': role} if role else {}))


def rect(cell, x, y, w, h):
    return ET.SubElement(cell, 'mxGeometry', x=str(x), y=str(y), width=str(w), height=str(h), **{'as': 'geometry'})


def tag(name):
    return f'«{html(name.strip("«»"))}»' if name else ''


class Drawing:
    def __init__(self, diagram, page):
        model = ET.SubElement(diagram, 'mxGraphModel', grid='0', gridSize='10', guides='1', connect='1',
                              page='1', pageScale='1', pageWidth=str(page.width), pageHeight=str(page.height),
                              background='#ffffff', shadow='0')
        self.root = ET.SubElement(model, 'root')
        ET.SubElement(self.root, 'mxCell', id='0')
        ET.SubElement(self.root, 'mxCell', id='1', parent='0')
        self.items = {it['id']: it for it in page.items}
        if len(self.items) != len(page.items):
            raise ValueError(f'Duplicate element ID on {page.name}')

    def vertex(self, cid, value, style, x, y, w, h, parent='1'):
        cell = ET.SubElement(self.root, 'mxCell', id=cid, value=value, style=BASE+style, parent=parent, vertex='1')
        rect(cell, x, y, w, h)
        return cell

    def wire(self, cid, value, style, source=None, target=None, sp=None, tp=None, points=()):
        attrs = dict(id=cid, parent='1', edge='1', value=value, style=EDGE+style)
        if source: attrs['source'] = source
        if target: attrs['target'] = target
        cell = ET.SubElement(self.root, 'mxCell', attrs)
        g = ET.SubElement(cell, 'mxGeometry', relative='1', **{'as':'geometry'})
        if sp: point(g, sp, 'sourcePoint')
        if tp: point(g, tp, 'targetPoint')
        if points:
            arr = ET.SubElement(g, 'Array', {'as':'points'})
            for xy in points: point(arr, xy)
        return cell

    def sequence_element(self, it, x, y, w, h):
        k, cid, m = it['kind'], it['id'], it['meta']
        if k == 'lifeline':
            actor = m.get('actor')
            label = '' if actor else tag(m.get('stereotype', ''))+'<br><b>'+html(m['name'] if ':' in m['name'] else ': '+m['name'])+'</b>'
            style = 'shape=umlLifeline;perimeter=lifelinePerimeter;size=48;container=1;collapsible=0;recursiveResize=0;'
            if actor:
                style += 'participant=umlActor;size=33;'
            self.vertex(cid, label, style, x+(w-24)/2 if actor else x, y, 24 if actor else w, h)
            if actor:
                self.vertex(cid+'.name', html(m['name']), TEXT+'align=center;fontStyle=1;labelBackgroundColor=#ffffff;',
                            (24-w)/2, 34, w, 18, cid)
            return
        self.vertex(cid, html(m['operator']), 'shape=umlFrame;width=48;height=20;fontStyle=1;fillColor=none;'
                    f'strokeColor={ACCENT};fontColor={ACCENT};', x, y, w, h)
        guards = m.get('operands', ())
        positions = m.get('operand_y', [y+h*i/len(guards) for i in range(len(guards))])
        for i, (guard, gy) in enumerate(zip(guards, positions)):
            inset = m['guard_x'] - x
            if i:
                self.wire(f'{cid}.divider{i}', '', f'dashed=1;endArrow=none;strokeColor={ACCENT};',
                          sp=(x, gy), tp=(x+w, gy))
            self.vertex(f'{cid}.guard{i}', '['+html(guard.strip('[]')).replace('\n','<br>')+']', TEXT+'fontStyle=2;fontSize=10;labelBackgroundColor=#ffffff;',
                        x+inset, gy+1, w-inset-5, 18 + 13 * guard.count('\n'))

    def classifier(self, it, x, y, w, h, parent):
        """Native UML header plus an editable member compartment."""
        cid, m = it['id'], it['meta']
        name = html(m['name'])
        if m.get('abstract'): name = '<i>'+name+'</i>'
        stereo = tag(m.get('stereotype') or {'interface':'interface','enum':'enumeration','table':'table'}.get(it['kind'],''))
        heading = (stereo+'<br>' if stereo else '')+'<b>'+name+'</b>'
        sections = [list(map(html,m.get(key,()))) for key in ('attrs','ops')]
        if it['kind']=='table':
            # Rich declarations retain multi-column keys, checks, and SQL comments.
            sections = [section.split('<br>') for section in it['value'].split('<hr>')[1:]]
        sections = [rows for rows in sections if rows]
        if not sections:
            self.vertex(cid, heading, BOX+it['style'], x,y,w,h,parent)
            return
        header, size = (40,12) if it['style'] else (32,10)
        self.vertex(cid,heading,it['style']+'shape=swimlane;horizontal=1;collapsible=0;align=center;verticalAlign=middle;'
                    f'startSize={header};fontSize={size};spacingLeft=0;spacingRight=0;'
                    'swimlaneFillColor=#f5f9f6;',x,y,w,h,parent)
        body = '<hr>'.join('<br>'.join(rows) for rows in sections)
        self.vertex(cid+'.members',body,TEXT+f'fontSize={size};verticalAlign=top;spacingTop=2;spacingLeft=6;spacingRight=6;',
                    0,header,w,h-header,cid)

    def element(self, it):
        cid, k, m = it['id'], it['kind'], it['meta']
        x, y, w, h = (it[a] for a in ('x','y','w','h'))
        parent = it.get('parent') or '1'
        if k in ('lifeline','fragment'):
            self.sequence_element(it, x, y, w, h)
            return
        style, value = SHAPES[k], it['value']
        if parent != '1':
            owner = self.items[parent]
            # Class packages and use-case boundaries use page coordinates; swimlane
            # activities and the integrated communication view use local coordinates.
            if owner['kind']=='boundary' or (owner['kind']=='package' and k in ('class','interface','enum')):
                x -= owner['x']; y -= owner['y']
            if k=='activation' and owner['kind']=='lifeline' and owner['meta'].get('actor'):
                x -= (owner['w']-24)/2
        if k in ('class','enum','interface','table') and (not it['style'] or 'attrs' in m or 'ops' in m or k == 'table'):
            self.classifier(it,x,y,w,h,parent)
            return
        elif k == 'state':
            value = '<b>'+html(m['name'])+'</b>'
            if m.get('body'): value += '<br>'+html(m['body'])
        elif k == 'flow_final':
            value = '×'; style += f'fontSize={int(min(w,h)*.8)};'
        elif k == 'frame' and not value and it['style']:
            style = BOX  # detail panels carry their own editable headings and rows
        elif k == 'package' and not value and it['style']:
            style = BOX  # integrated topology: package heading is a child
        elif k == 'package' and 'dashed=1' in it['style']:
            style = BOX+TOP  # deployment location, not a UML namespace
        elif k in ('package','frame','boundary') and not value:
            value = ' '.join(filter(None,(tag(m.get('stereotype','')), html(m.get('name','')))))
        elif k == 'object' and m.get('actor'):
            # Keep the link anchors at the right edge of the participant slot.
            self.vertex(cid, html(m['name']), ACTOR+'labelPosition=left;align=right;verticalLabelPosition=middle;verticalAlign=middle;spacingRight=8;',
                        x+w-28, y, 28, h, parent)
            return
        elif k == 'object' and not it['style']:
            name = m['name']
            value = tag(m.get('stereotype',''))+'<br><u>'+html(name if ':' in name or m.get('actor') else ': '+name)+'</u>'
        elif k == 'object_node' and m.get('state'):
            value = html(m['name'])+'<br>['+html(m['state'])+']'
        elif k in ('node','component','artifact') and not it['style']:
            value = tag(m.get('stereotype', k))+'<br><b>'+html(m.get('name',value))+'</b>'
            if m.get('body'): value += '<hr>'+html(m['body'])
        elif not value and k in ('title','note','text','action','actor','usecase','object_node','partition',
                                  'port','provided_interface','required_interface'):
            value = html(m.get('text',m.get('name','')))
            if k=='action' and m.get('uc'): value = '<b>'+html(m['uc'])+'</b><br>'+value
        self.vertex(cid, value, style+it['style'], x, y, w, h, parent)

    def relationship(self, it):
        k, cid, m = it['kind'], it['id'], it['meta']
        src, dst = it['source'], it['target']
        value, style = it['value'], it['style']
        if k == 'message':
            mode = m['type']
            style += MESSAGE[mode]+'verticalAlign=bottom;edgeStyle=none;'
            if mode=='self': style += 'align=left;verticalAlign=middle;spacingLeft=6;'
            number = str(m.get('number',''))
            if number and not value.startswith(number+':'): value = html(number)+': '+value
            if mode=='create' and '«create»' not in value: value='«create» '+value
            # Attach calls and replies to execution bars when the interaction
            # supplies both ends; otherwise attach at the exact lifeline time.
            for key, loc, xy, other in (('exit',src,it['sp'],it['tp']),('entry',dst,it['tp'],it['sp'])):
                if not loc or not xy: continue
                obj = self.items[loc]
                execution = m.get('src_execution' if key=='exit' else 'dst_execution')
                if execution:
                    fraction = m.get(key+'_fraction', 1 if key=='exit' else 0)
                    ax = 1 if other and other[0]>=xy[0] else 0
                    if key=='exit': src = execution
                    else: dst = execution
                else:
                    fraction, ax = (xy[1]-obj['y'])/obj['h'], .5
                    if mode=='create' and key=='entry' and other:
                        ax = 0 if other[0]<xy[0] else 1
                style += f'{key}X={ax};{key}Y={fraction};{key}Perimeter=0;'
        else:
            style = HEADS[k]+style
            if k in ('association','composition','aggregation'):
                value = html(m.get('name',value))
                if m.get('navigable'): style += OPEN
                if src and dst and self.items[src]['kind']=='actor' and self.items[dst]['kind']=='usecase':
                    right = int(self.items[src]['x']>self.items[dst]['x'])
                    style += f'entryX={right};entryY=0.5;'
            elif k=='transition':
                value = html(value)
            elif k in ('dependency','extend','include'):
                value = value or html(m.get('name',''))
                stereo = tag(m.get('stereotype', k if k!='dependency' else ''))
                if stereo and stereo not in value: value = stereo+('<br>'+value if value else '')
            elif k in ('control_flow','object_flow') and m.get('guard'):
                value = '['+html(m['guard'].strip('[]'))+']'
            elif k in ('connector','communication_path','fk') and not value:
                value = html(m.get('interface', m.get('name','')))
        e = self.wire(cid, value, style, src, dst, it['sp'], it['tp'], it['points'])
        if k == 'message' and m.get('label_dx'):
            point(e.find('mxGeometry'), (m['label_dx'], 0), 'offset')
        if k == 'link':
            # A relative vertex stays on its connector when participants move.
            for key, label, pos, dx, dy, w, h in m.get('edge_labels', ()):
                style = (f'edgeLabel;html=1;align=left;verticalAlign=middle;spacing=0;whiteSpace=nowrap;'
                         f'fontSize=13;fontFamily=Segoe UI;fontColor={INK};')
                if m.get('usecases'):
                    style += f'align=center;fontSize=12;fontColor={ACCENT};labelBackgroundColor=#ffffff;'
                lab = ET.SubElement(self.root, 'mxCell', id=f'{cid}.{key}', parent=cid, vertex='1',
                                    connectable='0', value=label, style=style)
                g = ET.SubElement(lab, 'mxGeometry', x=str(pos), relative='1', width=str(w),
                                  height=str(h), **{'as':'geometry'})
                point(g, (dx, dy), 'offset')
        if k in ('association','composition','aggregation') and value and any(m.get(key) for key in ('src_mult','dst_mult')):
            e.find('mxGeometry').set('y','12')
        if k not in ('association','composition','aggregation'): return
        for index,(end, pos) in enumerate((('src',-.80),('dst',.80))):
            label = ' '.join(str(t) for t in (m.get(end+'_mult'),m.get(end+'_role')) if t)
            if index < len(it['labels']):
                label0, pos = it['labels'][index]
                label = label or label0
            if not label: continue
            lab = ET.SubElement(self.root, 'mxCell', id=cid+'.'+end, parent=cid, vertex='1', connectable='0',
                                value=html(label), style=f'edgeLabel;html=1;fontSize=10;fontColor={INK};{FONT}resizable=0;'
                                'verticalAlign=middle;align=center;labelBackgroundColor=#ffffff;')
            ET.SubElement(lab,'mxGeometry',x=str(pos),y='-10',relative='1',**{'as':'geometry'})

    def build(self, page):
        # Containers precede their children; wires are last so connections to nested
        # items resolve. Unfilled interaction frames sit above the lifeline stems.
        if any(i['kind']=='lifeline' for i in page.items) and not any(i['kind']=='title' for i in page.items):
            self.vertex('seq.title',html(page.name),SHAPES['title'],20,4,page.width-40,28)
        for it in page.items:
            if 'source' not in it: self.element(it)
        for it in page.items:
            if 'source' in it: self.relationship(it)


def write_drawio(path, pages):
    path = Path(path)
    root = ET.Element('mxfile', host='app.diagrams.net', agent='Archery Recorder', compressed='false')
    for n,page in enumerate(pages,1):
        diagram = ET.SubElement(root,'diagram',id=f'page-{n}',name=page.name)
        Drawing(diagram,page).build(page)
    path.parent.mkdir(parents=True,exist_ok=True)
    ET.indent(root)
    ET.ElementTree(root).write(path, encoding='utf-8', xml_declaration=True)
    return path


def export_png(source, index, output):
    if not DRAWIO.is_file():
        raise FileNotFoundError(f'draw.io CLI not found: {DRAWIO}. Set DRAWIO_EXE.')
    # Large canvases can be silently clipped in either dimension by draw.io.
    model = ET.parse(source).getroot().findall('diagram')[index].find('mxGraphModel')
    width, height = (float(model.get(key, 0)) if model is not None else 0 for key in ('pageWidth', 'pageHeight'))
    scale = 1 if max(width, height) > 4000 or width * height > 8_000_000 else 2
    # A distinct output path prevents accepting stale PNGs when Electron exits
    # successfully without rendering. Keep the last good preview on failure.
    with tempfile.TemporaryDirectory(dir=output.parent) as work:
        target = Path(work)/'preview.png'
        subprocess.run([str(DRAWIO),'-x','-f','png','-s',str(scale),'-b','12','-p',str(index+1),
                        '-o',str(target.resolve()),str(source.resolve())],check=True)
        with target.open('rb') as f:
            if f.read(8)!=b'\x89PNG\r\n\x1a\n': raise ValueError(f'Invalid PNG: {source}, page {index+1}')
        target.replace(output)


def write(stem, page, png=True):
    """Single-page entry point used by the static-analysis generator."""
    src = write_drawio(Path(stem).with_suffix('.drawio'), [page])
    if png: export_png(src,0,src.with_suffix('.png'))
    return src
