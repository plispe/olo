"""What the checks of a running tsession share (firefox-check, tracker-check)."""
import json, os, re, runpy, signal, socket, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
CTRL, SHIFT, SUPER, ENTER, DOWN, ESC = 29, 42, 125, 28, 108, 1


def wait(test, seconds=5):
    end = time.monotonic() + seconds
    while not (found := test()) and time.monotonic() < end:
        time.sleep(0.05)
    return found


class Desktop:
    def __init__(self, name):
        signal.alarm(80)  # Ends a run that hangs.
        self.name, self.dir, self.failed = name, os.environ["TSESSION_DIR"], []
        self.tools = runpy.run_path(os.path.join(HERE, "tsession"), run_name="tsession")
        self.env = json.load(open(os.path.join(self.dir, "desks", name, "env.json")))
        self.server = self.server_pid()

    def server_pid(self):
        log = open(os.path.join(self.dir, "desks", self.name, "app_server.log")).read()
        return re.findall(r"app_server started \(pid (\d+)\)", log)[-1]

    def ts(self, *a):
        subprocess.run([sys.executable, os.path.join(HERE, "tsession"), a[0], self.name, *a[1:]], check=True, stdout=subprocess.DEVNULL)

    def shot(self, picture):
        self.ts("shot", os.path.join(self.dir, picture))

    def ipc(self, **request):
        reply = self.tools["ipc"](self.name, request)
        if reply.get("type") == "error":
            sys.exit(f"{request}: {reply}")
        return reply

    def windows(self):
        return self.ipc(type="list_windows")["windows"]

    def app(self, pid, **request):
        """Asks a kit app by its menu socket (crates/kit-base/src/commands.rs)."""
        with socket.socket(socket.AF_UNIX) as s:
            s.settimeout(5)
            s.connect(os.path.join(self.env["XDG_RUNTIME_DIR"], f"olo-menus-{pid}.sock"))
            s.sendall(json.dumps(request).encode() + b"\n")
            return json.loads(s.makefile().readline())

    def key(self, *codes):
        self.tools["press"](self.name, list(codes))

    def click(self, x, y, button=0x110, times=1):
        self.tools["move"](self.name, x, y)
        for _ in range(times):
            for pressed in (True, False):
                self.tools["synth"](self.name, [{"type": "button", "button": button, "pressed": pressed}])
                time.sleep(0.05)
        time.sleep(0.15)

    def check(self, what, ok, seen=""):
        print("ok  " if ok else "FAIL", what, "" if ok else seen, flush=True)
        if not ok:
            self.failed.append(what)

    def finish(self):
        self.check("app_server never restarted", self.server_pid() == self.server)
        sys.exit(1 if self.failed else 0)
