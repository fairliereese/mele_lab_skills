---
name: prep-slides
description: Create a new Google Slides presentation from the lab template (or open an existing deck) in the project's Google Drive folder and append a slide stacked with all figures extracted from selected or recently edited Jupyter notebooks. Use when preparing a meeting slide deck, creating a YYMMDD_<desc> presentation, or dumping notebook plots into Google Slides.
---

# Prep Slides Skill

Prepare a meeting Google Slides presentation from the master template deck (`prep_slides_template`, ID `1WAz9LrW9JcgGngnsslTZc1fIDPzRUi0Wsen6ubw8QSo`)—or append to an existing presentation—and stack all figures from selected Jupyter notebooks onto a final scratch slide for easy editing.

## Prerequisites

- `gdrive` and `gslides` CLIs must be initialized (run each in a separate command; never chain `gdrive` and `gslides` in the same shell command because each injects its own credentials).
- Master template presentation: `1WAz9LrW9JcgGngnsslTZc1fIDPzRUi0Wsen6ubw8QSo` (`prep_slides_template`), containing:
  1. **Title slide** (with `Fairlie Reese`, `Meeting purpose`, `Date`, `Title`)
  2. **Last time…** slide
  3. **Data / text + figures + bottom citation** slide
  4. **Conclusions / Open questions / Future directions** slide

---

## Workflow

### 1. Determine Target Presentation (New vs. Existing)

- **If the user provides an existing Google Slides URL/ID**:
  - Extract `<PRESENTATION_ID>` (the segment between `/d/` and `/edit`).
  - Skip Step 2 and Step 3—do **not** copy the template or add template slides. Go straight to **Step 4** to append the notebook image-dump slide at the end.
- **If creating a new presentation**:
  - Format the title as `YYMMDD_<brief>_<desc>_<of>_<analysis>` using today's date (e.g., `261126_small_rna_pirna_clusters`).

### 2. Find (or Save) the Project's Google Drive Folder & Fairlie Subfolder

1. Read `vault/dashboard.md` (and `vault/collaborators.md` if linked from `dashboard.md`) to find the project's Google Drive folder URL/ID.
2. **If missing**:
   - Ask the user for the project's Google Drive folder link.
   - Once provided, update `vault/dashboard.md` with the Drive link so future runs find it automatically.
3. Extract `<PROJECT_FOLDER_ID>` from the Drive folder URL (`/folders/<PROJECT_FOLDER_ID>`).
4. List `<PROJECT_FOLDER_ID>` to find a subfolder matching `fairlie` (case-insensitive, e.g., `fairlie`, `Fairlie`, `FAIRLIE`):
   ```bash
   gdrive readonly ls <PROJECT_FOLDER_ID>
   ```
   - **If not found**, create it:
     ```bash
     gdrive mutate mkdir "Fairlie" --parent <PROJECT_FOLDER_ID>
     ```
   - Use that subfolder's ID as `<TARGET_FOLDER_ID>`.

### 3. Copy the Master Template Deck & Link "Last time…"

1. Before or after copying, find the most recent **previous** presentation in `<TARGET_FOLDER_ID>` (excluding the newly created deck and `prep_slides_template`):
   ```bash
   gdrive readonly search --parent-id <TARGET_FOLDER_ID> --type presentation
   ```
   Pick the most recently modified presentation `<PREV_PRES_ID>` (`https://docs.google.com/presentation/d/<PREV_PRES_ID>/edit`).
2. Copy `prep_slides_template` into `<TARGET_FOLDER_ID>` with the new `YYMMDD_...` title:
   ```bash
   gdrive mutate cp 1WAz9LrW9JcgGngnsslTZc1fIDPzRUi0Wsen6ubw8QSo "<YYMMDD_title>" --parent <TARGET_FOLDER_ID>
   ```
   Capture the new `<PRESENTATION_ID>` from the command output (or `gdrive readonly search --parent-id <TARGET_FOLDER_ID> --name-contains "<YYMMDD_title>"`).
3. If `<PREV_PRES_ID>` was found, link the `"Slides"` text on Slide 2 (`Last time…`, body element `textbox_1795702517916901000_4`) to `https://docs.google.com/presentation/d/<PREV_PRES_ID>/edit` via `gslides mutate batch` (`updateTextStyle` with `link.url` on the `"Slides"` character range; if `gslides mutate batch` does not support raw `updateTextStyle`, append the URL inline next to `"Slides"` via `gslides mutate update-text`).

### 4. Discover & Select Jupyter Notebooks

1. **If the user provided notebook paths or GitHub URLs**: use those directly.
2. **If no notebooks were specified**:
   - Scan the current workspace for `.ipynb` files modified in the **past 4 days**, excluding heavy/generated directories:
     ```bash
     find . -maxdepth 4 -name "*.ipynb" -mtime -4 \
       -not -path "*/data/*" -not -path "*/results/*" \
       -not -path "*/.snakemake/*" -not -path "*/.git/*" \
       -not -path "*/.venv/*" -not -path "*/venv/*"
     ```
     (Also check `git status --short` for modified `.ipynb` files.)
   - **If none are found**: ask the user to provide `.ipynb` paths or GitHub URLs.
   - **If one or more are found**: present the discovered list to the user and ask which notebooks to include before extracting images.

### 5. Extract Images & Stack onto a New Slide

1. Run the helper script to extract all `image/png` and `image/jpeg` outputs from the selected notebooks into a clean temp folder:
   ```bash
   rm -rf /tmp/prep_slides_imgs
   python3 /Users/fairliereese/.gemini/config/skills/prep-slides/scripts/extract_nb_images.py \
     <nb1.ipynb> [<nb2_or_github_url> ...] --out-dir /tmp/prep_slides_imgs
   ```
   *(If a GitHub URL was passed, `extract_nb_images.py` automatically converts `github.com/.../blob/...` to `raw.githubusercontent.com/...`.)*
2. Add a blank slide at the end of the presentation (using `gslides` in its own command):
   ```bash
   gslides mutate add-slide <PRESENTATION_ID> --layout BLANK --json
   ```
   Read the created `<SLIDE_ID>` from the JSON output.
3. Insert every extracted image onto `<SLIDE_ID>`—piling them all in one stack so the user can easily sort, delete unwanted plots, and drag keepers onto the other slides:
   ```bash
   for img in /tmp/prep_slides_imgs/*; do
     gslides mutate insert-image-from-file <PRESENTATION_ID> --slide <SLIDE_ID> --file "$img"
   done
   ```

### 6. Report Back

Provide:
- The clickable Google Slides link: `https://docs.google.com/presentation/d/<PRESENTATION_ID>/edit`
- Whether a new presentation was created from `prep_slides_template` or an existing deck was updated
- Which notebooks were scanned and how many images were stacked onto the final slide
