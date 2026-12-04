---
name: meeting-wrap-up
description: End-of-meeting wrap-up workflow: formats the Obsidian meeting note via format_obsidian_note, schedules any follow-up meeting via project-meeting, and drafts/sends a summary email (via Gmail) with action items per person, slide links, and next meeting details with timezone conversions after user review.
---

# Meeting Wrap-Up

Use this skill after a meeting to format your notes, schedule the follow-up meeting, and prepare a summary email for attendees.

## Step 1: Format the Obsidian Note

1. Run the **`format_obsidian_note`** skill on the meeting note.
2. Check the formatted note for any **follow-up meeting details** (date, time, attendees, Zoom link/room) and **slide deck links**.

## Step 2: Schedule Follow-Up Meeting (`project-meeting`)

1. If follow-up meeting details were not found in the note, prompt the user for them (date, time, duration if not 60 min, attendees, Zoom link/room).
2. Prepare the follow-up meeting using the **`project-meeting`** skill (which looks up emails/in-lab status in `vault/collaborators.md`), **but hold off on sending calendar invites until Step 4's review**.

## Step 3: Draft the Summary Email

1. Look up attendee emails and timezones in `vault/collaborators.md` (prompting if any are missing).
2. Draft a concise summary email addressed to the meeting attendees:
   - **Subject:** Use **sentence case** (only the first letter capitalized, except for proper nouns, e.g., `Fetal dev sync summary & follow-up (Nov 25, 2026)`).
   - **Items Discussed:** Very brief bulleted summary.
   - **Action Items:** Grouped by the person responsible.
   - **Slide Links:** Include any slide deck links from the formatted meeting note. Check sharing permissions via `gdrive` and, if any attendee lacks access, include granting **view** (`reader`) permission to the attendees in the staged changes.
   - **Next Meeting:** Date, time (with timezone conversions for attendees in different timezones), and Zoom link / room number.

## Step 4: Stage & Review Before Sending

1. Present the **staged changes** to the user for review:
   - Proposed calendar event(s) from `project-meeting`.
   - Proposed summary email (`To`, `Subject`, `Body`).
2. **Wait for user confirmation** (and apply any edits requested) before creating/sending the calendar invites and saving the Gmail draft or sending the email via the `gmail` plugin.
