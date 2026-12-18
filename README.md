# Archery Recorder

Requirements, analysis, and design of a results recording system for a regional archery tournament with about 100 athletes. SWD392 course project, Group 4. The method is COMET with UML.

## Documents

| # | Document | Content |
|---|---|---|
| 00 | [Brief traceability](docs/00-brief-traceability.md) | [Responsibilities by member (M1–M5)](docs/00-brief-traceability.md#use-case-ownership), brief items and use case traceability |
| 01 | [Business requirements](docs/01-business-requirements.md) | Stakeholders, objectives, scope, business process |
| 02 | [Software requirements specification](docs/02-software-requirements.md) | Actors, use cases, business rules, interfaces, NFRs |
| 03 | [Analysis model](docs/03-analysis-model.md) | Static model, interactions, statecharts |
| 04 | [Architecture and detailed design](docs/04-architecture-design.md) | Architecture, design decisions, evaluation, class specifications, database, PIM/PSM |
| 05 | [User interface design](docs/05-user-interface-design.md) | [Screen flow](diagrams/design/screen-flow.drawio), twelve mockups, exceptions and permissions, [Figma components](https://www.figma.com/design/ArXyxVt0KNvtNfccux02TM/Archery-Recorder?node-id=1286391015-2) |

The original assignment is in [docs/brief/project-brief.md](docs/brief/project-brief.md).

## Layout

```
docs/                     documents 00–05, brief/
figma/                    editable Figma file, screen exports, offline prototype preview
diagrams/
  requirements/           use case, business process
  analysis/               context, classes, sequence/, communication/, state/
  design/                 architecture, design classes, design sequences, components, deployment, database schema, screen flow
tools/                    Python diagram generators, draw.io exporter, RDS builder (build_rds, rds_markdown, rds_word), tests
```

## Diagrams

Each draw.io file has a PNG preview beside it; multi-page files get one PNG per page, named `-p1`, `-p2`, and so on. The generators in `tools/` are the source, a rebuild overwrites generated files, and only files listed in `diagrams/.generated` are deleted.

All tools require Python 3.10 or later. Diagrams also need draw.io Desktop; set `DRAWIO_EXE` if draw.io is not at `%LOCALAPPDATA%\Programs\draw.io\draw.io.exe`. The tests need neither draw.io nor Word.

```
python tools/build_all.py
python -m unittest discover -s tools
```

## RDS document

`rds/G4-Archery-Recorder-RDS.docx` and `.pdf` are built from `docs/` into the course template (`rds/template-from-sample.docx`, not published; supply your own copy) with Microsoft Word on Windows (`pip install python-docx pywin32`) or Word for Mac through AppleScript (`pip install python-docx Pillow`; the Mac build does not re-split long tables). The public copy has no student IDs. To build the submission copy, add a gitignored `tools/members_local.py` with `IDS = {'Full name': 'student ID'}` and run with `ARS_PRIVATE=1`; output goes to `rds/private/`.

```
python tools/build_rds.py
```
