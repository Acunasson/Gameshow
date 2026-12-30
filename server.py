"""One in-memory quiz for a trusted home network. Run with python3 server.py."""
import json
import os
import secrets
import socket
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from preview import preview

ROOT = Path(__file__).parent
QUESTIONS = json.loads((ROOT / "questions.json").read_text(encoding="utf-8"))
ASSETS = {
    "/": ("index.html", "text/html"),
    "/style.css": ("style.css", "text/css"),
    "/app.js": ("app.js", "text/javascript"),
}


class Quiz:
    def __init__(self, url, duration=30):
        if not 1 <= duration <= 600:
            raise ValueError("Välj mellan 1 och 600 sekunder.")
        self.url = url
        self.duration = duration
        self.host = secrets.token_urlsafe(24)
        self.lock = threading.Lock()
        self.players = {}
        self.reset()

    def reset(self):
        self.players.clear()
        self.index = -1
        self.phase = "lobby"
        self.deadline = 0

    def join(self, name):
        if self.phase != "lobby":
            return dict(error="Spelet har redan börjat.")
        name = " ".join(name.split())
        if not 0 < len(name) <= 18 or not name.isprintable():
            return dict(error="Skriv ett namn med 1–18 tecken.")
        if any(p["name"].casefold() == name.casefold() for p in self.players.values()):
            return dict(error="Namnet är upptaget. Välj ett annat.")
        key = secrets.token_urlsafe(24)
        self.players[key] = dict(name=name, score=0, choice=None, seq=0)
        return dict(key=key)

    def advance(self, now):
        if self.phase in ("lobby", "result") and self.players:
            if self.index + 1 == len(QUESTIONS):
                self.phase = "final"
                return
            self.index += 1
            self.phase = "open"
            self.deadline = now + self.duration
            for player in self.players.values():
                player.update(choice=None, seq=0)
        elif self.phase == "locked":
            self.phase = "result"
            correct = QUESTIONS[self.index][2]
            for player in self.players.values():
                player["score"] += int(player["choice"] == correct)
        elif self.phase == "final":
            self.reset()

    def play(self, data):
        # Serialize requests so that a late vote cannot race with scoring.
        with self.lock:
            now = time.monotonic()
            if self.phase == "open" and now >= self.deadline:
                self.phase = "locked"
            key, action = data.get("key", ""), data.get("action")
            if action == "join":
                return self.join(data["name"])
            admin = key == self.host
            me = self.players.get(key)
            if not admin and not me:
                return dict(guest=True)

            # Ignore double-clicks and requests delayed past a phase change.
            if data.get("round") == self.index and data.get("phase") == self.phase:
                if admin and action == "lock" and self.phase == "open":
                    if all(p["choice"] is not None for p in self.players.values()):
                        self.phase = "locked"
                elif admin and action == "advance":
                    self.advance(now)
                elif me and action == "vote" and self.phase == "open":
                    choice, seq = data["choice"], data["seq"]
                    if (type(choice) is int and choice in range(4)
                            and type(seq) is int and me["seq"] < seq < 2**53):
                        me.update(choice=choice, seq=seq)
            return self.snapshot(now, me, admin)

    def snapshot(self, now, me, admin):
        board = [[p["name"], p["score"]] for p in self.players.values()]
        choices = [p["choice"] for p in self.players.values()]
        state = dict(
            admin=admin, phase=self.phase, round=self.index, total=len(QUESTIONS),
            left=max(0, self.deadline-now), duration=self.duration,
            count=len(choices)-choices.count(None),
            board=sorted(board, key=lambda row: -row[1]),
        )
        if me:
            state.update(me)
        if self.index >= 0:
            q, options, correct, reason = QUESTIONS[self.index]
            state.update(q=q, options=options)
            if self.phase == "result":
                state.update(correct=correct, reason=reason,
                             votes=[choices.count(i) for i in range(len(options))])
        if admin:
            state["url"] = self.url
        return state


class Handler(BaseHTTPRequestHandler):
    def send(self, body, mime):
        self.send_response(200)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ASSETS:
            name, mime = ASSETS[self.path]
            self.send((ROOT / name).read_bytes(), mime)
        elif self.path == "/demo":
            self.send(preview().encode(), "text/html")
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != "/game" or self.headers.get("Content-Type") != "application/json":
            return self.send_error(400)
        try:
            size = int(self.headers["Content-Length"])
            if not 0 < size <= 2048:
                raise ValueError()
            data = json.loads(self.rfile.read(size))
            result = self.server.quiz.play(data)
            self.send(json.dumps(result).encode(), "application/json")
        except (ValueError, TypeError, KeyError, AttributeError):
            self.send_error(400)

    def log_message(self, *args):
        pass


def local_address():
    if os.getenv("LAN_IP"):
        return os.environ["LAN_IP"]
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        try:
            sock.connect(("192.0.2.1", 80))
            return sock.getsockname()[0]
        except OSError:
            return "127.0.0.1"


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8080"))
    quiz = Quiz(f"http://{local_address()}:{port}", int(os.getenv("SECONDS_PER_ROUND", "30")))
    with ThreadingHTTPServer(("0.0.0.0", port), Handler) as server:
        server.quiz = quiz
        print(f"Spelare   {quiz.url}\nVärd      http://localhost:{port}/#{quiz.host}")
        print(f"Demo      http://localhost:{port}/demo", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
