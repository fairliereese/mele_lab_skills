---
name: open-project
description: Open a project's full workspace on the current macOS Desktop/Space — Pulsar editor, Obsidian vault (`vault/`), Google Drive folder in Chrome (closing any duplicate tabs elsewhere), and a macOS Stickies note with the project name. Use when the user asks to open a project or set up their project workspace.
---

# Open Project

Launches or consolidates a project's four workspace tools onto the **current macOS Desktop/Space**:

1. **Pulsar:** Opens `<proj_dir>` via `pulsar`. If a Pulsar window for the project is already open on a *different* Space, closes it and reopens it on the current Space.
2. **Obsidian:** Opens `<proj_dir>/vault` via `obsidian://open?path=...`. If `<proj_dir>/vault` does not exist, skips Obsidian with a note. If the vault is already open on a *different* Space, closes it and reopens it on the current Space.
3. **Google Chrome (Google Drive):** Reads the project's Google Drive folder URL from `vault/dashboard.md` (or `vault/collaborators.md`), closes any existing Chrome tabs matching that Drive folder ID across all windows, and opens a fresh Chrome window on the current Space.
4. **macOS Stickies:** Creates a Stickies note with the project name as its title/first line if one does not already exist.

## Project Resolution

- **Directory:** Uses the current workspace directory by default, or accepts a project name/path (bare names are resolved under `~/Documents/programming/mele_lab/projects/<name>`).
- **Project Name:** Uses `setup_settings.project_name` from `resources/resources.yml` if present; otherwise uses the basename of `<proj_dir>`.

## Usage

Run the helper script with `BypassSandbox: true` (required for macOS `osascript` / System Events / Chrome / Stickies GUI automation):

```bash
python3 /Users/fairliereese/.gemini/config/skills/open-project/scripts/open_project.py [project_name_or_path]
```

Optional flags:
- `--dry-run`: Preview what would be opened/closed without making changes.
- `--drive-url <url>`: Supply the Google Drive folder URL directly.

## Missing Google Drive Link

If the script outputs `Chrome: NEEDS_DRIVE_URL`:
1. Ask the user for the project's Google Drive folder URL.
2. Save the link to `<proj_dir>/vault/dashboard.md` (creating a `## Links` or `**Google Drive:** <url>` entry if needed).
3. Re-run `open_project.py` (or pass `--drive-url <url>`) so Chrome opens the Drive folder.
