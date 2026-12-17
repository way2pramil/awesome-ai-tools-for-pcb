#!/usr/bin/env python3
"""Validate the catalog, generate README.md, and build the static directory."""

from __future__ import annotations

import argparse
from datetime import date
import json
from pathlib import Path
import re
import shutil
import sys
from typing import Any
from urllib.parse import urlparse

import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "tools.yaml"
SITE_DIR = ROOT / "site"
README_FILE = ROOT / "README.md"

CATEGORIES = [
    ("mcp-servers", "MCP servers", "Model Context Protocol servers that connect an assistant to ECAD projects."),
    ("agent-skills", "Agent skills", "Skill packs and analysis harnesses for coding agents."),
    ("code-first-eda", "Code-first EDA", "Textual design toolchains that fit code review, version control, and agent workflows."),
    ("layout-routing", "Layout and routing", "Systems that automate PCB placement, copper pours, or routing."),
    ("schematic-verification", "Schematic and verification", "Design generation, datasheet work, schematic review, and BOM platforms."),
    ("benchmarks-papers", "Benchmarks and papers", "Board-level research, datasets, and evaluation methods."),
]

CATEGORY_MAP = {item[0]: item[1] for item in CATEGORIES}
VALID_HOSTING = {"local-first", "cloud", "hybrid-self-host", "research"}
VALID_ENGINES = {"deterministic-hybrid", "llm-mcp", "physics-rl", "code-first", "benchmark-paper"}
VALID_SAFETY = {"read-only", "human-gated", "direct-write", "autonomous", "n/a"}
VALID_STAGES = {
    "architecture", "datasheet", "library", "schematic", "netlist", "layout",
    "placement", "routing", "drc-erc", "si-pi", "emc", "dfm", "simulation",
    "bom", "sourcing", "constraints", "codegen", "fab-export", "fab-docs", "review",
}
REQUIRED_FIELDS = {
    "id", "name", "url", "category", "hosting", "engine", "ecad",
    "edit_safety", "stages", "license", "summary", "caveat", "verified",
}

LABELS = {
    "local-first": "Local-first",
    "cloud": "Cloud",
    "hybrid-self-host": "Cloud / self-hosted",
    "research": "Research",
    "deterministic-hybrid": "Deterministic + AI",
    "llm-mcp": "LLM / MCP",
    "physics-rl": "Physics / ML",
    "code-first": "Code-first",
    "benchmark-paper": "Benchmark / paper",
    "read-only": "Read-only",
    "human-gated": "Human-gated",
    "direct-write": "Direct write",
    "autonomous": "Autonomous",
    "n/a": "N/A",
}

STAGE_LABELS = {
    "architecture": "Architecture",
    "datasheet": "Datasheets",
    "library": "Libraries",
    "schematic": "Schematic",
    "netlist": "Netlist",
    "layout": "PCB layout",
    "placement": "Placement",
    "routing": "Routing",
    "drc-erc": "DRC / ERC",
    "si-pi": "SI / PI",
    "emc": "EMC",
    "dfm": "DFM",
    "simulation": "Simulation",
    "bom": "BOM",
    "sourcing": "Sourcing",
    "constraints": "Constraints",
    "codegen": "Code generation",
    "fab-export": "Fab exports",
    "fab-docs": "Fab documentation",
    "review": "Review",
}


