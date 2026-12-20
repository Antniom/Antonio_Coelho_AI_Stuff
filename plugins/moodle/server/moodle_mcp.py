#!/usr/bin/env python3
"""Moodle MCP server (stdio, standard library only).

Talks to any Moodle site through the Moodle mobile web service REST API.
The site and token are entered once with the moodle_setup tool (a local window)
and saved per user; MOODLE_SITE and MOODLE_TOKEN environment variables override.
Nothing but JSON-RPC is written to stdout.
"""
import base64
import datetime
import html
import io
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

SERVER_NAME = "moodle"
SERVER_VERSION = "1.0.0"
DEFAULT_PROTOCOL = "2025-06-18"
WS_PATH = "/webservice/rest/server.php"


# ---------------------------------------------------------------- config

def _env(name):
    value = (os.environ.get(name) or "").strip()
    # An unset plugin option can arrive as the literal placeholder.
    if not value or value.startswith("${"):
        return ""
    return value


# Saved settings, written by the moodle_setup tool. The token is encrypted
# with Windows DPAPI, so only this Windows user can read it. MOODLE_SITE /
# MOODLE_TOKEN / MOODLE_DOWNLOAD_DIR environment variables override it.

def _config_path():
    if os.name == "nt":
        root = os.environ.get("APPDATA") or os.path.expanduser("~")
    else:
        root = os.environ.get("XDG_CONFIG_HOME") or os.path.join(os.path.expanduser("~"), ".config")
    return os.path.join(root, "moodle-mcp", "config.json")


def _dpapi(data, protect):
    import ctypes
    from ctypes import wintypes

    class BLOB(ctypes.Structure):
        _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_char))]

    buf = ctypes.create_string_buffer(data, len(data))
    blob_in = BLOB(len(data), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char)))
    blob_out = BLOB()
    fn = ctypes.windll.crypt32.CryptProtectData if protect else ctypes.windll.crypt32.CryptUnprotectData
    if not fn(ctypes.byref(blob_in), None, None, None, None, 0x1, ctypes.byref(blob_out)):
        raise OSError("Windows could not encrypt/decrypt the saved token.")
    try:
        return ctypes.string_at(blob_out.pbData, blob_out.cbData)
    finally:
        ctypes.windll.kernel32.LocalFree(blob_out.pbData)


def _load_saved():
    try:
        with open(_config_path(), encoding="utf-8") as fh:
            cfg = json.load(fh)
    except (OSError, ValueError):
        return {}
    token = ""
    try:
        if cfg.get("token_dpapi"):
            token = _dpapi(base64.b64decode(cfg["token_dpapi"]), False).decode("utf-8")
        else:
            token = cfg.get("token", "")
    except Exception:
        token = ""
    return {"site": cfg.get("site", ""), "token": token, "download_dir": cfg.get("download_dir", "")}


def _save(site, token, download_dir=""):
    cfg = {"site": site, "download_dir": download_dir}
    if os.name == "nt":
        cfg["token_dpapi"] = base64.b64encode(_dpapi(token.encode("utf-8"), True)).decode("ascii")
    else:
        cfg["token"] = token
    path = _config_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(cfg, fh, indent=1)
    if os.name != "nt":
        os.chmod(path, 0o600)
    return path


def _settings():
    """Environment variables win when a token is set there; otherwise the saved file."""
    env = {"site": _env("MOODLE_SITE"), "token": _env("MOODLE_TOKEN"), "download_dir": _env("MOODLE_DOWNLOAD_DIR")}
    if env["token"]:
        env["source"] = "env"
        return env
    saved = _load_saved()
    return {
        "site": saved.get("site") or env["site"],
        "token": saved.get("token", ""),
        "download_dir": saved.get("download_dir") or env["download_dir"],
        "source": "saved",
    }


class ConfigError(Exception):
    pass


class MoodleError(Exception):
    pass


def _normalise_site(raw):
    if not raw:
        raise ConfigError(
            "No Moodle site is set. Call the moodle_setup tool to enter it "
            "(for example ead.ulo.pt)."
        )
    if "://" not in raw:
        raw = "https://" + raw
    parts = urllib.parse.urlsplit(raw)
    if not parts.hostname:
        raise ConfigError(f"'{raw}' is not a valid site address.")
    path = parts.path
    # Accept a pasted page URL such as .../login/index.php or .../my/.
    for marker in ("/login/", "/my/", "/course/", "/mod/", "/user/", "/webservice/", "/index.php"):
        idx = path.find(marker)
        if idx != -1:
            path = path[:idx]
    netloc = parts.hostname + (f":{parts.port}" if parts.port else "")
    return "https://" + netloc + path.rstrip("/")


