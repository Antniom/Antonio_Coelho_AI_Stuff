# Moodle

Lets Claude read your Moodle: enrolled courses, upcoming deadlines, assignments and submission status, course contents and grades. It can also download course files such as PDFs. It works with any Moodle site that has the mobile app enabled, for example `ead.ulo.pt` (Universidade de Leiria e Oeste).

## Install

```
/plugin marketplace add Antniom/Antonio_Coelho_AI_Stuff
/plugin install moodle@antonio-coelho-ai-stuff
```

When you enable the plugin, Claude Code asks for:

| Setting | What to enter |
|---|---|
| **Moodle site** | Your Moodle's address, e.g. `ead.ulo.pt`. The host name is enough; a yearly path such as `/2026-27` is detected from the site's redirect. |
| **Moodle token** | Your personal mobile web service token (stored in Claude Code's credential store, not in settings). |
| **Download folder** | Optional. Defaults to `Downloads/Moodle` in your home folder. |

### In Cowork

Cowork doesn't show plugin settings. Install the plugin from Cowork's own plugin menu instead: add the marketplace `Antniom/Antonio_Coelho_AI_Stuff` there. Plugins installed with `/plugin` in Claude Code don't appear in Cowork. Then ask Claude to "set up Moodle". The `moodle_setup` tool opens a small window on your computer where you enter the site and token, and a Browse button for the download folder. The token is saved encrypted for your Windows user in `%APPDATA%\moodle-mcp\config.json` and is never typed into the chat. This also works in Claude Code, as an alternative to the settings.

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

- **`invalidtoken`**: the token was reset or mistyped. Get a new one and enter it with `moodle_setup` (or in the plugin's settings, then reconnect with `/mcp`).
- **Redirect error**: the site moved (e.g. a new academic-year path). Reconnect with `/mcp` to re-detect it.
- **Server fails to connect**: Python was not found. Install it from python.org with "Add python.exe to PATH" ticked.

The token is sent only to the site you configured, in the request body, and never follows redirects.
