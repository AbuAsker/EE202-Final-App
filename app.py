"""EE202 study app: a local server plus an app window. Standard library only."""
import http.server, json, os, secrets, subprocess, sys, tempfile, threading, webbrowser

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "workspace")
PROGRESS = os.path.join(HERE, "progress.json")
PORT, TIMEOUT = 8202, 8
HOST = f"127.0.0.1:{PORT}"
TOKEN = secrets.token_urlsafe(24)      # without it any website could run code through this port
PYTHON = os.path.join(os.path.dirname(sys.executable), "python.exe") if os.name == "nt" else sys.executable
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
save_lock = threading.Lock()


def read(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return f.read()


def snapshot():
    return {e.name: (e.stat().st_mtime_ns, e.stat().st_size) for e in os.scandir(WORK) if e.is_file()}


def new_files(before):
    out = []
    for name, stamp in snapshot().items():
        if before.get(name) != stamp and len(out) < 6:
            with open(os.path.join(WORK, name), "rb") as f:
                raw = f.read(1500)
            try:
                text = None if name.endswith(".dat") else raw.decode("utf-8")
            except UnicodeDecodeError:
                text = None
            out.append({"name": name, "size": stamp[1], "text": text})
    return out


def execute(job):
    os.makedirs(WORK, exist_ok=True)
    if job["mode"] == "test":
        job["tests"] = EXERCISES[job["ex"]]
    before = snapshot()
    with tempfile.TemporaryDirectory() as tmp:
        meta_path, out_path = os.path.join(tmp, "meta.json"), os.path.join(tmp, "out.txt")
        result = {}
        with open(out_path, "wb") as out:
            proc = subprocess.Popen([PYTHON, "-I", "-X", "utf8", os.path.join(HERE, "runner.py"), meta_path],
                                    cwd=WORK, stdin=subprocess.PIPE, stdout=out, stderr=subprocess.STDOUT,
                                    creationflags=NO_WINDOW)
            try:
                proc.communicate(json.dumps(job).encode(), timeout=TIMEOUT)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
                result["timeout"] = True
        if os.path.exists(meta_path):
            with open(meta_path, encoding="utf-8") as f:
                result.update(json.load(f))
        with open(out_path, encoding="utf-8", errors="replace") as f:
            result["out"] = f.read(20_000).replace("\r\n", "\n")
    result["files"] = new_files(before)
    return result


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass                            # pythonw has no console to write to

    def reply(self, body, kind="application/json", status=200):
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Frame-Options", "DENY")
        self.end_headers()
        self.wfile.write(data)

    def allowed(self, need_token=True):
        ok = self.headers.get("Host") == HOST and (
            not need_token or secrets.compare_digest(self.headers.get("X-Token") or "", TOKEN))
        if not ok:
            self.reply('{"denied": true}', status=403)
        return ok

    def do_GET(self):
        if self.path == "/" and self.allowed(need_token=False):
            self.reply(read("index.html").replace("@@TOKEN@@", TOKEN), "text/html")
        elif self.path in ("/content", "/content.en") and self.allowed():
            self.reply(read(self.path[1:] + ".json"))
        elif self.path == "/progress" and self.allowed():
            self.reply(read("progress.json") if os.path.exists(PROGRESS) else "{}")
        elif self.path not in ("/", "/content", "/content.en", "/progress"):
            self.reply("{}", status=404)

    def do_POST(self):
        if not self.allowed():
            return
        size = int(self.headers.get("Content-Length") or 0)
        if size > 5_000_000:
            return self.reply("{}", status=413)
        body = json.loads(self.rfile.read(size))
        if self.path == "/run":
            self.reply(json.dumps(execute(body), ensure_ascii=False))
        elif self.path == "/progress":
            with save_lock:             # write then swap, so a crash never leaves a half file
                with open(PROGRESS + ".tmp", "w", encoding="utf-8") as f:
                    json.dump(body, f, ensure_ascii=False)
                os.replace(PROGRESS + ".tmp", PROGRESS)
            self.reply("{}")
        else:
            self.reply("{}", status=404)


class Server(http.server.ThreadingHTTPServer):
    allow_reuse_address = False         # on Windows reuse would let two copies share the port
    daemon_threads = True


def open_window():
    """Opens an app window and returns when it is closed. False if Edge/Chrome is missing."""
    roots = [os.environ.get(k, "") for k in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA")]
    for tail in (r"Microsoft\Edge\Application\msedge.exe", r"Google\Chrome\Application\chrome.exe"):
        for root in roots:
            exe = os.path.join(root, tail)
            if root and os.path.exists(exe):
                profile = os.path.join(tempfile.gettempdir(), "ee202_app_window")
                subprocess.run([exe, f"--app=http://{HOST}/", f"--user-data-dir={profile}",
                                "--no-first-run", "--no-default-browser-check", "--disable-background-mode",
                                "--disable-features=msEdgeStartupBoost", "--window-size=1360,880"])
                return True
    return False


if __name__ == "__main__":
    EXERCISES = {e["id"]: e["tests"] for e in json.loads(read("content.json"))["exercises"]}
    try:
        server = Server(("127.0.0.1", PORT), Handler)
    except OSError:                     # already running: just show the window again
        open_window() or webbrowser.open(f"http://{HOST}/")
        sys.exit()
    if "--serve" in sys.argv:
        server.serve_forever()
    threading.Thread(target=server.serve_forever, daemon=True).start()
    if not open_window():
        webbrowser.open(f"http://{HOST}/")
        threading.Event().wait()
