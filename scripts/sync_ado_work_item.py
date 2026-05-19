#!/usr/bin/env python3
"""Create an Azure DevOps work item from a local Markdown backlog file."""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


DEFAULT_ORGANIZATION = "katarzynaswiecka99"
DEFAULT_PROJECT = "alm-repo"
DEFAULT_PAT_FILE = Path.home() / ".alm-repo" / "azure-devops-pat"
API_VERSION = "7.1"


def parse_markdown(path: Path) -> tuple[str, str]:
    content = path.read_text(encoding="utf-8")
    title = path.stem

    for line in content.splitlines():
        match = re.match(r"^#\s+(?P<title>.+)$", line)
        if match:
            title = match.group("title").strip()
            break

    return title, markdown_to_html(content)


def markdown_to_html(markdown: str) -> str:
    html_lines: list[str] = []

    for line in markdown.splitlines():
        if line.startswith("# "):
            html_lines.append(f"<h1>{escape_html(line[2:].strip())}</h1>")
        elif line.startswith("## "):
            html_lines.append(f"<h2>{escape_html(line[3:].strip())}</h2>")
        elif line.startswith("- "):
            html_lines.append(f"<li>{escape_html(line[2:].strip())}</li>")
        elif line.strip():
            html_lines.append(f"<p>{escape_html(line.strip())}</p>")
        else:
            html_lines.append("<br>")

    return "\n".join(html_lines)


def escape_html(value: str) -> str:
    return (
        value.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def create_work_item(
    organization: str,
    project: str,
    work_item_type: str,
    title: str,
    description: str,
    pat: str,
) -> dict:
    encoded_type = urllib.parse.quote(work_item_type, safe="")
    url = (
        f"https://dev.azure.com/{organization}/{urllib.parse.quote(project, safe='')}"
        f"/_apis/wit/workitems/${encoded_type}?api-version={API_VERSION}"
    )

    body = [
        {"op": "add", "path": "/fields/System.Title", "value": title},
        {"op": "add", "path": "/fields/System.Description", "value": description},
        {"op": "add", "path": "/fields/System.Tags", "value": "local-backlog"},
    ]

    token = base64.b64encode(f":{pat}".encode("utf-8")).decode("ascii")
    request = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        method="POST",
        headers={
            "Authorization": f"Basic {token}",
            "Content-Type": "application/json-patch+json",
            "Accept": "application/json",
        },
    )

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        details = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Azure DevOps returned HTTP {error.code}: {details}") from error


def read_pat() -> str | None:
    env_pat = os.environ.get("AZURE_DEVOPS_PAT")
    if env_pat:
        return env_pat.strip()

    if DEFAULT_PAT_FILE.exists():
        return DEFAULT_PAT_FILE.read_text(encoding="utf-8").strip()

    return None


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Create an Azure DevOps work item from a Markdown backlog file."
    )
    parser.add_argument("file", type=Path, help="Path to the Markdown backlog item.")
    parser.add_argument(
        "--type",
        default="User Story",
        choices=["Epic", "Feature", "User Story"],
        help="Azure DevOps work item type.",
    )
    parser.add_argument("--organization", default=DEFAULT_ORGANIZATION)
    parser.add_argument("--project", default=DEFAULT_PROJECT)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print the payload without creating a work item.",
    )
    args = parser.parse_args()

    title, description = parse_markdown(args.file)

    if args.dry_run:
        print(
            json.dumps(
                {
                    "organization": args.organization,
                    "project": args.project,
                    "type": args.type,
                    "title": title,
                    "description": description,
                },
                indent=2,
            )
        )
        return 0

    pat = read_pat()
    if not pat:
        print("Azure DevOps PAT is not configured.", file=sys.stderr)
        print(f"Set AZURE_DEVOPS_PAT or create {DEFAULT_PAT_FILE}.", file=sys.stderr)
        return 2

    result = create_work_item(
        args.organization,
        args.project,
        args.type,
        title,
        description,
        pat,
    )
    print(f"Created {args.type} #{result.get('id')}: {result.get('url')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
