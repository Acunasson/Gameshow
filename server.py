"""One in-memory quiz for a trusted home network."""
import json, secrets, socket, time, threading, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

root = Path(__file__).parent
questions = json.loads((root/'questions.json').read_text())
host = secrets.token_urlsafe(24)
port = int(os.getenv('PORT','8080'))
duration = int(os.getenv('SECONDS_PER_ROUND','30'))
lock = threading.Lock()
players = {}
index, phase, deadline = -1, 'lobby', 0

def play(data):
    global index, phase, deadline
    now = time.monotonic()
    if phase == 'open' and now >= deadline:
        phase = 'locked'
    key, action = data.get('key',''), data.get('action')
    admin = key == host
    if action == 'join':
        name = data['name'].strip()
        if phase != 'lobby':
            return dict(error='Spelet har redan börjat.')
        if not 0 < len(name) <= 18 or any(p['name'].casefold()==name.casefold() for p in players.values()):
            return dict(error='Välj ett annat namn.')
        key = secrets.token_urlsafe(24)
        players[key] = dict(name=name, score=0, choice=None, seq=0)
        return dict(key=key)
    me = players.get(key)
    if not admin and not me:
        return dict(guest=True)
    if action and data.get('round') == index and data.get('phase') == phase:
        if admin and action == 'advance':
            if phase in ('lobby','result') and players:
                if index+1 == len(questions):
                    phase='final'
                else:
                    index += 1
                    phase, deadline = 'open', now + duration
                    for p in players.values():
                        p.update(choice=None,seq=0)
            elif phase == 'locked':
                phase='result'
                for p in players.values():
                    p['score'] += int(p['choice']==questions[index][2])
            elif phase == 'final':
                index, phase = -1,'lobby'
                players.clear()
        elif me and action == 'vote' and phase == 'open':
            if data['choice'] in range(4) and type(data['seq']) is int and data['seq'] > me['seq']:
                me.update(choice=data['choice'],seq=data['seq'])
    state = dict(admin=admin, phase=phase, round=index, total=len(questions),
                 left=max(0,deadline-now), duration=duration,
                 count=sum(p['choice'] is not None for p in players.values()),
                 board=sorted([[p['name'],p['score']] for p in players.values()],key=lambda row:-row[1]))
    if me:
        state.update(me)
    if index >= 0:
        q, options, correct, reason = questions[index]
        state.update(q=q,options=options)
        if phase=='result':
            state.update(correct=correct,reason=reason)
    if admin:
        state['url']=url
    return state

class Handler(BaseHTTPRequestHandler):
    def send(self, body, mime):
        self.send_response(200)
        self.send_header('Content-Type',mime)
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path=='/':
            self.send((root/'index.html').read_bytes(),'text/html; charset=utf-8')
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path!='/game' or self.headers.get('Content-Type')!='application/json':
            return self.send_error(400)
        try:
            size=int(self.headers['Content-Length'])
            if not 0<size<=2048:
                raise ValueError()
            data=json.loads(self.rfile.read(size))
            with lock:
                result=play(data)
            self.send(json.dumps(result).encode(),'application/json')
        except (ValueError,TypeError,KeyError,AttributeError):
            self.send_error(400)

    def log_message(self,*args):
        pass

if __name__=='__main__':
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as sock:
        try:
            sock.connect(('192.0.2.1',80))
            address=sock.getsockname()[0]
        except OSError:
            address='127.0.0.1'
    url='http://%s:%s'%(os.getenv('LAN_IP',address),port)
    server=ThreadingHTTPServer(('0.0.0.0',port),Handler)
    print(f'Spelare   {url}\nVärd      http://localhost:{port}/#{host}',flush=True)
    server.serve_forever()
