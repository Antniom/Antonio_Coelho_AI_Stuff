# Moodle

Lets Claude read your Moodle: enrolled courses, upcoming deadlines, assignments and submission status, course contents and grades. It can also download course files such as PDFs. It works with any Moodle site that has the mobile app enabled, for example `ead.ulo.pt` (Universidade de Leiria e Oeste).

## Install

```
/plugin marketplace add Antniom/Antonio_Coelho_AI_Stuff
/plugin install moodle@antonio-coelho-ai-stuff
```

In **Cowork**, install it from Cowork's plugin menu instead: add the marketplace `Antniom/Antonio_Coelho_AI_Stuff` there. Plugins installed with `/plugin` in Claude Code don't show up in Cowork.

### Connecting your Moodle

Ask Claude to **"set up Moodle"**. The `moodle_setup` tool opens a small window on your computer with these fields:

| Field | What to enter |
|---|---|
| **Moodle site** | Your Moodle's address, e.g. `ead.ulo.pt`. The host name is enough; a yearly path such as `/2026-27` is detected from the site's redirect. |
| **Token** | Your personal mobile web service token (see below). It never goes through the chat. |
| **Download folder** | Optional, with a Browse button. Defaults to `Downloads\Moodle`. |

The settings are saved once per computer, in `%APPDATA%\moodle-mcp\config.json`, so Claude Code and Cowork share them. The token is encrypted so only your Windows user can read it. The plugin has no settings screen of its own, because Cowork drops plugin servers that use plugin settings.

### Getting your token

1. Sign in to your Moodle in a browser.
2. Open the user menu, then **Preferences** > **Security keys** (`/user/managetoken.php`).
3. Copy the key for **Moodle mobile web service**. If it is not listed, sign in once with the Moodle mobile app and reload the page.

Treat the token like a password: anyone with it can act as you in Moodle. You can reset it on the same page.

## Tools

| Tool | What it does |
|---|---|
| `moodle_setup` | Opens a window to enter or change the site and token |
| `moodle_site_info` | Checks the connection and shows who you are signed in as |
| `moodle_list_courses` | Your courses and their IDs |
| `moodle_upcoming_events` | Upcoming deadlines and calendar events |
| `moodle_assignments` | Assignments with due dates and descriptions |
| `moodle_submission_status` | Your submission and grading status for one assignment |
| `moodle_course_contents` | Sections, activities and files of a course |
| `moodle_download_file` | Downloads a course file by name and returns its local path |
| `moodle_grades` | Your grade items for a course |
| `moodle_call_function` | Any other mobile web service function (Claude asks before anything that changes data) |

## Requirements

- Windows with Python 3.8 or newer on PATH (`python`, `py -3` or `python3`). No packages are needed.
- Your Moodle must allow the mobile app (mobile web services). Some sites disable functions such as the grade report.

## Troubleshooting

- **`invalidtoken`**: the token was reset or mistyped. Get a new one and enter it with `moodle_setup`.
- **Redirect error**: the site moved (e.g. a new academic-year path). Restart the app, or reconnect with `/mcp` in Claude Code, to re-detect it.
- **Server fails to connect**: Python was not found. Install it from python.org with "Add python.exe to PATH" ticked.

The token is sent only to the site you configured, in the request body, and never follows redirects.
