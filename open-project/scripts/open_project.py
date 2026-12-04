#!/usr/bin/env python3
"""Open a project's Pulsar window, Obsidian vault, Google Drive tab, and Stickies note."""

import argparse
import json
import os
import re
import subprocess
import time
import urllib.parse
from pathlib import Path

PROJECTS_ROOT = Path.home() / "Documents" / "programming" / "mele_lab" / "projects"


def run_osascript(script: str, language: str = "AppleScript") -> tuple[int, str, str]:
    cmd = ["osascript"]
    if language.lower() in ("jxa", "javascript"):
        cmd.extend(["-l", "JavaScript"])
    cmd.extend(["-e", script])
    proc = subprocess.run(cmd, capture_output=True, text=True)
    return proc.returncode, proc.stdout.strip(), proc.stderr.strip()


def resolve_project_dir(target: str | None) -> Path:
    if not target:
        return Path.cwd().resolve()
    p = Path(target).expanduser()
    if p.exists():
        return p.resolve()
    candidate = PROJECTS_ROOT / target
    if candidate.exists():
        return candidate.resolve()
    raise FileNotFoundError(f"Project directory not found: {target} (also checked {candidate})")


def resolve_project_name(proj_dir: Path) -> str:
    resources_yml = proj_dir / "resources" / "resources.yml"
    if resources_yml.exists():
        try:
            text = resources_yml.read_text(encoding="utf-8", errors="ignore")
            m = re.search(r"^\s*project_name\s*:\s*['\"]?([^\s'\"#]+)['\"]?", text, re.MULTILINE)
            if m:
                return m.group(1)
        except OSError:
            pass
    return proj_dir.name


def extract_drive_url_and_id(proj_dir: Path) -> tuple[str | None, str | None, Path | None]:
    """Search vault/dashboard.md then vault/collaborators.md for a Google Drive folder URL."""
    vault_dir = proj_dir / "vault"
    if not vault_dir.is_dir():
        return None, None, None

    url_pattern = re.compile(r"https?://drive\.google\.com/drive/(?:u/\d+/)?folders/([A-Za-z0-9_-]+)")
    for rel in ("dashboard.md", "collaborators.md"):
        md_path = vault_dir / rel
        if md_path.exists():
            text = md_path.read_text(encoding="utf-8", errors="ignore")
            m = url_pattern.search(text)
            if m:
                return m.group(0), m.group(1), md_path
    return None, None, None


def get_onscreen_window_titles(owner_name: str) -> set[str] | None:
    """Return window titles for owner_name visible on the current macOS Space, or None if unavailable."""
    jxa = f"""
    ObjC.import("CoreGraphics");
    var opts = $.kCGWindowListOptionOnScreenOnly | $.kCGWindowListExcludeDesktopElements;
    var list = ObjC.castRefToObject($.CGWindowListCopyWindowInfo(opts, $.kCGNullWindowID));
    var out = [];
    for (var i = 0; i < list.count; i++) {{
        var w = list.objectAtIndex(i);
        var owner = ObjC.unwrap(w.objectForKey("kCGWindowOwnerName"));
        if (owner === {json.dumps(owner_name)}) {{
            var name = w.objectForKey("kCGWindowName");
            if (name) out.push(ObjC.unwrap(name));
        }}
    }}
    JSON.stringify(out);
    """
    rc, out, _ = run_osascript(jxa, language="JavaScript")
    if rc != 0 or not out:
        return None
    try:
        return set(json.loads(out))
    except json.JSONDecodeError:
        return None


def get_system_events_windows(process_name: str) -> list[str]:
    """Return all window names for process_name via System Events."""
    script = f"""
    tell application "System Events"
        if not (exists process {json.dumps(process_name)}) then return ""
        tell process {json.dumps(process_name)}
            set winNames to {{}}
            repeat with w in windows
                try
                    set end of winNames to (name of w as text)
                end try
            end repeat
            set AppleScript's text item delimiters to linefeed
            return winNames as text
        end tell
    end tell
    """
    rc, out, _ = run_osascript(script)
    if rc != 0 or not out:
        return []
    return [line for line in out.splitlines() if line]