class _SameHostRedirect(urllib.request.HTTPRedirectHandler):
    def __init__(self, host):
        self.host = host

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urllib.parse.urlsplit(newurl)
        if target.scheme != "https" or target.hostname != self.host:
            raise MoodleError("The site redirected to another host; check the site address.")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise MoodleError(
            "The site answered with a redirect on an authenticated request. "
            "Its address may have changed; restart the app (or /mcp reconnect in Claude Code) to re-detect it."
        )


class Moodle:
    def __init__(self):
        self._base = None
        self.site = None
        self.host = None
        self.token = None

    # -- setup ---------------------------------------------------------
    def _ensure(self):
        if self._base:
            return
        cfg = _settings()
        site = _normalise_site(cfg["site"])
        token = cfg["token"]
        if not token:
            raise ConfigError(
                "No Moodle token is set. Call the moodle_setup tool: it opens a window on this "
                "computer to enter the site and token (in Moodle: user menu > Preferences > "
                "Security keys, the 'Moodle mobile web service' key)."
            )
        self.site = site
        self.host = urllib.parse.urlsplit(site).hostname
        self.token = token
        self._base = self._discover_base(site)

    def _probe(self, prefix):
        url = prefix + WS_PATH + "?moodlewsrestformat=json"
        opener = urllib.request.build_opener(_NoRedirect())
        try:
            with opener.open(urllib.request.Request(url, method="GET"), timeout=20) as r:
                data = json.loads(r.read().decode("utf-8", "replace"))
        except Exception:
            return False
        return isinstance(data, dict) and ("exception" in data or "errorcode" in data)

    def _discover_base(self, site):
        """Find the Moodle root, following same-host redirects (e.g. a yearly path)."""
        candidates = [site]
        try:
            opener = urllib.request.build_opener(_SameHostRedirect(self.host))
            with opener.open(urllib.request.Request(site + "/", method="GET"), timeout=20) as r:
                final = r.geturl()
            fparts = urllib.parse.urlsplit(final)
            segs = [s for s in fparts.path.split("/") if s]
            for n in range(len(segs) + 1):
                candidates.append("https://" + fparts.netloc + ("/" + "/".join(segs[:n]) if n else ""))
        except MoodleError:
            raise
        except Exception:
            pass
        # Deepest path first: a yearly path like /2026-27 wins over the bare host.
        for prefix in sorted(set(candidates), key=len, reverse=True):
            if self._probe(prefix):
                return prefix
        raise MoodleError(
            f"Could not find the Moodle web service at {site}. Check the site address, "
            "and that the site has mobile web services enabled."
        )

    # -- calls ---------------------------------------------------------
    def _scrub(self, text):
        return text.replace(self.token, "***") if self.token else text

    def call(self, function, params=None):
        self._ensure()
        data = {"wstoken": self.token, "wsfunction": function, "moodlewsrestformat": "json"}
        data.update(_flatten(params or {}))
        req = urllib.request.Request(
            self._base + WS_PATH,
            data=urllib.parse.urlencode(data).encode(),
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            method="POST",
        )
        try:
            with urllib.request.build_opener(_NoRedirect()).open(req, timeout=60) as r:
                body = r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as exc:
            raise MoodleError(f"HTTP {exc.code} from the Moodle site.") from None
        except urllib.error.URLError as exc:
            raise MoodleError(self._scrub(f"Could not reach the Moodle site: {exc.reason}")) from None
        try:
            result = json.loads(body)
        except ValueError:
            raise MoodleError("The site did not return JSON; is this a Moodle site?") from None
        if isinstance(result, dict) and result.get("exception"):
            code = result.get("errorcode", "")
            msg = self._scrub(str(result.get("message", "")))
            if code == "invalidtoken":
                where = ("update it in the Moodle extension's settings (Settings > Extensions)"
                         if _settings().get("source") == "env" else "enter it with the moodle_setup tool")
                msg = msg.rstrip(".") + f". Create a new token (Moodle: Preferences > Security keys) and {where}."
            raise MoodleError(f"Moodle error {code}: {msg}")
        return result

    def download(self, fileurl):
        self._ensure()
        parts = urllib.parse.urlsplit(fileurl)
        if parts.scheme != "https" or parts.hostname != self.host:
            raise MoodleError("Refusing to send the token to a file on another host.")
        query = urllib.parse.parse_qsl(parts.query, keep_blank_values=True)
        query = [(k, v) for k, v in query if k != "token"] + [("token", self.token)]
        url = urllib.parse.urlunsplit(parts._replace(query=urllib.parse.urlencode(query)))
        try:
            with urllib.request.build_opener(_NoRedirect()).open(
                urllib.request.Request(url, method="GET"), timeout=120
            ) as r:
                body = r.read()
                ctype = r.headers.get_content_type()
        except urllib.error.HTTPError as exc:
            raise MoodleError(f"HTTP {exc.code} while downloading the file.") from None
        except urllib.error.URLError as exc:
            raise MoodleError(self._scrub(f"Download failed: {exc.reason}")) from None
        if ctype == "application/json" and body[:1] == b"{":
            try:
                err = json.loads(body)
                raise MoodleError(self._scrub(f"Moodle error {err.get('errorcode')}: {err.get('message')}"))
            except ValueError:
                pass
        return body, ctype


