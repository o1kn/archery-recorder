"""Read the English Markdown sources into sections, tables, use cases and numbered figures."""
from dataclasses import dataclass
from pathlib import Path
import re

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'
HEADING = re.compile(r'^(#{1,6}) (.+)$')
IMAGE = re.compile(r'^!\[([^]]*)\]\(([^)]+)\)$')
LINK = re.compile(r'\[([^\]]+)\]\(([^)]+)\)')
FIG_REF = re.compile(r'\b(Figures? )(\d+[a-z]?)\b(?:(–| and )(\d+[a-z]?)\b)?')
FIG = re.compile(r'^Figure\s+([\d]+[a-zA-Z]?(?:[.\-][\da-zA-Z]+)*)\.\s+(.*)')
UC_FIELDS = ('Owner', 'Primary actor', 'Secondary actors', 'Description', 'Trigger', 'Preconditions',
             'Postconditions', 'Normal flow', 'Alternative flows', 'Exceptions', 'Priority', 'Business rules')


@dataclass
class Section:
    title: str
    level: int
    lines: list


@dataclass
class Figure:
    alt: str
    path: Path
    source_number: str
    caption: str
    label: str = ''


class Source:
    def __init__(self, prefix):
        self.path, = DOCS.glob(prefix + '-*.md')
        self.sections = []
        self.figures = {}
        self.link_labels = {}
        lines = self.path.read_text(encoding='utf-8-sig').splitlines()
        for i, raw in enumerate(lines):
            line = raw.strip()
            if m := HEADING.fullmatch(line):
                self.sections.append(Section(m[2], len(m[1]), []))
            elif not line.startswith('Use case traceability across documents:'):  # Markdown navigation only
                self.sections[-1].lines.append(line)
            if m := IMAGE.fullmatch(line):
                following = next((s.strip() for s in lines[i+1:] if s.strip()), '')
                caption = FIG.fullmatch(following)
                if not caption:
                    raise ValueError(f'{self.path.name}: missing caption for {m[2]}')
                body = LINK.sub(r'\1', re.sub(r'\s*\[Open image\]\([^)]*\)\.?$', '', caption[2])).rstrip('. ·')
                self.figures[line] = Figure(m[1], (self.path.parent / m[2]).resolve(), caption[1], body)

    def get(self, title):
        hits = [s for s in self.sections if s.title.casefold() == title.casefold()]
        if len(hits) != 1:
            raise ValueError(f'{self.path.name}: expected one {title!r}, found {len(hits)}')
        return hits[0]

    def children(self, title):
        parent = self.get(title)
        result = []
        for section in self.sections[self.sections.index(parent)+1:]:
            if section.level <= parent.level:
                break
            result.append(section)
        return result

    def refs(self, text):
        if self.link_labels and '](' in text:
            text = LINK.sub(lambda m: self.link_labels.get(m[2], m[0]), text)
        if 'Figure' not in text:
            return text
        labels = {f.source_number: f.label for f in self.figures.values()}

        def renumber(match):
            prefix, first, separator, last = match.groups()
            if separator == '–':
                separator = ' to '
            return prefix + labels[first] + (separator + labels[last] if last else '')

        return FIG_REF.sub(renumber, text)


def table_rows(lines):
    rows = []
    for line in lines:
        if not line.startswith('|'):
            continue
        fields = [c.strip().replace('\\|', '|') for c in re.split(r'(?<!\\)\|', line.strip('|'))]
        if not all(re.fullmatch(r':?-{3,}:?', c) for c in fields):
            rows.append(fields)
    if not rows or any(len(r) != len(rows[0]) for r in rows):
        raise ValueError(f'Malformed or missing table: {rows[:1]}')
    return rows


def use_case(section):
    fields = {}
    for key, value in table_rows(section.lines)[1:]:
        key = key.strip('*')
        if key in UC_FIELDS:
            fields[key] = [v.strip() for v in value.split('<br>') if v.strip()]
    if set(fields) != set(UC_FIELDS):
        raise ValueError(f'{section.title}: missing or unknown fields {set(UC_FIELDS) ^ set(fields)}')
    return fields


def figures_in(source, section):
    return [source.figures[l] for l in section.lines if l in source.figures]


def wide_image(fig):
    with Image.open(fig.path) as im:
        return im.width/im.height >= 1.30 or 'entity-classes' in fig.path.name


def assign_labels(sources, part):
    for i, fig in enumerate(sources, 1):
        if fig.label:
            raise ValueError(f'Duplicate RDS figure: {fig.path}')
        fig.label = f'{part}-{i}'
