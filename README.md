# PC Vision & Action Agent

A lightweight, high-speed Windows Vision & Action Bridge (`bridge.py`) and real-time Observe → Think → Act agent (`agent.py`) for AI-driven desktop automation, game playing, UI monitoring, template matching, and OCR.

## Features
- **Human-Speed Capture (`mss` + Region Cropping + JPEG/Scale)**: Sub-15ms screen capture via `GET /screenshot?x=0&y=0&w=800&h=600&scale=0.5&format=jpeg`.
- **Change Detection (`POST /vision/diff`)**: Fast blake2b frame diffing so the agent only reacts when pixels change.
- **Template Matching (`POST /vision/locate`)**: Locate UI buttons/icons on screen with OpenCV.
- **OCR (`POST /vision/ocr`)**: Extract text from any screen region using Tesseract.
- **Batch Actions (`POST /actions`)**: Execute sequences of `click`, `move`, `hotkey`, `type`, and `sleep` in a single HTTP call.
- **Pluggable Skills (`skills/`)**: Drop Python skills in `skills/` and run them via `POST /skills/run` or `agent.py`.

## Quickstart

```bash
pip install -r requirements.txt
python bridge.py
```

In another terminal, start the real-time monitor:

```bash
python agent.py --fps 30
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Bridge status & config |
| `GET` | `/windows` | List open windows |
| `GET` | `/screenshot` | Capture screen (`x`, `y`, `w`, `h`, `scale`, `format`, `quality`, `out`) |
| `POST` | `/focus` | Focus window by title substring |
| `POST` | `/click` | Mouse click (`x`, `y`, `button`, `double`) |
| `POST` | `/move` | Move mouse (`x`, `y`) |
| `POST` | `/type` | Type text (`text`, `delay_ms`) |
| `POST` | `/hotkey` | Send key combo (`keys`) |
| `POST` | `/actions` | Execute batch of actions |
| `POST` | `/vision/diff` | Detect pixel changes in region |
| `POST` | `/vision/locate` | Find base64 template image on screen |
| `POST` | `/vision/ocr` | Read text from screen region |
| `GET` | `/skills` | List available skills |
| `POST` | `/skills/run` | Execute a skill |
