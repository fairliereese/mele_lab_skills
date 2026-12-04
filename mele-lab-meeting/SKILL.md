---
name: mele-lab-meeting
description: Create, update, and reformat Google Calendar work meeting events using the group's standard format (Name1 - Name2 - ... - NameN titles, meeting link or room number in description, 60-minute default duration, and target work calendar). Use when the user asks to schedule, create, update, or format a work meeting.
---

# Work Meeting Formatting

Use this skill whenever creating, updating, or reformatting a work meeting in Google Calendar (via the `gcalendar` plugin).

## Target Calendar

- **Calendar ID:** `fuj3m96qn54q1vu127tskc16js@group.calendar.google.com`
- Always create or update work meetings on this calendar.

## Event Format

- **Title:** `Name1 - Name2 - ... - NameN` (e.g., `Fairlie - Maria - Joan`).
  - Use first names (or standard group identifiers) separated by ` - `.
  - **Accents:** Attendees are often Catalan/Spanish; automatically add the correct diacritics/accents to names if the user omits them (e.g., `Alvaro` → `Álvaro`).
- **Duration:** Default to **60 minutes (1 hour)** if no duration or end time is specified.
- **Description:** Include the **meeting link** (e.g., Zoom or Google Meet URL) or **physical room number** here.
- **Location:** Leave empty (do **not** put room numbers in the Location field, as work room numbers are not on Google Maps).
- **Google Meet:** Only attach a Google Meet link if explicitly requested.
- **Attendees & Invites:** If attendees are provided, add them and send calendar invites.
- **Conflicts:** Create or update the event directly without checking for scheduling conflicts first.