def _flatten(value, prefix=""):
    """Turn nested params into Moodle's key[0][name]=value form."""
    out = {}
    if isinstance(value, dict):
        items = value.items()
    elif isinstance(value, (list, tuple)):
        items = enumerate(value)
    else:
        if isinstance(value, bool):
            value = int(value)
        return {prefix: value}
    for k, v in items:
        key = f"{prefix}[{k}]" if prefix else str(k)
        out.update(_flatten(v, key))
    return out


# ---------------------------------------------------------------- helpers

def _when(ts):
    if not ts:
        return None
    return datetime.datetime.fromtimestamp(int(ts)).astimezone().isoformat(timespec="minutes")


_TAG = re.compile(r"<[^>]+>")


def _text(fragment, limit=1500):
    if not fragment:
        return ""
    t = html.unescape(_TAG.sub(" ", fragment))
    t = re.sub(r"\s+", " ", t).strip()
    return t if len(t) <= limit else t[:limit] + "…"


def _pick(d, keys):
    return {k: d.get(k) for k in keys if d.get(k) not in (None, "")}


# ---------------------------------------------------------------- tools

M = Moodle()


def t_site_info(_):
    info = M.call("core_webservice_get_site_info")
    out = _pick(info, ["sitename", "siteurl", "fullname", "username", "userid", "release", "lang"])
    out["web_service_base"] = M._base
    return out


def _courses():
    userid = M.call("core_webservice_get_site_info")["userid"]
    return M.call("core_enrol_get_users_courses", {"userid": userid})


def t_list_courses(args):
    rows = []
    for c in _courses():
        if not args.get("include_hidden") and c.get("hidden"):
            continue
        row = _pick(c, ["id", "shortname", "fullname", "progress", "completed"])
        row["startdate"] = _when(c.get("startdate"))
        row["enddate"] = _when(c.get("enddate"))
        rows.append(row)
    return rows


def t_upcoming(args):
    if args.get("course_id"):
        data = M.call("core_calendar_get_calendar_upcoming_view", {"courseid": args["course_id"]})
    else:
        data = M.call("core_calendar_get_calendar_upcoming_view")
    events = []
    for e in data.get("events", []):
        events.append({
            "name": e.get("name"),
            "course": (e.get("course") or {}).get("fullname"),
            "course_id": (e.get("course") or {}).get("id"),
            "type": e.get("modulename") or e.get("eventtype"),
            "starts": _when(e.get("timestart")),
            "overdue": e.get("overdue"),
            "url": e.get("url"),
            "description": _text(e.get("description"), 400),
        })
    return events


def t_assignments(args):
    ids = args.get("course_ids") or [c["id"] for c in _courses()]
    data = M.call("mod_assign_get_assignments", {"courseids": [int(i) for i in ids]})
    out = []
    for course in data.get("courses", []):
        for a in course.get("assignments", []):
            out.append({
                "course": course.get("fullname"),
                "course_id": course.get("id"),
                "assignment_id": a.get("id"),
                "cmid": a.get("cmid"),
                "name": a.get("name"),
                "due": _when(a.get("duedate")),
                "cutoff": _when(a.get("cutoffdate")),
                "allow_submissions_from": _when(a.get("allowsubmissionsfromdate")),
                "description": _text(a.get("intro")),
                "attachments": [f.get("filename") for f in a.get("introattachments", []) or []],
            })
    return out


