import json
import os
from typing import Optional


class TemplateManager:
    def __init__(self):
        self._templates: dict[str, list[dict]] = {}  # category -> list of templates
        self._all_templates: dict[str, dict] = {}     # id -> template
        self._load_templates()

    def _load_templates(self) -> None:
        templates_dir = os.path.join(os.path.dirname(__file__), "templates")
        for root, dirs, files in os.walk(templates_dir):
            dirs.sort()  # サブディレクトリを昇順（excel -> general）に探索
            for filename in sorted(files):
                if not filename.endswith(".json"):
                    continue
                filepath = os.path.join(root, filename)
                with open(filepath, encoding="utf-8") as f:
                    data = json.load(f)
                category = data["category"]
                tmpl_list = data["templates"]
                self._templates.setdefault(category, []).extend(tmpl_list)
                for tmpl in tmpl_list:
                    self._all_templates[tmpl["id"]] = tmpl

    def get_categories(self) -> list[str]:
        return list(self._templates.keys())

    def get_templates(self, category: str) -> list[dict]:
        return self._templates.get(category, [])

    def get_template(self, template_id: str) -> Optional[dict]:
        return self._all_templates.get(template_id)