def load_and_validate() -> list[dict[str, Any]]:
    raw = yaml.safe_load(DATA_FILE.read_text(encoding="utf-8"))
    if not isinstance(raw, dict) or not isinstance(raw.get("tools"), list):
        raise ValueError("data/tools.yaml must contain a top-level 'tools' list")

    errors: list[str] = []
    seen_ids: set[str] = set()
    seen_urls: set[str] = set()
    tools: list[dict[str, Any]] = raw["tools"]

    for index, item in enumerate(tools):
        if not isinstance(item, dict):
            errors.append(f"tools[{index}]: entry must be a mapping")
            continue

        entry_id = str(item.get("id", f"index-{index}"))
        prefix = f"tools[{index}] ({entry_id})"
        missing = REQUIRED_FIELDS - set(item)
        unknown = set(item) - REQUIRED_FIELDS
        if missing:
            errors.append(f"{prefix}: missing fields {sorted(missing)}")
        if unknown:
            errors.append(f"{prefix}: unknown fields {sorted(unknown)}")
        if missing:
            continue

        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", entry_id):
            errors.append(f"{prefix}: id must be lowercase kebab-case")
        if entry_id in seen_ids:
            errors.append(f"{prefix}: duplicate id")
        seen_ids.add(entry_id)

        if not isinstance(item["name"], str) or not item["name"].strip():
            errors.append(f"{prefix}: name must be a non-empty string")

        url = str(item["url"])
        parsed = urlparse(url)
        if parsed.scheme != "https" or not parsed.netloc:
            errors.append(f"{prefix}: url must be an absolute HTTPS URL")
        if url in seen_urls:
            errors.append(f"{prefix}: duplicate url")
        seen_urls.add(url)

        for field, valid in (
            ("category", set(CATEGORY_MAP)),
            ("hosting", VALID_HOSTING),
            ("engine", VALID_ENGINES),
            ("edit_safety", VALID_SAFETY),
        ):
            if item[field] not in valid:
                errors.append(f"{prefix}: invalid {field} '{item[field]}'")

        for field in ("ecad", "stages"):
            value = item[field]
            if not isinstance(value, list) or not value or not all(isinstance(v, str) and v for v in value):
                errors.append(f"{prefix}: {field} must be a non-empty list of strings")
            elif len(value) != len(set(value)):
                errors.append(f"{prefix}: {field} contains duplicates")

        if isinstance(item["stages"], list):
            invalid_stages = set(item["stages"]) - VALID_STAGES
            if invalid_stages:
                errors.append(f"{prefix}: invalid stages {sorted(invalid_stages)}")

        for field in ("summary", "caveat"):
            value = item[field]
            if not isinstance(value, str) or not 30 <= len(value) <= 320:
                errors.append(f"{prefix}: {field} must contain 30–320 characters")
            elif not value.endswith((".", "!")):
                errors.append(f"{prefix}: {field} must end with a period")

        try:
            date.fromisoformat(str(item["verified"]))
        except ValueError:
            errors.append(f"{prefix}: verified must use YYYY-MM-DD")

    if errors:
        raise ValueError("Validation failed:\n  - " + "\n  - ".join(errors))
    return tools


def cell(value: Any) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ").strip()


def project_link(tool: dict[str, Any]) -> str:
    return f"[{cell(tool['name'])}]({tool['url']})"


def render_notes(tools: list[dict[str, Any]]) -> list[str]:
    lines = ["**Notes from the documentation**", ""]
    for tool in tools:
        lines.append(f"- **{tool['name']}:** {tool['caveat']}")
    lines.append("")
    return lines


def render_matrix(tools: list[dict[str, Any]], include_type: bool) -> list[str]:
    if include_type:
        header = "| Project | Area | Runs | ECAD | Design writes | What it does | License |"
        divider = "| --- | --- | --- | --- | --- | --- | --- |"
    else:
        header = "| Project | Runs | ECAD | Design writes | What it does | License |"
        divider = "| --- | --- | --- | --- | --- | --- |"

    lines = [header, divider]
    for tool in tools:
        fields = [project_link(tool)]
        if include_type:
            fields.append(CATEGORY_MAP[tool["category"]])
        fields.extend([
            LABELS[tool["hosting"]],
            ", ".join(tool["ecad"]),
            LABELS[tool["edit_safety"]],
            tool["summary"],
            tool["license"],
        ])
        lines.append("| " + " | ".join(cell(field) for field in fields) + " |")
    lines.append("")
    return lines