def t_submission_status(args):
    data = M.call("mod_assign_get_submission_status", {"assignid": int(args["assignment_id"])})
    last = data.get("lastattempt") or {}
    sub = last.get("submission") or {}
    feedback = data.get("feedback") or {}
    return {
        "submission_status": sub.get("status"),
        "submitted_or_modified": _when(sub.get("timemodified")),
        "grading_status": last.get("gradingstatus"),
        "can_edit": last.get("canedit"),
        "grade": feedback.get("gradefordisplay") and _text(feedback.get("gradefordisplay")),
        "graded_on": _when(feedback.get("gradeddate")),
    }


def t_course_contents(args):
    sections = M.call("core_course_get_contents", {"courseid": int(args["course_id"])})
    out = []
    for s in sections:
        mods = []
        for m in s.get("modules", []):
            mod = {"cmid": m.get("id"), "name": m.get("name"), "type": m.get("modname"), "url": m.get("url")}
            files = [
                {"filename": c.get("filename"), "size": c.get("filesize"), "mimetype": c.get("mimetype")}
                for c in m.get("contents", []) or [] if c.get("type") == "file"
            ]
            if files:
                mod["files"] = files
            if args.get("include_descriptions") and m.get("description"):
                mod["description"] = _text(m.get("description"), 600)
            mods.append(mod)
        out.append({"section": s.get("name"), "summary": _text(s.get("summary"), 400), "modules": mods})
    return out


def _download_dir():
    d = _settings()["download_dir"]
    return os.path.expanduser(d) if d else os.path.join(os.path.expanduser("~"), "Downloads", "Moodle")


_UNSAFE = re.compile(r'[<>:"/\\|?*\x00-\x1f]')


def t_download(args):
    course_id = int(args["course_id"])
    match = (args.get("match") or "").lower()
    ext = (args.get("extension") or "").lower().lstrip(".")
    sections = M.call("core_course_get_contents", {"courseid": course_id})
    found = []
    for s in sections:
        for m in s.get("modules", []):
            for c in m.get("contents", []) or []:
                if c.get("type") != "file" or not c.get("fileurl"):
                    continue
                name = c.get("filename", "")
                if ext and not name.lower().endswith("." + ext):
                    continue
                if match and match not in (m.get("name", "") + " " + name).lower():
                    continue
                found.append((m.get("name"), c))
    if not found:
        return {"error": f"No file matching {args.get('match')!r} in course {course_id}. "
                         "Use moodle_course_contents to see the files."}
    module_name, content = found[0]
    body, ctype = M.download(content["fileurl"])
    out_dir = args.get("out_dir") or _download_dir()
    os.makedirs(out_dir, exist_ok=True)
    filename = _UNSAFE.sub("_", os.path.basename(content.get("filename") or "file")) or "file"
    path = os.path.join(out_dir, filename)
    with open(path, "wb") as fh:
        fh.write(body)
    result = {"module": module_name, "filename": filename, "bytes": len(body),
              "content_type": ctype, "saved_to": path}
    if len(found) > 1:
        result["other_matches"] = [f"{mn}: {c.get('filename')}" for mn, c in found[1:20]]
    return result


def t_grades(args):
    userid = M.call("core_webservice_get_site_info")["userid"]
    data = M.call("gradereport_user_get_grade_items", {"courseid": int(args["course_id"]), "userid": userid})
    out = []
    for g in data.get("usergrades", []):
        for item in g.get("gradeitems", []):
            out.append({
                "item": item.get("itemname") or item.get("itemtype"),
                "grade": item.get("gradeformatted"),
                "range": item.get("rangeformatted"),
                "percentage": item.get("percentageformatted"),
                "weight": item.get("weightformatted"),
                "feedback": _text(item.get("feedback"), 400),
            })
    return out


def t_call(args):
    params = args.get("params") or {}
    if isinstance(params, str):
        params = json.loads(params or "{}")
    return M.call(args["function"], params)


SETUP_SCRIPT = os.path.abspath(__file__)


