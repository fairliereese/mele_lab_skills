---
name: format_obsidian_note
description: Formats, beautifies, and integrates Obsidian daily and meeting notes. Cleans stream-of-consciousness text into polished notes, links relevant Jupyter notebooks on GitHub, shortcuts Google Drive slide decks into collaborator folders, and integrates notes bi-directionally across the vault.
---

# Format Obsidian Note Skill

Use this skill whenever formatting, updating, or beautifying daily notes and meeting sync notes in the Obsidian vault (e.g. `vault/YYYY-MM-DD.md`).

## 1. Daily Note Structure & Beautification

Transform raw, stream-of-consciousness meeting or daily notes into clean, structured Markdown following these standards:

### Frontmatter
Every daily note must begin with YAML frontmatter:
```yaml
---
creation_date: YYYY-MM-DD
tags: [<project_name>, daily_notes, meeting, <specific_topics>]
status: active
parent: [[dashboard]]
---
```

### Title
Follow the frontmatter with an H1 title summarizing the core topics:
```markdown
# Daily Notes & Meeting Sync: <Topical Summary> — <Month Day, Year>
```

### Standard Sections
Organize the note with logical markdown headings:
1. `## Overview & Context`: 1-2 sentence high-level summary and key bullet takeaways.
2. `## <Topical Headings>`: Group related discussion points under numbered or descriptive sections (e.g., `## 1. Small RNA & mRNA Data Integration`, `## 2. Prostate Histology & Diabetes Associations`).
   - Fix grammar, typos, and stream-of-consciousness fragments into clear, precise sentences.
   - Use bold text (`**text**`) for emphasis, never italics.
   - Use standard bullet points (`*` or `-`) for discussion points and tasks.
   - Use blockquotes (`>`) for direct quotes or excerpts.
3. `## Relevant Code & Notebooks`: Explicit links to analysis and data processing notebooks on GitHub (see section 2).
4. `## Action Items & Next Steps`: Group tasks under:
   - `### To Do`
   - `### In Progress`
   - `### Completed & Tabled Items`

---

## 2. Notebook Discovery & GitHub Linking

Make analysis code directly browsable from the Obsidian vault by linking Jupyter notebooks on GitHub.

### Discovery Logic:
1. **Project Directory Scan**: Scan the current project directory (e.g., `analysis/`, `processing/`, or any `.ipynb` files in the repo) for notebooks matching the topics, methodologies, or genes/modalities discussed in the note, prioritizing recently modified notebooks (`git status` or file timestamps).
   - **Time & Scope Cap**: Keep the scan fast (under ~5–10 seconds) by limiting depth/scope (e.g., `git status` or `find` with `-maxdepth 3` / `-mtime -14`, excluding `data/`, `results/`, `.snakemake/`, and conda/venv directories). If the scan exceeds the time cap, skip it and rely on `git status` or explicitly pasted paths.
2. **Pasted Paths**: Also resolve any `.ipynb` file paths or notebook references explicitly pasted in the note.
3. **Link Placement**:
   - Link inline within the relevant bullet point (e.g., `* Implemented piRNA characterization -> [pirna_characterization.ipynb](https://github.com/...)*`).
   - Also list them under the `## Relevant Code & Notebooks` section.

### GitHub URL Conversion:
- Determine the remote repository from git config (e.g., `git@github.com:fairliereese/topics_gtex.git` -> `https://github.com/fairliereese/topics_gtex`).
- Determine the current active git branch (e.g., `explore_topics`).
- Format the link as:
  ```
  https://github.com/<owner>/<repo>/blob/<active_branch>/<path_to_notebook>.ipynb
  ```
  *(Note: If the notebook is not yet committed to GitHub, still format the URL against the current branch so it becomes live once pushed).*

---

## 3. Google Drive Slide Symlinking

Automatically link and shortcut Google Slide decks referenced in the note into the project's shared Google Drive directory.

### Project Metadata Lookup (`vault/collaborators.md`):
1. Read `vault/collaborators.md` (as specified in `vault/GEMINI.md`) to obtain:
   - The **Google Drive folder URL or ID** for the project.
   - The **collaborators' names and email addresses**.
2. **If `vault/collaborators.md` or the Google Drive link is missing**:
   - **Ask the user** for the project's Google Drive folder link (and any collaborator emails if needed).
   - Once provided, create or update `vault/collaborators.md` with the link and collaborator info so future runs have it automatically.

### Procedure using `gdrive` CLI:
1. **Extract File ID**: Identify Google Slides URLs in the note (`https://docs.google.com/presentation/d/<FILE_ID>/...`).
2. **Inspect Metadata**: Run `gdrive readonly info <FILE_ID>` to get the deck name and owner email.
3. **Identify Collaborator**:
   - Match the owner email against `vault/collaborators.md` to determine who owns/created the slides (e.g., `Fairlie`, `Irepan`, `Ole`).
   - Match the collaborator name to existing subfolders or shortcuts in the project's Google Drive folder (`gdrive readonly ls <PROJECT_DRIVE_FOLDER_ID>`).
4. **Create Folder if Missing**:
   - If the collaborator does not have a folder in the project's Drive folder, create one using:
     ```bash
     gdrive mutate mkdir "<Collaborator_Name>" --parent <PROJECT_DRIVE_FOLDER_ID>
     ```
5. **Check for Existing Shortcut / File**:
   - Check if the presentation or a shortcut to it already exists in the collaborator's folder:
     ```bash
     gdrive readonly ls <COLLABORATOR_FOLDER_ID>
     ```
6. **Create Shortcut**:
   - If not already present, create a shortcut in that folder:
     ```bash
     gdrive mutate create-shortcut <FILE_ID> <COLLABORATOR_FOLDER_ID>
     ```
7. **Document in Note**: Keep the direct Google Slide link in the formatted daily note.

---

## 4. Vault Integration & Bi-directional Linking

Ensure the note is seamlessly integrated into the knowledge graph without creating orphan notes:

1. **Upward Linking**: Link back to the parent dashboard via `parent: [[dashboard]]`.
2. **Contextual Wikilinks**:
   - Collaborators: `[[irepan|Irepan]]`, `[[ole|Ole]]`, etc.
   - Task Roadmaps: Link to specific task roadmaps (e.g., `[[small_rna_nmf/roadmap]]`, `[[qtl_mapping/roadmap]]`).
   - Previous Notes: Cross-reference relevant previous daily notes (e.g., `[[2026-11-09]]`).
   - Literature: Link to papers in `vault/literature/` (e.g., `[[literature/ramdhani_2020_tensor_decomposition]]`).
3. **Cross-Reference in Existing Roadmaps**:
   - Open relevant roadmap files (e.g., `vault/small_rna_nmf/roadmap.md`) and log recent syncs, status updates, or newly agreed action items, pointing back to `[[YYYY-MM-DD]]`.
