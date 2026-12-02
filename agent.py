import argparse
import json
import time
import urllib.request


class BridgeClient:
    def __init__(self, base_url: str = "http://127.0.0.1:18770"):
        self.base_url = base_url.rstrip("/")

    def _post(self, path: str, payload: dict) -> dict:
        req = urllib.request.Request(
            f"{self.base_url}{path}",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=5) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def _get(self, path: str) -> dict:
        with urllib.request.urlopen(f"{self.base_url}{path}", timeout=5) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def health(self) -> dict:
        return self._get("/health")

    def diff(self, region=None, key: str = "agent") -> dict:
        return self._post("/vision/diff", {"region": region, "key": key})

    def ocr(self, region=None, lang: str = "eng") -> dict:
        return self._post("/vision/ocr", {"region": region, "lang": lang})

    def locate(self, template_b64: str, region=None, confidence: float = 0.85) -> dict:
        return self._post("/vision/locate", {"template_b64": template_b64, "region": region, "confidence": confidence})

    def actions(self, action_list: list) -> dict:
        return self._post("/actions", {"actions": action_list})

    def run_skill(self, name: str, args: dict = None) -> dict:
        return self._post("/skills/run", {"name": name, "args": args or {}})


def main():
    parser = argparse.ArgumentParser(description="PC Vision & Action Real-Time Agent")
    parser.add_argument("--url", default="http://127.0.0.1:18770", help="Bridge URL")
    parser.add_argument("--fps", type=float, default=20.0, help="Monitoring rate (Hz)")
    parser.add_argument("--skill", default=None, help="Skill to run when screen changes")
    parser.add_argument("--region", nargs=4, type=int, default=None, metavar=("X", "Y", "W", "H"))
    args = parser.parse_args()

    client = BridgeClient(args.url)
    print("Connected to bridge:", client.health())
    interval = 1.0 / max(1.0, args.fps)

    while True:
        t0 = time.perf_counter()
        d = client.diff(region=args.region, key="monitor")
        if d.get("changed"):
            if args.skill:
                res = client.run_skill(args.skill, {"region": args.region})
                print(f"[{time.strftime('%H:%M:%S')}] Change detected -> skill={args.skill} ok={res.get('ok')}")
            else:
                print(f"[{time.strftime('%H:%M:%S')}] Change detected (hash={d.get('hash')})")

        elapsed = time.perf_counter() - t0
        if elapsed < interval:
            time.sleep(interval - elapsed)


if __name__ == "__main__":
    main()
