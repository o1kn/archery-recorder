"""Build the editable draw.io groups and export a PNG per page."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
import build_communication
import build_design
import build_design_sequences
import build_models
import build_process
import build_sequences
import build_static
import build_usecase
import screen_flow
from drawio_writer import write_drawio, export_png

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT/'diagrams/.generated'
MODULES = (build_usecase, build_process, build_static, build_models,
           build_sequences, build_communication, build_design, build_design_sequences,
           screen_flow)


def prune(manifest, outputs):
    """Delete files the previous build generated but this build did not; record this build's outputs.

    Only paths listed in the manifest are owned by the pipeline, so hand-saved diagrams are never touched."""
    base = manifest.parent
    previous = set(filter(None, manifest.read_text(encoding='utf-8').splitlines())) if manifest.is_file() else set()
    current = {p.relative_to(base).as_posix() for p in outputs}
    for rel in sorted(previous - current):
        (base/rel).unlink(missing_ok=True)
        print('Removed obsolete output:', rel)
    manifest.write_text('\n'.join(sorted(current)) + '\n', encoding='utf-8')


def validate(source, pages):
    diagrams = ET.parse(source).getroot().findall('diagram')
    if [d.get('name') for d in diagrams] != [p.name for p in pages]:
        raise ValueError(f'Unexpected pages in {source}')
    for diagram in diagrams:
        root = diagram.find('mxGraphModel/root')
        ids = {el.get('id') for el in root}
        if None in ids or len(ids) != len(root) or not {'0','1'} <= ids:
            raise ValueError(f'Duplicate or missing cell identifiers in {source}: {diagram.get("name")}')
        for cell in root.iter('mxCell'):
            for key in ('source','target','parent'):
                if key in cell.attrib and cell.get(key) not in ids:
                    raise ValueError(f'{source}: {cell.get("id")} has unresolved {key}={cell.get(key)}')


def main():
    outputs = set()
    for module in MODULES:
        for stem, pages in module.build():
            source = write_drawio(stem.with_suffix('.drawio'), pages)
            validate(source, pages)
            outputs.add(source)
            print(source.relative_to(ROOT), flush=True)
            for i in range(len(pages)):
                suffix = '' if len(pages)==1 else f'-p{i+1}'
                output = stem.with_name(stem.name+suffix+'.png')
                export_png(source,i,output)
                outputs.add(output)
                print(output.relative_to(ROOT), flush=True)
    prune(MANIFEST, outputs)


if __name__ == '__main__':
    main()