def t_setup(args):
    """Open a small window on this computer to enter the site and token."""
    import subprocess
    current = _settings()
    proc = subprocess.run(
        [sys.executable, SETUP_SCRIPT, "--setup-dialog", current.get("site") or "ead.ulo.pt",
         current.get("download_dir") or ""],
        capture_output=True, text=True, encoding="utf-8", timeout=900,
        stdin=subprocess.DEVNULL,
    )
    out = (proc.stdout or "").strip()
    if proc.returncode != 0 or not out:
        err = (proc.stderr or "").strip().splitlines()
        return {"error": "The setup window could not be opened" + (f": {err[-1]}" if err else ".")}
    result = json.loads(out)
    if result.get("cancelled"):
        return {"status": "cancelled", "note": "Nothing was changed."}
    M._base = None
    M.token = None
    try:
        info = t_site_info({})
    except (ConfigError, MoodleError) as exc:
        return {"status": "saved, but the check failed", "error": str(exc)}
    return {"status": "saved and connected", "saved_to": result.get("path"),
            "site": info.get("siteurl"), "user": info.get("fullname")}


def _setup_dialog(site_default, dir_default):
    import tkinter as tk
    from tkinter import filedialog, ttk

    result = {"cancelled": True}
    root = tk.Tk()
    root.title("Moodle plugin setup")
    root.attributes("-topmost", True)
    root.resizable(False, False)
    frm = ttk.Frame(root, padding=14)
    frm.grid()
    site_v = tk.StringVar(value=site_default)
    token_v = tk.StringVar()
    dir_v = tk.StringVar(value=dir_default)
    ttk.Label(frm, text="Moodle site (e.g. ead.ulo.pt)").grid(row=0, column=0, sticky="w")
    ttk.Entry(frm, textvariable=site_v, width=48).grid(row=1, column=0, columnspan=2, sticky="we")
    ttk.Label(frm, text="Token: Moodle > Preferences > Security keys > Moodle mobile web service").grid(
        row=2, column=0, columnspan=2, sticky="w", pady=(10, 0))
    tok = ttk.Entry(frm, textvariable=token_v, width=48, show="•")
    tok.grid(row=3, column=0, columnspan=2, sticky="we")
    ttk.Label(frm, text="Download folder (empty = Downloads\\Moodle)").grid(
        row=4, column=0, columnspan=2, sticky="w", pady=(10, 0))
    ttk.Entry(frm, textvariable=dir_v, width=38).grid(row=5, column=0, sticky="we")

    def browse():
        d = filedialog.askdirectory(parent=root, initialdir=dir_v.get() or os.path.expanduser("~"))
        if d:
            dir_v.set(os.path.normpath(d))

    ttk.Button(frm, text="Browse…", command=browse).grid(row=5, column=1, padx=(6, 0))
    msg = ttk.Label(frm, text="", foreground="#b00020")
    msg.grid(row=6, column=0, columnspan=2, sticky="w", pady=(8, 0))

    def save():
        site, token = site_v.get().strip(), token_v.get().strip()
        if not site or not token:
            msg.config(text="Enter both the site and the token.")
            return
        try:
            site = _normalise_site(site)
        except ConfigError as exc:
            msg.config(text=str(exc))
            return
        result.clear()
        result["path"] = _save(site, token, dir_v.get().strip())
        root.destroy()

    btns = ttk.Frame(frm)
    btns.grid(row=7, column=0, columnspan=2, sticky="e", pady=(10, 0))
    ttk.Button(btns, text="Cancel", command=root.destroy).grid(row=0, column=0, padx=(0, 6))
    ttk.Button(btns, text="Save", command=save).grid(row=0, column=1)
    root.bind("<Return>", lambda e: save())
    tok.focus_set()
    root.after(200, lambda: (root.lift(), root.focus_force()))
    root.mainloop()
    print(json.dumps(result))


