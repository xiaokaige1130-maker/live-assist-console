from __future__ import annotations

from pathlib import Path
import json

from live_assist_console.models.script import ProductScript


class ScriptRepository:
    def __init__(self, script_dir: Path) -> None:
        self.script_dir = script_dir
        self.script_dir.mkdir(parents=True, exist_ok=True)

    def list_scripts(self) -> list[ProductScript]:
        scripts: list[ProductScript] = []
        for path in sorted(self.script_dir.glob("*.json")):
            raw = json.loads(path.read_text(encoding="utf-8"))
            for item in raw.get("products", []):
                scripts.append(ProductScript.from_dict(item))
        return scripts

    def save_script(self, script: ProductScript) -> Path:
        target = self.script_dir / f"{script.product_id}.json"
        payload = {"products": [script.to_dict()]}
        target.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return target
