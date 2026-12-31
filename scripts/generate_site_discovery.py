#!/usr/bin/env python3
"""Generate Apps-domain sitemap and LLM context from the reviewed discovery catalog."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlparse
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "discovery/catalog-source.json"
SITEMAP = ROOT / "sitemap.xml"
LLMS = ROOT / "llms.txt"
LLMS_FULL = ROOT / "llms-full.txt"
SITE_URL = "https://apps.danielberanek.cz/"
PLANNER_URL = SITE_URL + "agentic-entity-resolution-guardrail-planner/"
DIO_INTRO_URL = SITE_URL + "dio-intro/"
MCP_URL = "https://mcp.danielberanek.cz/"


def read_source() -> dict:
    try:
        source = json.loads(SOURCE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot read valid JSON from discovery/catalog-source.json: {exc}") from exc
    if source.get("host", {}).get("identifier") != "apps.danielberanek.cz":
        raise ValueError("Discovery catalog host must remain apps.danielberanek.cz.")
    if not isinstance(source.get("host", {}).get("homepageHeadline"), str) or not source["host"]["homepageHeadline"].strip():
        raise ValueError("Discovery catalog requires the canonical homepage H1.")
    entries = source.get("entries")
    if not isinstance(entries, list) or not entries:
        raise ValueError("Discovery catalog requires at least one entry.")
    identifiers: set[str] = set()
    for index, entry in enumerate(entries):
        label = f"entries[{index}]"
        for field in ("identifier", "displayName", "type", "description", "url"):
            if not isinstance(entry.get(field), str) or not entry[field].strip():
                raise ValueError(f"{label} requires a non-empty {field}.")
        if entry["identifier"] in identifiers:
            raise ValueError(f"Duplicate discovery identifier: {entry['identifier']}")
        identifiers.add(entry["identifier"])
        parsed = urlparse(entry["url"])
        if parsed.scheme != "https" or not parsed.netloc:
            raise ValueError(f"{label}.url must be an absolute HTTPS URL.")
        sitemap_urls = entry.get("sitemapUrls", [entry["url"]])
        if not isinstance(sitemap_urls, list) or not sitemap_urls:
            raise ValueError(f"{label}.sitemapUrls must be a non-empty list when present.")
        for sitemap_url in sitemap_urls:
            parsed_sitemap_url = urlparse(sitemap_url)
            if parsed_sitemap_url.scheme != "https" or not parsed_sitemap_url.netloc:
                raise ValueError(f"{label}.sitemapUrls must contain absolute HTTPS URLs.")
    return source


def lastmod_for_homepage() -> str:
    """Use the newest non-merge Git change to the homepage, not the build time.

    Pull-request merge refs can have multiple parent histories. Selecting the
    first path result can incorrectly prefer the base branch's older homepage
    commit; compare the dated content commits across both histories instead.
    """
    try:
        result = subprocess.run(
            ["git", "log", "--no-merges", "--format=%cs", "--", "index.html"],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        )
    except (OSError, subprocess.CalledProcessError) as exc:
        raise ValueError("Cannot derive homepage lastmod from Git history; build with repository history available.") from exc
    values = [line.strip() for line in result.stdout.splitlines() if line.strip()]
    if not values:
        raise ValueError("Git history contains no non-merge change to index.html.")
    try:
        parsed_dates = [date.fromisoformat(value) for value in values]
    except ValueError as exc:
        raise ValueError(f"Git returned an invalid homepage commit date: {exc}") from exc
    latest = max(parsed_dates)
    print(f"Homepage sitemap lastmod resolved from non-merge history: {latest.isoformat()}")
    if latest > date.today():
        raise ValueError(f"Homepage commit date is in the future: {latest.isoformat()}")
    return latest.isoformat()


def short_context(source: dict) -> str:
    lines = [
        "# Daniel Beránek Apps",
        "",
        f"Homepage H1: {source['host']['homepageHeadline']}",
        "",
        "> Public applications and interfaces by Daniel Beránek, including DIO Intro, agentic entity-resolution planning and the DIO/ODI reference service.",
        "",
        "## Applications and interfaces",
        "",
    ]
    for item in source["entries"]:
        name = item["displayName"]
        url = item["url"]
        description = item["description"]
        version = f" Version: {item['version']}." if item.get("version") else ""
        lines.append(f"- [{name}]({url}) — {description}{version}")
        if "agentic-entity-resolution-guardrail-planner" in item["identifier"]:
            lines.append(f"  - Human-facing overview: {PLANNER_URL}")
            lines.append(f"  - Extended product context: {PLANNER_URL}llms-full.txt")
        elif "dio-intro" in item["identifier"]:
            lines.append(f"  - Human-facing overview: {DIO_INTRO_URL}")
            lines.append(f"  - English version: {DIO_INTRO_URL}en/")
            lines.append(f"  - LLM context: {DIO_INTRO_URL}llms.txt")
        elif item["type"] == "application/mcp-server-card+json":
            lines.append(f"  - Human-facing service overview: {MCP_URL}")
            lines.append(f"  - MCP endpoint: {MCP_URL}mcp")
            lines.append(f"  - Service context: {MCP_URL}llms.txt")
        for capability in item.get("capabilities", []):
            lines.append(f"  - Capability: {capability}")
        lines.append("")
    lines.extend([
        "## Discovery and machine-readable metadata",
        "",
        f"- Homepage: {SITE_URL}",
        f"- Sitemap: {SITE_URL}sitemap.xml",
        f"- Robots: {SITE_URL}robots.txt",
        f"- Apps-domain ARD manifest: {SITE_URL}.well-known/ard.json",
        f"- Apps-domain Common AI Catalog: {SITE_URL}.well-known/ai-catalog.json",
        f"- Reviewed catalog source: https://github.com/dan-beranek-apps/dan-beranek-apps.github.io/blob/main/discovery/catalog-source.json",
        f"- Source repository: https://github.com/dan-beranek-apps/dan-beranek-apps.github.io",
        "- Canonical DIO/ODI Reference Model: https://vocab.danielberanek.cz/",
        "- Canonical DIO/ODI ARD and AI Catalog: https://vocab.danielberanek.cz/.well-known/ard.json and https://vocab.danielberanek.cz/.well-known/ai-catalog.json",
        "",
        "The Apps-domain ARD and Common AI Catalog describe resources published or exposed through this Apps directory. They are intentionally distinct from the canonical DIO/ODI reference manifests hosted by vocab.",
        "",
        f"For expanded product descriptions, capabilities, representative queries and integration boundaries, see [llms-full.txt]({SITE_URL}llms-full.txt).",
        "",
    ])
    return "\n".join(lines)


def full_context(source: dict) -> str:
    host = source["host"]
    lines = [
        "# Daniel Beránek Apps — Full Context",
        "",
        f"Homepage H1: {host['homepageHeadline']}",
        "",
        f"Directory: {SITE_URL}",
        f"Publisher: {host['displayName']}",
        f"Host identifier: {host['identifier']}",
        f"Reviewed source: https://github.com/dan-beranek-apps/dan-beranek-apps.github.io/blob/main/discovery/catalog-source.json",
        "",
        "## Purpose and scope",
        "",
        "This domain is a compact directory and discovery surface for public applications and interfaces by Daniel Beránek. Its local ARD and Common AI Catalog are generated from the reviewed source file discovery/catalog-source.json. They describe the resources published or exposed through this Apps directory; they do not replace the canonical DIO/ODI reference manifests on vocab.danielberanek.cz.",
        "",
    ]
    for index, item in enumerate(source["entries"], start=1):
        lines.extend([
            f"## {index}. {item['displayName']}",
            "",
            f"- Identifier: {item['identifier']}",
            f"- Media type: {item['type']}",
            f"- Resource URL: {item['url']}",
        ])
        if item.get("version"):
            lines.append(f"- Version: {item['version']}")
        lines.extend(["", item["description"], ""])
        if "agentic-entity-resolution-guardrail-planner" in item["identifier"]:
            lines.extend([
                f"- Human-facing overview: {PLANNER_URL}",
                f"- Short LLM context: {PLANNER_URL}llms.txt",
                f"- Extended LLM context: {PLANNER_URL}llms-full.txt",
                f"- Methodology: {PLANNER_URL}methodology/",
                f"- Synthetic example: {PLANNER_URL}demo/",
                "- Distribution: https://www.agensi.io/r/DANIELBERANEK?to=/skills/agentic-entity-resolution-guardrail-planner",
                "",
                "The Planner is a design-time Agent Skill. It prepares reviewable recommendations and structured engineering plans for identity-changing operations. It does not execute customer mutations, authorize production writes, or guarantee runtime safety.",
                "",
            ])
        elif "dio-intro" in item["identifier"]:
            lines.extend([
                f"- Human-facing application: {DIO_INTRO_URL}",
                f"- English version: {DIO_INTRO_URL}en/",
                f"- Browser-local LLM context: {DIO_INTRO_URL}llms.txt",
                "- Source repository: https://github.com/dan-beranek-apps/dio-intro",
                "",
                "DIO Intro is the direct public entry point to DIO. The Entity Explorer structures user-supplied information locally in the browser and supports JSON/Markdown exports. It does not retrieve live footprints, query AI models, verify source claims or calculate an automated DIO score.",
                "",
            ])
        elif item["type"] == "application/mcp-server-card+json":
            lines.extend([
                f"- Human-facing service overview: {MCP_URL}",
                f"- MCP Streamable HTTP endpoint: {MCP_URL}mcp",
                f"- Server Card: {MCP_URL}mcp/server-card",
                f"- LLM context: {MCP_URL}llms.txt",
                f"- API Catalog: {MCP_URL}.well-known/api-catalog",
                f"- Machine-readable MCP contract: {MCP_URL}schemas/mcp-contract-v0.1.1.json",
                "",
                "The MCP service is stateless and read-only. It exposes bounded, versioned reference material. It does not inspect customer systems, validate customer evidence, authorize identity changes, or execute production writes.",
                "",
            ])
        tags = item.get("tags", [])
        if tags:
            lines.extend(["### Tags", "", ", ".join(tags), ""])
        capabilities = item.get("capabilities", [])
        if capabilities:
            lines.extend(["### Capabilities", ""])
            lines.extend(f"- {value}" for value in capabilities)
            lines.append("")
        queries = item.get("representativeQueries", [])
        if queries:
            lines.extend(["### Representative queries", ""])
            lines.extend(f"- {query}" for query in queries)
            lines.append("")
    lines.extend([
        "## Domain-level discovery",
        "",
        f"- Homepage: {SITE_URL}",
        f"- Sitemap: {SITE_URL}sitemap.xml",
        f"- Robots: {SITE_URL}robots.txt",
        f"- ARD v0.91: {SITE_URL}.well-known/ard.json",
        f"- Common AI Catalog v0.9: {SITE_URL}.well-known/ai-catalog.json",
        "",
        "The Apps-domain ARD and Common AI Catalog are generated as separate projections from the local reviewed catalog source. The local ARD is advertised by the Apps-domain Agentmap directive. The canonical DIO/ODI reference manifests remain hosted by vocab.",
        "",
        "## Canonical DIO/ODI reference infrastructure",
        "",
        "- Reference Model: https://vocab.danielberanek.cz/",
        "- Reference Vocabulary: https://vocab.danielberanek.cz/dio-odi/",
        "- Canonical ARD: https://vocab.danielberanek.cz/.well-known/ard.json",
        "- Canonical Common AI Catalog: https://vocab.danielberanek.cz/.well-known/ai-catalog.json",
        "- Semantic Change Feed: https://vocab.danielberanek.cz/semantic-change-feed/",
        "- Author: https://danielberanek.cz/",
        "- ORCID: https://orcid.org/0009-0004-0050-0264",
        "",
    ])
    return "\n".join(lines)


def render_outputs(source: dict) -> dict[Path, str]:
    lastmod = lastmod_for_homepage()
    urls = [SITE_URL]
    for item in source["entries"]:
        if item["type"] == "text/html":
            urls.extend(item.get("sitemapUrls", [item["url"]]))
    urls = list(dict.fromkeys(urls))
    url_blocks = []
    for url in urls:
        if url == SITE_URL:
            url_blocks.append(
                "  <url>\\n"
                f"    <loc>{escape(url)}</loc>\\n"
                f"    <lastmod>{lastmod}</lastmod>\\n"
                "  </url>\\n"
            )
        else:
            url_blocks.append(
                "  <url>\\n"
                f"    <loc>{escape(url)}</loc>\\n"
                "  </url>\\n"
            )
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\\n'
        + "".join(url_blocks)
        + "</urlset>\\n"
    )
    return {
        SITEMAP: sitemap,
        LLMS: short_context(source),
        LLMS_FULL: full_context(source),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true", help="write generated sitemap and LLM context")
    mode.add_argument("--check", action="store_true", help="verify generated files are reproducible")
    args = parser.parse_args()
    try:
        outputs = render_outputs(read_source())
        if args.write:
            for path, content in outputs.items():
                path.write_text(content, encoding="utf-8", newline="\n")
                print(f"WROTE {path.relative_to(ROOT)}")
        else:
            stale = [
                str(path.relative_to(ROOT))
                for path, content in outputs.items()
                if not path.is_file() or path.read_text(encoding="utf-8") != content
            ]
            if stale:
                raise ValueError("Generated discovery files are stale or missing: " + ", ".join(stale))
            print("Apps sitemap and LLM context are reproducible from the reviewed catalog and Git history.")
    except Exception as exc:
        print(f"Apps discovery generation failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
