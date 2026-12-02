# Guia de Skills Dinâmicas (`skills/`)

Este servidor recarrega automaticamente via `importlib` qualquer arquivo `.py` colocado na pasta `skills/` (sem reiniciar `bridge.py`).

## Estrutura Obrigatória de uma Skill

Crie um arquivo `skills/skill_<nome>.py` (ou `<nome>.py`) com:

```python
META = {
    "name": "skill_exemplo",
    "description": "O que a skill faz",
    "params": {
        "campo": "Descrição do parâmetro esperado em args"
    },
}

def run(args: dict, context: dict) -> dict:
    win32 = context["win32"]
    # Use:
    # - win32.list_windows()
    # - win32.focus_window(title)
    # - win32.take_screenshot(out_path)
    # - win32.move_mouse(x, y)
    # - win32.click_mouse(x, y, button="left", double=False)
    # - win32.type_text(text)
    # - win32.send_hotkey(["ctrl", "v"])
    return {"status": "done"}
```

## Endpoints Disponíveis
- `GET /health`
- `GET /screenshot?out=C:/caminho/tela.png`
- `GET /windows`
- `POST /focus` (`{"title": "..."}`)
- `POST /move` (`{"x": 100, "y": 200}`)
- `POST /click` (`{"x": 100, "y": 200, "button": "left", "double": false}`)
- `POST /type` (`{"text": "Olá"}`)
- `POST /hotkey` (`{"keys": ["ctrl", "enter"]}`)
- `GET /skills`
- `POST /skills/run` (`{"name": "sample_automation", "args": {}}`)
