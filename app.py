"""Local web server for JobShield AI."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import argparse
import json
import threading
import webbrowser
from model import train_model, analyze

STATIC=Path(__file__).parent/"static"
def make_handler(model,metrics):
    class Handler(BaseHTTPRequestHandler):
        def reply(self,content,status=200,mime="application/json"):
            self.send_response(status)
            self.send_header("Content-Type",mime+"; charset=utf-8")
            self.send_header("Content-Length",str(len(content)))
            self.send_header("X-Content-Type-Options","nosniff")
            self.end_headers()
            self.wfile.write(content)
        def json_reply(self,obj,status=200):
            self.reply(json.dumps(obj).encode(),status)
        def do_GET(self):
            assets={"/":("index.html","text/html"),"/style.css":("style.css","text/css"),"/app.js":("app.js","text/javascript")}
            if self.path=="/api/metrics": return self.json_reply(metrics)
            if self.path not in assets: return self.json_reply({"error":"Not found"},404)
            filename,mime=assets[self.path]
            self.reply((STATIC/filename).read_bytes(),mime=mime)
        def do_POST(self):
            if self.path!="/api/analyze": return self.json_reply({"error":"Not found"},404)
            try:
                length=int(self.headers.get("Content-Length","0"))
                if not 1<=length<=100000: raise ValueError("Invalid request size.")
                payload=json.loads(self.rfile.read(length))
                if not isinstance(payload,dict): raise ValueError("Invalid request.")
                self.json_reply(analyze(model,payload.get("description")))
            except (ValueError, TypeError, UnicodeDecodeError) as exc:
                self.json_reply({"error":str(exc)},400)
    return Handler

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--port",type=int,default=8000)
    parser.add_argument("--open",action="store_true")
    args=parser.parse_args()
    model,metrics=train_model()
    try: server=ThreadingHTTPServer(("127.0.0.1",args.port),make_handler(model,metrics))
    except OSError:
        server=ThreadingHTTPServer(("127.0.0.1",0),make_handler(model,metrics))
    url=f"http://127.0.0.1:{server.server_port}"
    print("JobShield AI is ready:",url,flush=True)
    print("Keep this window open. Press Ctrl+C to stop.",flush=True)
    if args.open: threading.Timer(.5,lambda:webbrowser.open(url)).start()
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()

if __name__=="__main__": main()
