# Mele Lab Skills

A collection of Antigravity agent skills for Mele Lab workflows—covering meetings, Obsidian notes, Google Slides, macOS workspace setup, and MareNostrum 5 (MN5) pipeline runs.

## Skills

### Meetings & Communication
- **`mele-lab-meeting`** — Creates, updates, and formats Google Calendar events on the Mele lab calendar using the group's `Name1 - Name2 - ...` title convention (automatically handling Catalan/Spanish accents), 60-minute default duration, and meeting link/room number in the description.
- **`project-meeting`** — Schedules a project meeting across both a personal calendar (with a descriptive project title and attendee invites resolved from `vault/collaborators.md`) and the Mele lab calendar (formatted via `mele-lab-meeting` without duplicate invites).
- **`meeting-wrap-up`** — End-of-meeting workflow that formats the Obsidian meeting note (`format_obsidian_note`), prepares a follow-up meeting (`project-meeting`), checks Google Slides sharing permissions, and drafts a summary email (with action items per person and timezone conversions) for review before sending.

### Notes, Slides & Workspace
- **`format_obsidian_note`** — Cleans stream-of-consciousness Obsidian daily/meeting notes into structured Markdown, discovers and links relevant Jupyter notebooks on GitHub, creates Google Drive shortcuts to referenced slide decks in collaborator folders, and adds bi-directional links across the vault.
- **`prep-slides`** — Copies the lab Google Slides template into the project's Drive folder as `YYMMDD_<desc>` (linking the previous deck under "Last time…") or opens an existing deck, extracts all figures from selected/recent Jupyter notebooks, and stacks them onto a new blank slide for easy sorting.
- **`open-project`** — Opens and consolidates a project's workspace onto the current macOS Desktop/Space: Pulsar editor, Obsidian `vault/`, the project's Google Drive folder in Chrome, and a macOS Stickies note.

### Compute (HPC)
- **`mn5-launch`** — Syncs local changes via Git (`commit`/`push` locally, `git pull` on MN5) and launches, monitors, or cancels Snakemake/Slurm pipelines on MareNostrum 5 inside a persistent `tmux` session.

## Setup & Notes for Labmates

1. **Installation:** Symlink or copy the desired skill folders into your agent skills directory (e.g., `~/.gemini/config/skills/`).
2. **Plugins:** Calendar, email, Drive, and Slides skills require the `gcalendar`, `gmail`, `gdrive`, and `gslides` plugins to be enabled and authenticated.
3. **Personalization:** Before using, update any hardcoded personal defaults in the `SKILL.md` files—such as calendar IDs, email addresses, Google Slides template ID, Drive subfolder name, and the MN5 username (`bsc083001`)—and note that several skills expect a project `vault/` containing `dashboard.md` and `collaborators.md`.
