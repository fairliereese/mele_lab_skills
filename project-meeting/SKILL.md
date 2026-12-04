---
name: project-meeting
description: Create a dual-calendar project meeting: one event on fairlie.reese@gmail.com with a nice project title and attendee invites (looked up from the workspace/vault or prompted), plus a corresponding event on the Mele lab calendar using the Name1 - Name2 - ... - NameN convention. Use when the user asks to schedule a project meeting across both calendars.
---

# Project Meeting (Dual-Calendar)

Use this skill when scheduling a project meeting that should appear on both your personal/dumpster calendar (`fairlie.reese@gmail.com`) and the Mele lab calendar (`fuj3m96qn54q1vu127tskc16js@group.calendar.google.com`).

## Step 1: Resolve Attendee Emails

1. Search `vault/collaborators.md` first (and then the rest of `vault/` or workspace) for email addresses and in-lab/external status of the named attendees.
2. If any attendee's email address cannot be found, **prompt the user** for the missing email(s) before creating the event.

## Step 2: Confirm Details Before Submitting

Before creating the events or sending invites, present a brief summary of both proposed events (calendar, title, date/time, duration, description, and attendees) and ask the user to confirm or edit any details.

## Step 3: Create the Project Event (`fairlie.reese@gmail.com`)

- **Calendar ID:** `fairlie.reese@gmail.com`
- **Title:** A clean, descriptive project title (e.g., `ENCODE fetal dev`). Do **not** include attendee names in the title.
- **Duration:** Default to **60 minutes (1 hour)** if no duration or end time is specified.
- **Description:** Include the **meeting link** (e.g., Zoom or Google Meet URL) or **physical room number** here.
- **Location:** Leave empty (do **not** put room numbers in the Location field).
- **Google Meet:** Only attach a Google Meet link if explicitly requested.
- **Attendees & Invites:** Add the resolved attendee emails and send calendar invites (`--send-updates all`).
- **Conflicts:** Create the event directly without checking for scheduling conflicts first.

## Step 4: Create the Corresponding Lab Calendar Event

- **If there are no in-lab collaborators** (besides Fairlie):
  - Create the event **only once** in the lab calendar `q8256ntu6lpql2f7ibvshsccls@group.calendar.google.com` (skipping `fairlie.reese@gmail.com` and `fuj3m96qn54q1vu127tskc16js@group.calendar.google.com`), with the project title, description, and attendee invites (`--send-updates all`).
- **If there are in-lab collaborators:**
  - Create the corresponding event using the **`mele-lab-meeting`** skill's formatting rules (with the same start/end time and description as Step 3), **without** adding attendees or sending invites (to avoid double-inviting).
