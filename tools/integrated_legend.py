"""Write the per-link message table for the integrated communication diagram into docs/04.

The diagram itself is edited by hand in draw.io; this table is generated from the same interactions
as every other diagram. Run after changing a use case's messages: python3 tools/integrated_legend.py
"""
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
from build_communication import project  # noqa: E402
from build_sequences import SEQ  # noqa: E402

DOC = Path(__file__).resolve().parents[1] / 'docs/04-architecture-design.md'
HEADER = '| Link | Messages by use case (→ from the first object to the second) |'
ANCHOR = 'Figure 1. Integrated communication diagram'


def rows():
    """{(A, B): {uc: ['→ n name', ...]}} with A, B in alphabetical order."""
    table = defaultdict(lambda: defaultdict(list))
    for uc, (_, parts, steps) in sorted(SEQ.items()):
        names = {k: n for k, n, _ in parts}
        for (a, b), sent in project(steps)[1].items():
            pair = tuple(sorted((names[a], names[b])))
            for src, kind, message, _ in sent:
                number, body = message.split(': ', 1)
                body = {'r': 'return ', 'a': '«signal» ', 'c': '«create» '}.get(kind, '') + body
                table[pair][uc].append(f"{'→' if names[src] == pair[0] else '←'} {number} {body}")
    return table


def markdown():
    lines = [HEADER, '|---|---|']
    for (a, b), by_uc in sorted(rows().items()):
        messages = ' · '.join(f'**{uc}**: ' + '; '.join(m) for uc, m in sorted(by_uc.items()))
        lines.append(f'| :{a} — :{b} | {messages} |')
    return '\n'.join(lines) + '\n'


def main():
    text = DOC.read_text(encoding='utf-8')
    old = re.compile(re.escape(HEADER) + r'\n(?:\|.*\n)+')
    if old.search(text):
        text = old.sub(lambda _: markdown(), text, count=1)
    else:
        start = text.index(ANCHOR)
        end = text.index('\n\n', start) + 2
        text = text[:end] + markdown() + '\n' + text[end:]
    DOC.write_text(text, encoding='utf-8')
    print(f'{len(rows())} links written to {DOC.name}')


if __name__ == '__main__':
    main()
