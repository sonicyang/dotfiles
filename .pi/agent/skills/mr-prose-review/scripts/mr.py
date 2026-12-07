#!/usr/bin/env python3
"""Fetch a GitLab merge request and post prose-review draft notes.

Standard library only, because a review tool that needs an install step is a review tool nobody runs.

Commands:
    files   URL                       List the markdown files the merge request changes.
    context URL PATH                  The merge request's version of a file, with anchorable lines.
    check   URL                       Report whether this revision was already reviewed.
    post    URL PAYLOAD --model M --skill S [--dry-run]
                                      Create draft notes from a JSON payload.
"""

import argparse
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request

MARKDOWN = (".md", ".markdown")
MARKER = "<!-- prose-review skill={skill} model={model} sha={sha} path={path} -->"
HEADER = "🤖 **LLM review** — skill `{skill}`, model `{model}`\n\n"
MR_URL = re.compile(r"^(?P<base>https?://[^/]+)/(?P<project>.+?)(?:/-)?/merge_requests/(?P<iid>\d+)")


def call(url, *, method="GET", payload=None):
    """One HTTP call site, so the token and the scheme check exist in exactly one place."""
    scheme = urllib.parse.urlparse(url).scheme
    if scheme not in ("http", "https"):
        raise SystemExit(f"refusing a non-http URL: {url}")
    token = os.environ.get("GL_TOKEN")
    if not token:
        raise SystemExit("GL_TOKEN is not set")
    data = json.dumps(payload).encode() if payload is not None else None
    request = urllib.request.Request(url, data=data, method=method)  # nosec B310
    request.add_header("PRIVATE-TOKEN", token)
    if data:
        request.add_header("Content-Type", "application/json")
    try:
        # Both suppressions cover the same false positive: the scheme is checked above.
        with urllib.request.urlopen(request, timeout=60) as response:  # nosec B310  # nosemgrep: python.lang.security.audit.dynamic-urllib-use-detected.dynamic-urllib-use-detected
            return response.read().decode()
    except urllib.error.HTTPError as error:
        detail = error.read().decode(errors="replace")[:400]
        raise SystemExit(f"{method} {url} failed: {error.code} {detail}") from error
    except urllib.error.URLError as error:
        raise SystemExit(f"cannot reach {url}: {error.reason}") from error


def api(base, path, method="GET", body=None):
    text = call(f"{base}/api/v4{path}", method=method, payload=body)
    if not text.strip():
        return {}
    try:
        return json.loads(text)
    except ValueError as error:
        raise SystemExit(f"{method} {path} returned invalid JSON: {error}") from error


def api_all(base, path):
    items = []
    page = 1
    while page:
        separator = "&" if "?" in path else "?"
        found = api(base, f"{path}{separator}per_page=100&page={page}")
        items.extend(found)
        page = page + 1 if len(found) == 100 else 0
    return items


def parse(url):
    match = MR_URL.match(url)
    if not match:
        raise SystemExit(f"not a merge request URL: {url}")
    project = urllib.parse.quote(match.group("project"), safe="")
    return match.group("base"), project, match.group("iid")


def merge_request(base, project, iid):
    return api(base, f"/projects/{project}/merge_requests/{iid}")


def changed_files(base, project, iid):
    return api_all(base, f"/projects/{project}/merge_requests/{iid}/diffs")