def render_readme(tools: list[dict[str, Any]]) -> str:
    agent_tools = [t for t in tools if t["category"] in {"mcp-servers", "agent-skills"}]
    platforms = [t for t in tools if t["category"] in {"code-first-eda", "layout-routing", "schematic-verification"}]
    papers = [t for t in tools if t["category"] == "benchmarks-papers"]
    last_checked = max(str(t["verified"]) for t in tools)

    lines = [
        "# Awesome AI Tools for PCB",
        "",
        "A working index of AI-assisted tools and research for board-level electronics design.",
        "",
        "<!-- Generated from data/tools.yaml. Edit that file, not this one. -->",
        "",
        "An MCP server that edits a KiCad board has a different risk profile from a datasheet reviewer or a research benchmark. This list keeps those differences visible: where a tool runs, which ECAD files it supports, and whether it can change a design.",
        "",
        "**Scope:** board-level schematics, PCB layout, verification, sourcing, and manufacturing. Code-first EDA is included when it provides a practical base for agent workflows. IC/RTL/HLS research and general PCB software without an AI or agent connection belong elsewhere.",
        "",
        "Inclusion is not an endorsement. Product capabilities are summarized from the linked primary sources; test them on your own boards.",
        "",
        "## Contents",
        "",
        "- [KiCad MCP servers and agent skills](#kicad-mcp-servers-and-agent-skills)",
        "- [PCB design platforms](#pcb-design-platforms)",
        "- [Benchmarks and research](#benchmarks-and-research)",
        "- [Before an agent touches a board](#before-an-agent-touches-a-board)",
        "- [Contributing](#contributing)",
        "",
        "## KiCad MCP servers and agent skills",
        "",
        "For KiCad work, start with the write model. Read-only review, an explicit write profile, and unrestricted file edits are not interchangeable.",
        "",
    ]
    lines.extend(render_matrix(agent_tools, include_type=True))
    lines.extend(render_notes(agent_tools))

    lines.extend([
        "## PCB design platforms",
        "",
        "These tools cover different parts of the flow. A code-first compiler, a layout engine, and a requirements-to-schematic service should not be compared on feature count alone.",
        "",
    ])
    lines.extend(render_matrix(platforms, include_type=True))
    lines.extend(render_notes(platforms))

    lines.extend([
        "## Benchmarks and research",
        "",
        "Board-specific evaluation is still young. Note the input, output, and success metric before treating a result as evidence of design competence.",
        "",
    ])
    for tool in papers:
        lines.append(f"- {project_link(tool)} — {tool['summary']} **Limit:** {tool['caveat']}")

    lines.extend([
        "",
        "## Before an agent touches a board",
        "",
        "1. **Keep a recoverable original.** Work on a copy or a version-controlled branch. Direct file writes can conflict with an open ECAD session.",
        "2. **Check the exact part, not just the symbol.** Confirm the manufacturer part number, pin mapping, footprint, ratings, and revision against the current datasheet.",
        "3. **Separate valid files from valid engineering.** A project that opens and passes ERC/DRC can still contain wrong feedback values, missing support parts, or an unsuitable topology.",
        "4. **Review the layout beyond DRC.** Look at return paths, current loops, connector placement, thermal paths, differential pairs, impedance, and the fabricator's actual capabilities.",
        "5. **Re-run checks in the ECAD tool you trust.** Compare the netlist and design diff after an agent edit. Do not treat a model's own review as independent verification.",
        "6. **Keep release human-gated.** Inspect Gerbers, drill files, BOM, placement files, and assembly notes before ordering. Bench-test the result.",
        "",
        "## Related lists",
        "",
        "- [awesome-kicad-projects](https://github.com/way2pramil/awesome-kicad-projects) — open-source KiCad boards for testing and study.",
        "- [awesome-pcb-workflow](https://github.com/piyushbag/awesome-pcb-workflow) — general open-source PCB workflows and utilities.",
        "- [Awesome-LLM4EDA](https://github.com/Thinklab-SJTU/Awesome-LLM4EDA) — IC, RTL, verification, and silicon-focused research.",
        "",
        "## Contributing",
        "",
        "Suggest a correction or add a project through `data/tools.yaml`. Read [CONTRIBUTING.md](CONTRIBUTING.md), then run:",
        "",
        "```bash",
        "python -m pip install -r requirements.txt",
        "python scripts/build.py --write-readme --out dist",
        "python scripts/build.py --check",
        "```",
        "",
        "Specific corrections and documented limitations are especially welcome. Popularity alone is not an inclusion criterion.",
        "",
        "---",
        "",
        f"Maintained by [Pramil](https://github.com/way2pramil). {len(tools)} entries; sources last checked through {last_checked}. Content is available under [CC BY 4.0](LICENSE).",
        "",
    ])
    return "\n".join(lines)


def build_site(tools: list[dict[str, Any]], out_dir: Path) -> None:
    resolved_out = out_dir.resolve()
    if resolved_out in {ROOT.resolve(), SITE_DIR.resolve()}:
        raise ValueError("Output directory must not overwrite the repository or site source")
    if resolved_out.exists():
        shutil.rmtree(resolved_out)
    shutil.copytree(SITE_DIR, resolved_out)

    payload = {
        "categories": [
            {"id": category_id, "title": title, "description": description}
            for category_id, title, description in CATEGORIES
        ],
        "labels": LABELS,
        "stageLabels": STAGE_LABELS,
        "entryCount": len(tools),
        "lastVerified": max(str(t["verified"]) for t in tools),
        "tools": tools,
    }
    (resolved_out / "tools.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (resolved_out / ".nojekyll").write_text("", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Validate data and check that README.md is current")
    parser.add_argument("--out", type=Path, default=ROOT / "dist", help="Static site output directory")
    parser.add_argument("--write-readme", action="store_true", help="Regenerate README.md from the catalog")
    args = parser.parse_args()

    try:
        tools = load_and_validate()
        expected_readme = render_readme(tools)
        if args.check:
            if not README_FILE.exists() or README_FILE.read_text(encoding="utf-8") != expected_readme:
                raise ValueError("README.md is not current; run python scripts/build.py --write-readme")
            print(f"Checked {len(tools)} entries and README.md")
            return 0

        if args.write_readme:
            README_FILE.write_text(expected_readme, encoding="utf-8")
            print(f"Updated {README_FILE.relative_to(ROOT)}")
        build_site(tools, args.out)
        print(f"Built {len(tools)} entries in {args.out}")
    except (OSError, ValueError, yaml.YAMLError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
