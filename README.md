# Awesome AI Tools for PCB

A working index of AI-assisted tools and research for board-level electronics design.

<!-- Generated from data/tools.yaml. Edit that file, not this one. -->

An MCP server that edits a KiCad board has a different risk profile from a datasheet reviewer or a research benchmark. This list keeps those differences visible: where a tool runs, which ECAD files it supports, and whether it can change a design.

**Scope:** board-level schematics, PCB layout, verification, sourcing, and manufacturing. Code-first EDA is included when it provides a practical base for agent workflows. IC/RTL/HLS research and general PCB software without an AI or agent connection belong elsewhere.

Inclusion is not an endorsement. Product capabilities are summarized from the linked primary sources; test them on your own boards.

## Contents

- [KiCad MCP servers and agent skills](#kicad-mcp-servers-and-agent-skills)
- [PCB design platforms](#pcb-design-platforms)
- [Benchmarks and research](#benchmarks-and-research)
- [Before an agent touches a board](#before-an-agent-touches-a-board)
- [Contributing](#contributing)

## KiCad MCP servers and agent skills

For KiCad work, start with the write model. Read-only review, an explicit write profile, and unrestricted file edits are not interchangeable.

| Project | Area | Runs | ECAD | Design writes | What it does | License |
| --- | --- | --- | --- | --- | --- | --- |
| [KiCAD-MCP-Server](https://github.com/mixelpixx/KiCAD-MCP-Server) | MCP servers | Local-first | KiCad 9, KiCad 10 | Direct write | MCP server covering schematic edits, placement, routing, DRC/ERC, library creation, JLCPCB lookup, Freerouting, and manufacturing exports. | MIT |
| [Seeed KiCad MCP Server](https://github.com/Seeed-Studio/kicad-mcp-server) | MCP servers | Local-first | KiCad 8, KiCad 9, KiCad 10 | Direct write | Analysis-focused MCP server with pin-level netlist tracing, headless ERC/DRC, PCB inspection, PartReel lookup, and hardware-test code generation. | MIT |
| [KiCad MCP Pro](https://github.com/oaslananka/kicad-mcp-pro) | MCP servers | Cloud / self-hosted | KiCad 10 | Human-gated | MCP server with a read-only default profile, controlled build edits, ERC/DRC, DFM, BOM analysis, and human-gated manufacturing handoff. | AGPL-3.0-only |
| [kicad-mcp](https://github.com/lamaalrajih/kicad-mcp) | MCP servers | Local-first | KiCad 9 | Read-only | Python MCP server for project discovery, schematic and PCB analysis, netlist extraction, BOM export, DRC history, visualization, and circuit-pattern recognition. | MIT |
| [kicad-mcp-python](https://github.com/Finerestaurant/kicad-mcp-python) | MCP servers | Local-first | KiCad | Direct write | Early IPC-based MCP server for creating and changing PCB objects, with before-and-after board screenshots for action verification. | Not stated |
| [kicad-happy](https://github.com/aklofas/kicad-happy) | Agent skills | Local-first | KiCad 5–10 | Read-only | Eleven agent skills and standalone analyzers for schematic, PCB, and Gerber review, datasheets, SPICE, EMC, sourcing, and fabrication-release checks. | MIT |
| [KiStack](https://github.com/BackplaneWorks/kistack) | Agent skills | Local-first | KiCad | Direct write | KiCad skills for schematic editing, symbol and footprint work, placement, routing, BOM decisions, ERC/DRC, fabrication exports, and Gerber review. | MIT + logo restriction |

**Notes from the documentation**

- **KiCAD-MCP-Server:** Write access is available from the start. Use a project copy or a disposable branch until you trust the workflow.
- **Seeed KiCad MCP Server:** Schematic editing is experimental and writes files directly. Upstream recommends the server mainly for analysis, validation, and code generation.
- **KiCad MCP Pro:** SI/PI, EMC, and thermal checks are documented as first-order estimates, not field-solver results or manufacturing sign-off.
- **kicad-mcp:** The documentation targets KiCad 9+ and centers on inspection and analysis rather than design editing.
- **kicad-mcp-python:** Schematic support is listed as future work. Setup requires building the kicad-python submodule and running KiCad's IPC server.
- **kicad-happy:** The project distinguishes regression coverage from correctness. Review findings still need datasheet and design-intent checks.
- **KiStack:** The skills edit live projects through KiCad IPC and kicad-cli. No tested KiCad version matrix is stated; check each skill against your setup.

## PCB design platforms

These tools cover different parts of the flow. A code-first compiler, a layout engine, and a requirements-to-schematic service should not be compared on feature count alone.

| Project | Area | Runs | ECAD | Design writes | What it does | License |
| --- | --- | --- | --- | --- | --- | --- |
| [atopile](https://github.com/atopile/atopile) | Code-first EDA | Local-first | KiCad, Standalone | Human-gated | Hardware-as-code language and compiler with reusable modules, electrical constraints, parametric component selection, validation, and KiCad layout integration. | MIT |
| [tscircuit](https://github.com/tscircuit/tscircuit) | Code-first EDA | Local-first | Standalone, KiCad | Human-gated | TypeScript and React framework for version-controlled circuits, with schematic and PCB previews, 3D views, a registry, autorouting, and manufacturing exports. | MIT |
| [JITX](https://www.jitx.com/) | Code-first EDA | Cloud / self-hosted | Standalone, Altium, KiCad | Human-gated | Local Python design platform where an approved coding assistant edits inspectable design code and JITX generates schematics, geometry, routing, and HFSS validation loops. | Proprietary |
| [Quilter](https://www.quilter.ai/) | Layout and routing | Cloud / self-hosted | Altium, KiCad, OrCAD/Allegro, Xpedition | Autonomous | Physics-driven layout service that generates placement and routing candidates from an existing ECAD project, with cloud and self-hosted deployment options. | Proprietary |
| [DeepPCB](https://deeppcb.com/) | Layout and routing | Cloud / self-hosted | Altium, KiCad, EasyEDA, Zuken, Specctra DSN | Autonomous | Reinforcement-learning router for placed boards, with a natural-language setup checker and plugins, file upload, MCP, and enterprise deployment options. | Proprietary |
| [Cadence Allegro X AI](https://www.cadence.com/en_US/home/tools/pcb-design-and-analysis/allegro-x-ai.html) | Layout and routing | Cloud | OrCAD/Allegro | Human-gated | Generative layout technology inside Allegro X for component placement, power and ground pours, critical-net routing, and design-space exploration. | Proprietary |
| [Circuit Mind](https://www.circuitmind.io/platform) | Schematic and verification | Cloud / self-hosted | Altium, OrCAD/Allegro, Xpedition | Human-gated | ACE generates schematics, BOMs, and engineering analyses; AVE reviews existing schematics against datasheets; ELIXIR creates library entries from datasheets. | Proprietary |
| [CELUS](https://www.celus.io/) | Schematic and verification | Cloud | Altium, KiCad, OrCAD/Allegro, Xpedition, Fusion, EasyEDA | Human-gated | Requirements-to-reference-schematic platform built around reusable circuit blocks, with sourced BOMs and project handoff to several ECAD tools. | Proprietary |
| [Flux](https://www.flux.ai/p/circuit-board-design-software) | Schematic and verification | Cloud | Standalone, KiCad, Altium, OrCAD/Allegro | Human-gated | Browser-based ECAD with an AI engineer for requirements, parts, schematics, layout, routing, simulation, design review, and manufacturing outputs. | Proprietary |
| [ProtoFlow](https://www.protoflow.ai/protoflow) | Schematic and verification | Local-first | Standalone, KiCad, Altium, EAGLE | Human-gated | Local-first desktop EDA for AI-assisted drafting, schematic capture, PCB layout, autorouting, SPICE, and manufacturing files, with KiCad import and export. | Proprietary |
| [AllSpice DRCY](https://allspice.io/drcy) | Schematic and verification | Cloud / self-hosted | Altium, KiCad, OrCAD/Allegro, DxDesigner | Read-only | First-pass schematic review agent that checks native design data against component datasheets and links findings to schematic locations and source pages. | Proprietary |

**Notes from the documentation**

- **atopile:** This is a code-first toolchain. An AI coding assistant is optional, not a requirement for using it.
- **tscircuit:** Autorouting and automatic placement remain under development; explicit component placement is still common.
- **JITX:** Aimed at code-first and high-frequency workflows. HFSS validation requires a suitable Ansys setup and licenses.
- **Quilter:** It does not generate schematics. Length matching and blind/buried vias are listed as in development, and RF nets should be pre-routed.
- **DeepPCB:** It starts from a placed board. Route critical nets first and inspect the returned design before release.
- **Cadence Allegro X AI:** Relevant to teams already using Cadence Allegro X; it is not a standalone or KiCad routing tool.
- **Circuit Mind:** The platform focuses on architecture, schematics, libraries, and verification rather than PCB placement and routing.
- **CELUS:** PCB placement, routing, simulation, firmware, and manufacturing outputs remain in your downstream tools.
- **Flux:** Cloud-based. Treat generated designs and review findings as drafts to inspect, not manufacturing sign-off.
- **ProtoFlow:** Generated schematics are first drafts. Engineers still need to review datasheets, DRC/ERC results, and fabrication outputs.
- **AllSpice DRCY:** Reviews schematics only—no layout, footprint, impedance, or DFM review—and findings can require triage.

## Benchmarks and research

Board-specific evaluation is still young. Note the input, output, and success metric before treating a result as evidence of design competence.

- [SCHetch](https://arxiv.org/abs/2612.19037) — Benchmark evaluating vision-language models on reconstructing editable, netlist-verified KiCad schematics from reference images. **Limit:** Reconstruction from images does not establish that a model can design a new, manufacturable board.
- [pcbGPT](https://arxiv.org/abs/2606.01188) — Grounded natural-language schematic synthesis using a Python circuit DSL, component search, datasheet knowledge, deterministic checks, and semantic validation. **Limit:** The authors position outputs as reviewable first drafts, not replacements for expert review; evaluation covers 20 tasks.
- [PCBSchemaGen](https://arxiv.org/abs/2602.00510) — Reward-guided LLM code synthesis for PCB schematics, with structured verification and benchmark suites using real component packages and pin constraints. **Limit:** Results are benchmark-specific. Structured verification does not replace physical testing or expert design review.
- [CircuitLM](https://arxiv.org/abs/2601.04505) — Multi-agent pipeline turning natural-language prompts into CircuitJSON schematics, evaluated with deterministic ERC and a separate LLM judge. **Limit:** Outputs are CircuitJSON rather than native ECAD. The paper describes public code and data as forthcoming.
- [PCB-QA](https://arxiv.org/abs/2606.23704) — Dataset of 480 manually written PCB question-answer pairs covering connectivity, datasheets, and SPICE behavior across eight open KiCad projects. **Limit:** Useful for testing interpretation, not as proof of design-generation ability; the binary questions have a class imbalance.
- [SchGen](https://arxiv.org/abs/2605.30345) — PCB schematic generation from natural-language requests using semantic-grounded code representations and structured evaluation. **Limit:** The work concerns schematic representations, not a validated PCB layout or manufacturing flow.

## Before an agent touches a board

1. **Keep a recoverable original.** Work on a copy or a version-controlled branch. Direct file writes can conflict with an open ECAD session.
2. **Check the exact part, not just the symbol.** Confirm the manufacturer part number, pin mapping, footprint, ratings, and revision against the current datasheet.
3. **Separate valid files from valid engineering.** A project that opens and passes ERC/DRC can still contain wrong feedback values, missing support parts, or an unsuitable topology.
4. **Review the layout beyond DRC.** Look at return paths, current loops, connector placement, thermal paths, differential pairs, impedance, and the fabricator's actual capabilities.
5. **Re-run checks in the ECAD tool you trust.** Compare the netlist and design diff after an agent edit. Do not treat a model's own review as independent verification.
6. **Keep release human-gated.** Inspect Gerbers, drill files, BOM, placement files, and assembly notes before ordering. Bench-test the result.

## Related lists

- [awesome-kicad-projects](https://github.com/way2pramil/awesome-kicad-projects) — open-source KiCad boards for testing and study.
- [awesome-pcb-workflow](https://github.com/piyushbag/awesome-pcb-workflow) — general open-source PCB workflows and utilities.
- [Awesome-LLM4EDA](https://github.com/Thinklab-SJTU/Awesome-LLM4EDA) — IC, RTL, verification, and silicon-focused research.

## Contributing

Suggest a correction or add a project through `data/tools.yaml`. Read [CONTRIBUTING.md](CONTRIBUTING.md), then run:

```bash
python -m pip install -r requirements.txt
python scripts/build.py --write-readme --out dist
python scripts/build.py --check
```

Specific corrections and documented limitations are especially welcome. Popularity alone is not an inclusion criterion.

---

Maintained by [Pramil](https://github.com/way2pramil). 24 entries; sources last checked through 2026-12-17. Content is available under [CC BY 4.0](LICENSE).