def added_lines(diff):
    """Map new-side line number to text, for the lines the merge request adds."""
    added = {}
    number = 0
    for line in diff.splitlines():
        hunk = re.match(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@", line)
        if hunk:
            try:
                number = int(hunk.group(1))
            except ValueError:
                raise SystemExit(f"unreadable hunk header: {line}") from None
            continue
        if line.startswith(("+++", "---")):
            continue
        if line.startswith("+"):
            added[number] = line[1:]
            number += 1
        elif not line.startswith("-"):
            number += 1
    return added


def markers(base, project, iid):
    """Every prose-review marker already present, published or still a draft."""
    found = []
    for discussion in api_all(base, f"/projects/{project}/merge_requests/{iid}/discussions"):
        for note in discussion.get("notes", []):
            found.append(note.get("body", ""))
    for draft in api_all(base, f"/projects/{project}/merge_requests/{iid}/draft_notes"):
        found.append(draft.get("note", ""))
    return [line for body in found for line in re.findall(r"<!-- prose-review [^>]*-->", body)]


def command_files(url):
    base, project, iid = parse(url)
    request = merge_request(base, project, iid)
    files = []
    for change in changed_files(base, project, iid):
        path = change.get("new_path", "")
        if not path.endswith(MARKDOWN) or change.get("deleted_file"):
            continue
        files.append({"path": path, "added_lines": sorted(added_lines(change.get("diff", "")))})
    print(json.dumps({"base": base, "iid": iid, "head_sha": request["diff_refs"]["head_sha"], "files": files}, indent=2))


def command_context(url, path):
    base, project, iid = parse(url)
    request = merge_request(base, project, iid)
    change = next((c for c in changed_files(base, project, iid) if c.get("new_path") == path), None)
    if change is None:
        raise SystemExit(f"{path} is not changed by this merge request")
    raw = urllib.parse.quote(path, safe="")
    text = call(f"{base}/api/v4/projects/{project}/repository/files/{raw}/raw?ref={request['diff_refs']['head_sha']}")
    lines = text.splitlines()
    print(json.dumps({
        "path": path,
        "head_sha": request["diff_refs"]["head_sha"],
        "anchorable": sorted(added_lines(change.get("diff", ""))),
        "lines": [{"n": index, "text": line} for index, line in enumerate(lines, 1)],
    }, indent=2))


def command_check(url):
    base, project, iid = parse(url)
    head = merge_request(base, project, iid)["diff_refs"]["head_sha"]
    same = [marker for marker in markers(base, project, iid) if f"sha={head}" in marker]
    print(json.dumps({"head_sha": head, "reviewed": bool(same), "markers": same}, indent=2))


def suggestion(text, span=0):
    return f"```suggestion:-{span}+0\n{text}\n```"


def build_body(entry, model, skill, sha):
    header = HEADER.format(skill=skill, model=model)
    marker = MARKER.format(skill=skill, model=model, sha=sha, path=entry["path"])
    if entry.get("line"):
        content = f"{entry['reason']}\n\n{suggestion(entry['suggestion'])}\n"
    else:
        content = f"{entry['reason']}\n\n`{entry['path']}` lines {entry['span']}\n\n```diff\n{entry['diff']}\n```\n"
    return f"{header}{content}\n{marker}"


def command_post(url, payload_path, model, skill, dry_run, force):
    base, project, iid = parse(url)
    try:
        with open(payload_path, encoding="utf-8") as handle:
            entries = json.load(handle)["comments"]
    except OSError as error:
        raise SystemExit(f"cannot read {payload_path}: {error}") from error
    except (ValueError, KeyError) as error:
        raise SystemExit(f"{payload_path} is not a review payload: {error}") from error
    request = merge_request(base, project, iid)
    refs = request["diff_refs"]
    already = markers(base, project, iid) if not force else []
    reviewed = {(marker.split("sha=")[1].split(" ")[0], marker.split("path=")[1].split(" ")[0])
                for marker in already if "sha=" in marker and "path=" in marker}
    anchorable = {}
    for change in changed_files(base, project, iid):
        anchorable[change.get("new_path", "")] = added_lines(change.get("diff", ""))
    posted = 0
    skipped = 0
    for entry in entries:
        if (refs["head_sha"], entry["path"]) in reviewed:
            skipped += 1
            continue
        body = build_body(entry, model, skill, refs["head_sha"])
        if entry.get("line"):
            if entry["line"] not in anchorable.get(entry["path"], {}):
                raise SystemExit(f"{entry['path']}:{entry['line']} is not an added line, so a suggestion cannot attach")
            position = {
                "position_type": "text",
                "base_sha": refs["base_sha"],
                "start_sha": refs["start_sha"],
                "head_sha": refs["head_sha"],
                "new_path": entry["path"],
                "old_path": entry["path"],
                "new_line": entry["line"],
            }
        else:
            position = None
        if dry_run:
            print(json.dumps({"path": entry["path"], "position": position, "body": body}, indent=2))
            continue
        body_json: dict[str, object] = {"note": body}
        if position:
            body_json["position"] = position
        api(base, f"/projects/{project}/merge_requests/{iid}/draft_notes", "POST", body_json)
        posted += 1
    if not dry_run:
        print(f"drafted {posted} review notes on {base}/!{iid} at {refs['head_sha'][:12]} ({skipped} already reviewed)")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    files = commands.add_parser("files")
    files.add_argument("url")
    context = commands.add_parser("context")
    context.add_argument("url")
    context.add_argument("path")
    check = commands.add_parser("check")
    check.add_argument("url")
    post = commands.add_parser("post")
    post.add_argument("url")
    post.add_argument("payload")
    post.add_argument("--model", required=True)
    post.add_argument("--skill", required=True)
    post.add_argument("--dry-run", action="store_true")
    post.add_argument("--force", action="store_true")
    arguments = parser.parse_args()

    if arguments.command == "files":
        command_files(arguments.url)
    elif arguments.command == "context":
        command_context(arguments.url, arguments.path)
    elif arguments.command == "check":
        command_check(arguments.url)
    else:
        command_post(arguments.url, arguments.payload, arguments.model, arguments.skill, arguments.dry_run, arguments.force)


if __name__ == "__main__":
    main()
