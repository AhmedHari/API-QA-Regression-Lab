"""Isolated fictional inventory API with two deliberate baseline defects."""
import argparse
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import re
import threading


class Inventory:
    def __init__(self,baseline=False):
        self.baseline=baseline
        self.stock={"SKU-1":10}
        self.reservations={}
        self.lock=threading.Lock()
        self.sequence=0

    def get(self,sku):
        with self.lock:
            if sku not in self.stock:return 404,{"error":"unknown sku"}
            return 200,{"sku":sku,"available":self.stock[sku]}

    def reserve(self,payload):
        if not isinstance(payload,dict):return 400,{"error":"object required"}
        sku,quantity=payload.get("sku"),payload.get("quantity")
        if not isinstance(sku,str) or type(quantity) is not int:return 400,{"error":"invalid request"}
        # Deliberate baseline defect QA-001: positive validation missing.
        if not self.baseline and quantity<=0:return 400,{"error":"quantity must be positive"}
        with self.lock:
            if sku not in self.stock:return 404,{"error":"unknown sku"}
            if quantity>self.stock[sku]:return 409,{"error":"insufficient stock"}
            self.stock[sku]-=quantity
            self.sequence+=1
            identifier=str(self.sequence)
            record={"id":identifier,"sku":sku,"quantity":quantity,"status":"active"}
            self.reservations[identifier]=record
            return 201,dict(record)

    def cancel(self,identifier):
        with self.lock:
            record=self.reservations.get(identifier)
            if not record:return 404,{"error":"unknown reservation"}
            # Deliberate baseline defect QA-002: repeated cancel erroneously restocks twice.
            if record["status"]=="active" or self.baseline:
                self.stock[record["sku"]]+=record["quantity"]
                record["status"]="cancelled"
            return 200,dict(record)


def make_handler(inventory):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def respond(self,status,payload):
            body=json.dumps(payload).encode()
            self.send_response(status)
            self.send_header("Content-Type","application/json")
            self.send_header("Content-Length",str(len(body)))
            self.end_headers();self.wfile.write(body)
        def do_GET(self):
            m=re.fullmatch(r"/items/([A-Za-z0-9-]+)",self.path)
            if not m:self.respond(404,{"error":"not found"});return
            self.respond(*inventory.get(m[1]))
        def do_POST(self):
            if self.path=="/reservations":
                try:
                    length=int(self.headers.get("Content-Length","0"))
                    if not 1<=length<=2048:raise ValueError("invalid length")
                    obj=json.loads(self.rfile.read(length))
                except (ValueError,UnicodeError):self.respond(400,{"error":"invalid JSON"});return
                self.respond(*inventory.reserve(obj));return
            m=re.fullmatch(r"/reservations/([0-9]+)/cancel",self.path)
            if not m:self.respond(404,{"error":"not found"});return
            self.respond(*inventory.cancel(m[1]))
    return Handler


@contextmanager
def running(baseline=False,port=0):
    with ThreadingHTTPServer(("127.0.0.1",port),make_handler(Inventory(baseline))) as server:
        t=threading.Thread(target=lambda:server.serve_forever(poll_interval=.02),daemon=True)
        t.start()
        try:yield server.server_port
        finally:server.shutdown();t.join(1)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--baseline",action="store_true");p.add_argument("--port",type=int,default=8088)
    a=p.parse_args()
    with running(a.baseline,a.port) as port:
        print(f"Local synthetic inventory: http://127.0.0.1:{port} (baseline={a.baseline})",flush=True)
        try:threading.Event().wait()
        except KeyboardInterrupt:pass