def close_window_by_title(process_name: str, title: str) -> bool:
    script = f"""
    tell application "System Events"
        if not (exists process {json.dumps(process_name)}) then return "false"
        tell process {json.dumps(process_name)}
            repeat with w in windows
                try
                    if (name of w as text) is {json.dumps(title)} then
                        click (first button of w whose subrole is "AXCloseButton")
                        return "true"
                    end if
                end try
            end repeat
        end tell
    end tell
    return "false"
    """
    rc, out, _ = run_osascript(script)
    return rc == 0 and out == "true"


def handle_pulsar(proj_dir: Path, dry_run: bool) -> str:
    proj_str = str(proj_dir)
    proj_base = proj_dir.name
    all_wins = get_system_events_windows("Pulsar")
    onscreen = get_onscreen_window_titles("Pulsar")

    matching = [w for w in all_wins if proj_str in w or w.endswith(f"— {proj_base}") or w == proj_base]
    if matching:
        if onscreen is not None and any(w in onscreen for w in matching):
            return f"Pulsar: already open on current Space ({matching[0]})"
        if onscreen is not None:
            if dry_run:
                return f"Pulsar: [dry-run] would close off-Space window {matching} and reopen {proj_str}"
            for w in matching:
                close_window_by_title("Pulsar", w)
            time.sleep(0.5)
            subprocess.Popen(["pulsar", proj_str], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return f"Pulsar: closed off-Space window and reopened {proj_str} on current Space"
        return f"Pulsar: already open ({matching[0]})"

    if dry_run:
        return f"Pulsar: [dry-run] would run `pulsar {proj_str}`"
    subprocess.Popen(["pulsar", proj_str], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return f"Pulsar: opened {proj_str}"


def handle_obsidian(proj_dir: Path, dry_run: bool) -> str:
    vault_dir = proj_dir / "vault"
    if not vault_dir.is_dir():
        return f"Obsidian: skipped (no vault/ directory at {vault_dir})"

    vault_str = str(vault_dir.resolve())
    all_wins = get_system_events_windows("Obsidian")
    onscreen = get_onscreen_window_titles("Obsidian")

    # Obsidian window titles typically end with " - <vault_folder_name>" (here "vault" or proj name)
    # Check obsidian.json to see if this exact vault path is marked open
    obs_json = Path.home() / "Library" / "Application Support" / "obsidian" / "obsidian.json"
    is_marked_open = False
    try:
        if obs_json.exists():
            data = json.loads(obs_json.read_text(encoding="utf-8"))
            for v in data.get("vaults", {}).values():
                if Path(v.get("path", "")).resolve() == vault_dir.resolve():
                    is_marked_open = bool(v.get("open"))
                    break
    except (OSError, json.JSONDecodeError):
        pass

    matching = [w for w in all_wins if w == "vault" or w.endswith(" - vault") or proj_dir.name in w]
    if matching and (is_marked_open or all_wins):
        if onscreen is not None and any(w in onscreen for w in matching):
            return f"Obsidian: vault already open on current Space ({matching[0]})"
        if onscreen is not None:
            if dry_run:
                return f"Obsidian: [dry-run] would close off-Space window {matching} and reopen {vault_str}"
            for w in matching:
                close_window_by_title("Obsidian", w)
            time.sleep(0.5)
            uri = f"obsidian://open?path={urllib.parse.quote(vault_str)}"
            subprocess.Popen(["open", uri], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return f"Obsidian: closed off-Space window and reopened {vault_str} on current Space"
        return f"Obsidian: vault already open ({matching[0]})"

    uri = f"obsidian://open?path={urllib.parse.quote(vault_str)}"
    if dry_run:
        return f"Obsidian: [dry-run] would open {uri}"
    subprocess.Popen(["open", uri], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return f"Obsidian: opened {vault_str}"


def handle_chrome(drive_url: str | None, drive_id: str | None, dry_run: bool) -> str:
    if not drive_url or not drive_id:
        return "Chrome: NEEDS_DRIVE_URL (no Google Drive folder link found in vault/dashboard.md or vault/collaborators.md)"

    if dry_run:
        return f"Chrome: [dry-run] would close any existing tabs matching {drive_id} and open new window at {drive_url}"

    script = f"""
    tell application "Google Chrome"
        set targetId to {json.dumps(drive_id)}
        set targetUrl to {json.dumps(drive_url)}
        set closedCount to 0
        repeat with w in (every window)
            set tabsToClose to {{}}
            repeat with t in (every tab of w)
                if (URL of t) contains targetId then
                    set end of tabsToClose to t
                end if
            end repeat
            repeat with t in tabsToClose
                close t
                set closedCount to closedCount + 1
            end repeat
        end repeat
        set newWin to make new window
        set URL of active tab of newWin to targetUrl
        activate
        return closedCount as text
    end tell
    """
    rc, out, err = run_osascript(script)
    if rc != 0:
        return f"Chrome: error running AppleScript ({err})"
    closed_count = int(out) if out.isdigit() else 0
    if closed_count > 0:
        return f"Chrome: closed {closed_count} existing Drive tab(s) and opened new window at {drive_url}"
    return f"Chrome: opened new window at {drive_url}"


def handle_stickies(proj_name: str, dry_run: bool) -> str:
    check_script = f"""
    tell application "System Events"
        if not (exists process "Stickies") then return "NOT_RUNNING"
        tell process "Stickies"
            repeat with w in windows
                try
                    set wTitle to (name of w as text)
                    if wTitle is {json.dumps(proj_name)} then return "FOUND"
                    set txt to (value of text area 1 of scroll area 1 of w as text)
                    set firstLine to paragraph 1 of txt
                    if firstLine is {json.dumps(proj_name)} then return "FOUND"
                end try
            end repeat
        end tell
    end tell
    return "NOT_FOUND"
    """
    rc, status, err = run_osascript(check_script)
    if rc == 0 and status == "FOUND":
        return f"Stickies: note for '{proj_name}' already exists"

    if dry_run:
        return f"Stickies: [dry-run] would create Stickies note '{proj_name}'"

    if status == "NOT_RUNNING":
        subprocess.run(["open", "-a", "Stickies"], check=False)
        time.sleep(1.0)
        rc, status, err = run_osascript(check_script)
        if rc == 0 and status == "FOUND":
            return f"Stickies: note for '{proj_name}' already exists"

    create_script = f"""
    tell application "Stickies" to activate
    delay 0.3
    tell application "System Events"
        tell process "Stickies"
            click menu item "New Note" of menu "File" of menu bar 1
            delay 0.2
            keystroke {json.dumps(proj_name)}
        end tell
    end tell
    """
    rc, _, err = run_osascript(create_script)
    if rc != 0:
        return f"Stickies: error creating note ({err})"
    return f"Stickies: created note '{proj_name}'"


def main() -> None:
    parser = argparse.ArgumentParser(description="Open project workspace apps on current macOS Space.")
    parser.add_argument("project", nargs="?", default=None, help="Project name or path (defaults to cwd)")
    parser.add_argument("--drive-url", default=None, help="Override Google Drive folder URL")
    parser.add_argument("--dry-run", action="store_true", help="Print planned actions without executing")
    args = parser.parse_args()

    proj_dir = resolve_project_dir(args.project)
    proj_name = resolve_project_name(proj_dir)

    drive_url = args.drive_url
    drive_id = None
    if drive_url:
        m = re.search(r"/folders/([A-Za-z0-9_-]+)", drive_url)
        drive_id = m.group(1) if m else drive_url
    else:
        drive_url, drive_id, _ = extract_drive_url_and_id(proj_dir)

    print(f"Project: {proj_name} ({proj_dir})")
    print(handle_pulsar(proj_dir, args.dry_run))
    print(handle_obsidian(proj_dir, args.dry_run))
    print(handle_chrome(drive_url, drive_id, args.dry_run))
    print(handle_stickies(proj_name, args.dry_run))


if __name__ == "__main__":
    main()