RO = {"readOnlyHint": True, "openWorldHint": True}
TOOLS = [
    ("moodle_setup", t_setup,
     "Connect or reconnect Moodle: opens a window on the user's computer to enter the Moodle site and "
     "token (never ask for the token in chat). Use when other tools say no token is set, or on invalidtoken.",
     {}, [], {"readOnlyHint": False, "destructiveHint": False, "openWorldHint": True}),
    ("moodle_site_info", t_site_info,
     "Check the Moodle connection: site name, address, Moodle release and the signed-in user.",
     {}, [], RO),
    ("moodle_list_courses", t_list_courses,
     "List the courses the user is enrolled in, with the course IDs other tools need.",
     {"include_hidden": {"type": "boolean", "description": "Also list courses hidden from the user's dashboard."}},
     [], RO),
    ("moodle_upcoming_events", t_upcoming,
     "Upcoming calendar events and deadlines (assignment due dates, quizzes, etc.), optionally for one course.",
     {"course_id": {"type": "integer", "description": "Only this course."}}, [], RO),
    ("moodle_assignments", t_assignments,
     "Assignments with due dates and descriptions, for all enrolled courses or the given course IDs.",
     {"course_ids": {"type": "array", "items": {"type": "integer"}, "description": "Course IDs; default all enrolled."}},
     [], RO),
    ("moodle_submission_status", t_submission_status,
     "The user's submission and grading status for one assignment (assignment_id from moodle_assignments).",
     {"assignment_id": {"type": "integer"}}, ["assignment_id"], RO),
    ("moodle_course_contents", t_course_contents,
     "Sections, activities and files of one course.",
     {"course_id": {"type": "integer"},
      "include_descriptions": {"type": "boolean", "description": "Include activity descriptions (longer output)."}},
     ["course_id"], RO),
    ("moodle_download_file", t_download,
     "Download a file (PDF, slides, etc.) from a course by a piece of its activity name or filename, and save it "
     "locally. Returns the saved path, which can then be read.",
     {"course_id": {"type": "integer"},
      "match": {"type": "string", "description": "Case-insensitive part of the activity name or filename."},
      "extension": {"type": "string", "description": "Only files with this extension, e.g. pdf."},
      "out_dir": {"type": "string", "description": "Folder to save into; default from settings or ~/Downloads/Moodle."}},
     ["course_id"], {"readOnlyHint": False, "destructiveHint": False, "openWorldHint": True}),
    ("moodle_grades", t_grades,
     "The user's grade items for one course (needs the site to allow the grade report web service).",
     {"course_id": {"type": "integer"}}, ["course_id"], RO),
    ("moodle_call_function", t_call,
     "Call any Moodle mobile web service function by name (e.g. mod_forum_get_forum_discussions). Prefer the "
     "named tools. Some functions CHANGE data (submitting work, posting, marking complete): ask the user "
     "before calling one of those.",
     {"function": {"type": "string"},
      "params": {"type": "object", "description": "Function parameters; nested lists and objects are allowed."}},
     ["function"], {"readOnlyHint": False, "destructiveHint": True, "openWorldHint": True}),
]
BY_NAME = {t[0]: t for t in TOOLS}


def _tool_list():
    return [{
        "name": name,
        "description": desc,
        "inputSchema": {"type": "object", "properties": props, "required": req},
        "annotations": ann,
    } for name, _, desc, props, req, ann in TOOLS]


# ---------------------------------------------------------------- JSON-RPC

def _send(msg):
    sys.stdout.write(json.dumps(msg, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def _handle(req):
    method = req.get("method")
    rid = req.get("id")
    params = req.get("params") or {}
    if rid is None:  # notification
        return
    if method == "initialize":
        _send({"jsonrpc": "2.0", "id": rid, "result": {
            "protocolVersion": params.get("protocolVersion") or DEFAULT_PROTOCOL,
            "capabilities": {"tools": {}},
            "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            "instructions": "Read-only access to the user's Moodle (courses, deadlines, assignments, "
                            "course files, grades). Start with moodle_list_courses to get course IDs.",
        }})
    elif method == "ping":
        _send({"jsonrpc": "2.0", "id": rid, "result": {}})
    elif method == "tools/list":
        _send({"jsonrpc": "2.0", "id": rid, "result": {"tools": _tool_list()}})
    elif method == "tools/call":
        tool = BY_NAME.get(params.get("name"))
        if not tool:
            _send({"jsonrpc": "2.0", "id": rid,
                   "error": {"code": -32602, "message": f"Unknown tool {params.get('name')}"}})
            return
        try:
            out = tool[1](params.get("arguments") or {})
            text, is_error = json.dumps(out, ensure_ascii=False, indent=1), False
        except (ConfigError, MoodleError) as exc:
            text, is_error = str(exc), True
        except Exception as exc:  # keep the server alive
            text, is_error = M._scrub(f"{type(exc).__name__}: {exc}"), True
        _send({"jsonrpc": "2.0", "id": rid,
               "result": {"content": [{"type": "text", "text": text}], "isError": is_error}})
    else:
        _send({"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": f"Method not found: {method}"}})


def main():
    sys.stdin = io.TextIOWrapper(sys.stdin.buffer, encoding="utf-8", errors="replace")
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", newline="\n")
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except ValueError:
            _send({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}})
            continue
        for r in req if isinstance(req, list) else [req]:
            _handle(r)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--setup-dialog":
        _setup_dialog(*(sys.argv[2:4] + ["", ""])[:2])
    else:
        main()
