import io
import json
import os
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from core import skill_loader, uia, vision, win32_control

BASE_DIR = Path(__file__).resolve().parent
SKILLS_DIR = BASE_DIR / "skills"
SKILLS_DIR.mkdir(parents=True, exist_ok=True)
HOST = os.environ.get("PC_BRIDGE_HOST", "127.0.0.1")
PORT = int(os.environ.get("PC_BRIDGE_PORT", "18770"))


class BridgeHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def _send_json(self, code: int, payload: dict):
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", "0") or 0)
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)

        if path == "/health":
            return self._send_json(200, {"status": "ok", "host": HOST, "port": PORT, "skills_dir": str(SKILLS_DIR)})

        if path == "/screenshot":
            out = (qs.get("out") or [None])[0]
            fmt = (qs.get("format") or ["png"])[0]
            quality = int((qs.get("quality") or ["80"])[0])
            scale = float((qs.get("scale") or ["1.0"])[0])
            region = None
            if all(k in qs for k in ("x", "y", "w", "h")):
                region = (int(qs["x"][0]), int(qs["y"][0]), int(qs["w"][0]), int(qs["h"][0]))
            try:
                if out:
                    Path(out).parent.mkdir(parents=True, exist_ok=True)
                    img = vision.grab_screen(region=region, scale=scale)
                    img.save(out)
                    return self._send_json(200, {"ok": True, "width": img.width, "height": img.height, "path": out})
                img = vision.grab_screen(region=region, scale=scale)
                raw, mime = vision.encode_image(img, fmt=fmt, quality=quality)
                self.send_response(200)
                self.send_header("Content-Type", mime)
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
                return
            except Exception as exc:
                return self._send_json(500, {"ok": False, "error": "screenshot_failed", "detail": str(exc)})

        if path == "/windows":
            return self._send_json(200, {"ok": True, "windows": win32_control.list_windows()})

        if path == "/skills":
            return self._send_json(200, {"ok": True, "skills": skill_loader.list_skills(SKILLS_DIR)})

        return self._send_json(404, {"ok": False, "error": "not_found"})

    def do_POST(self):
        path = urlparse(self.path).path
        try:
            body = self._read_json()
        except Exception:
            return self._send_json(400, {"ok": False, "error": "invalid_json"})

        if path == "/focus":
            res = win32_control.focus_window(body.get("title", ""))
            return self._send_json(200 if res.get("ok") else 404, res)

        if path == "/move":
            return self._send_json(200, win32_control.move_mouse(body["x"], body["y"]))

        if path == "/click":
            return self._send_json(200, win32_control.click_mouse(
                x=body.get("x"), y=body.get("y"),
                button=body.get("button", "left"),
                double=bool(body.get("double", False)),
            ))

        if path == "/type":
            return self._send_json(200, win32_control.type_text(
                body.get("text", ""),
                delay_ms=int(body.get("delay_ms", 2)),
            ))

        if path == "/hotkey":
            res = win32_control.send_hotkey(body.get("keys", []))
            return self._send_json(200 if res.get("ok") else 400, res)

        if path == "/skills/run":
            ctx = {"win32": win32_control, "vision": vision, "skills_dir": SKILLS_DIR}
            res = skill_loader.run_skill(SKILLS_DIR, body.get("name", ""), body.get("args", {}), ctx)
            return self._send_json(200 if res.get("ok") else 400, res)

        if path == "/actions":
            results = []
            for act in body.get("actions", []):
                kind = act.get("type")
                if kind == "click":
                    results.append(win32_control.click_mouse(
                        x=act.get("x"), y=act.get("y"),
                        button=act.get("button", "left"),
                        double=bool(act.get("double", False)),
                    ))
                elif kind == "move":
                    results.append(win32_control.move_mouse(act["x"], act["y"]))
                elif kind == "hotkey":
                    results.append(win32_control.send_hotkey(act.get("keys", [])))
                elif kind == "type":
                    results.append(win32_control.type_text(act.get("text", ""), delay_ms=int(act.get("delay_ms", 2))))
                elif kind == "sleep":
                    time.sleep(max(0.0, float(act.get("ms", 10)) / 1000.0))
                    results.append({"ok": True, "slept_ms": act.get("ms", 10)})
                else:
                    results.append({"ok": False, "error": f"unknown_action:{kind}"})
            return self._send_json(200, {"ok": True, "results": results})

        if path == "/vision/diff":
            reg = body.get("region")
            region = tuple(reg) if reg and len(reg) == 4 else None
            return self._send_json(200, {"ok": True, **vision.region_diff(region=region, key=body.get("key", "default"))})

        if path == "/vision/locate":
            reg = body.get("region")
            region = tuple(reg) if reg and len(reg) == 4 else None
            res = vision.locate_template(body.get("template_b64", ""), region=region, confidence=float(body.get("confidence", 0.85)))
            return self._send_json(200 if res.get("ok") else 400, res)

        if path == "/vision/ocr":
            reg = body.get("region")
            region = tuple(reg) if reg and len(reg) == 4 else None
            res = vision.ocr_region(region=region, lang=body.get("lang", "eng"))
            return self._send_json(200 if res.get("ok") else 400, res)

        if path == "/ui/tree":
            res = uia.get_ui_tree(
                window_title=body.get("window_title"),
                max_depth=int(body.get("max_depth", 4)),
                max_items=int(body.get("max_items", 80)),
            )
            return self._send_json(200 if res.get("ok") else 400, res)

        if path == "/ui/click":
            res = uia.click_element(
                name=body.get("name", ""),
                control_type=body.get("control_type"),
                window_title=body.get("window_title"),
            )
            return self._send_json(200 if res.get("ok") else 400, res)

        if path == "/clipboard/files":
            res = win32_control.copy_files_to_clipboard(body.get("paths", []))
            return self._send_json(200 if res.get("ok") else 400, res)

        return self._send_json(404, {"ok": False, "error": "not_found"})


if __name__ == "__main__":
    server = ThreadingHTTPServer((HOST, PORT), BridgeHandler)
    print(f"PC Vision & Action Bridge listening on http://{HOST}:{PORT}", flush=True)
    server.serve_forever()
