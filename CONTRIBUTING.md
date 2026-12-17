# Contributing

Corrections are as useful as new entries. If a tool drops KiCad support, changes its deployment model, or documents a new limitation, please update the row.

## What belongs

A project should do at least one of these for board-level electronics:

- connect an assistant to schematic or PCB work;
- generate or review schematics, layouts, libraries, BOMs, or manufacturing data;
- provide a code-first design workflow suited to agent editing;
- publish a board-level dataset, benchmark, or research method with inspectable results.

Do not add IC/RTL/HLS-only work, generic ECAD without an AI or agent connection, affiliate pages, or products with no public primary source.

## Add or correct an entry

1. Edit `data/tools.yaml`. One entry belongs in exactly one category.
2. Link to the official repository, product documentation, or paper—not a roundup or marketplace mirror.
3. Write a summary that says what the tool actually does. Avoid speed claims, superlatives, and copied taglines.
4. Add a specific `caveat`. Useful examples are experimental write support, a limited input format, a cloud requirement, or a documented gap between DRC and design correctness.
5. Use the exact software license when it is public. Use `Proprietary` for closed commercial products and `Not stated` when a repository has no clear license. Free usage is not an open-source license.
6. Set `verified` to the date you checked the primary source, using `YYYY-MM-DD`.
7. Rebuild and check the repository:

```bash
python -m pip install -r requirements.txt
python scripts/build.py --write-readme --out dist
python scripts/build.py --check
```

`README.md`, `dist/tools.json`, and the comparison tables are generated. Do not edit them independently.

## Field guide

- `hosting`: `local-first`, `cloud`, `hybrid-self-host`, or `research`.
- `engine`: `llm-mcp`, `deterministic-hybrid`, `physics-rl`, `code-first`, or `benchmark-paper`.
- `edit_safety`: `read-only`, `human-gated`, `direct-write`, `autonomous`, or `n/a` for papers.
- `ecad`: versions and formats documented by the project. Do not infer compatibility from a vendor's marketing category.
- `stages`: use the controlled values accepted by `scripts/build.py`.

A listing does not mean the maintainer has benchmarked or endorsed the project. Claims should remain traceable to the linked source.

Maintained by [Pramil](https://github.com/way2pramil).
