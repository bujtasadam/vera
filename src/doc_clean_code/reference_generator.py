import ast
import json
from pathlib import Path
import re
from typing import Any

class ReferenceGenerator:
    SPEC_PATH = Path(__file__).resolve().parents[2] / "doc_clean" / "reference.json"

    @classmethod
    def load_spec(cls) -> dict[str, Any]:
        if not cls.SPEC_PATH.exists():
            raise FileNotFoundError(f"Missing reference specification: {cls.SPEC_PATH}")
        return json.loads(cls.SPEC_PATH.read_text(encoding="utf-8"))

    @staticmethod
    def _ast_literal(node: ast.AST | None) -> Any:
        if node is None:
            return None
        if isinstance(node, ast.Constant):
            return node.value
        if isinstance(node, (ast.List, ast.Tuple)):
            return [ReferenceGenerator._ast_literal(e) for e in node.elts]
        if isinstance(node, ast.Name):
            return node.id
        return None

    @classmethod
    def extract_cli_arguments(cls, project_dir: Path, spec: dict[str, Any]) -> list[dict[str, str]]:
        main_py = project_dir / "main.py"
        if not main_py.exists():
            return []

        try:
            tree = ast.parse(main_py.read_text(encoding="utf-8"))
        except SyntaxError:
            return []

        required_set = set(spec.get("required_cli_flags", []))
        rows: list[dict[str, str]] = []

        for node in ast.walk(tree):
            if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)):
                continue
            if node.func.attr != "add_argument":
                continue

            flags = [
                str(arg.value)
                for arg in node.args
                if isinstance(arg, ast.Constant) and isinstance(arg.value, str)
            ]
            if not flags:
                continue

            kw_map = {kw.arg: cls._ast_literal(kw.value) for kw in node.keywords if kw.arg}
            help_text = str(kw_map.get("help") or "")
            choices = kw_map.get("choices")
            default_val = kw_map.get("default")
            action = kw_map.get("action")

            if isinstance(choices, list) and choices:
                help_text = f"{help_text} (choices: {', '.join(f'`{c}`' for c in choices)})".strip()

            if any(f in required_set for f in flags):
                req_label = "Yes (CLI)"
            elif action == "store_true":
                req_label = "No (`false`)"
            elif default_val is not None:
                req_label = f"No (`{default_val}`)"
            else:
                req_label = "No"

            rows.append({
                "flag": ", ".join(f"`{f}`" for f in flags),
                "required": req_label,
                "description": help_text,
            })

        return rows

    @classmethod
    def build_cli_table(cls, project_dir: Path, spec: dict[str, Any] | None = None) -> str:
        active_spec = spec or cls.load_spec()
        rows = cls.extract_cli_arguments(project_dir, active_spec)
        lines = [
            "| Flag | Required | Description |",
            "| :--- | :---: | :--- |",
        ]
        for r in rows:
            lines.append(f"| {r['flag']} | {r['required']} | {r['description']} |")
        return "\n".join(lines)

    @classmethod
    def build_config_tables(cls, project_dir: Path, spec: dict[str, Any] | None = None) -> tuple[str, str]:
        active_spec = spec or cls.load_spec()
        schema_path = project_dir / "config_schema" / "default.json"
        if not schema_path.exists():
            return "", ""

        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        root_defaults: dict[str, Any] = schema.get("root_defaults", {})
        root_descs: dict[str, str] = active_spec.get("root_key_descriptions", {})

        root_lines = [
            "| Key | Default | Description |",
            "| :--- | :--- | :--- |",
        ]
        for key, default_val in root_defaults.items():
            formatted_def = f"`{json.dumps(default_val)}`"
            desc = root_descs.get(key, f"Type: `{type(default_val).__name__}`.")
            root_lines.append(f"| `{key}` | {formatted_def} | {desc} |")

        key_map: dict[str, str] = schema.get("project_key_map", {})
        proj_defaults: dict[str, Any] = schema.get("project_defaults", {})
        proj_descs: dict[str, str] = active_spec.get("project_key_descriptions", {})
        req_proj = set(active_spec.get("required_project_keys", []))

        proj_lines = [
            "| Logical Field | JSON Key | Default / Required | Description |",
            "| :--- | :--- | :---: | :--- |",
        ]
        for logical_key, json_key in key_map.items():
            if logical_key in req_proj:
                def_col = "Required"
            elif logical_key in proj_defaults:
                def_col = f"`{json.dumps(proj_defaults[logical_key])}`"
            else:
                def_col = "Optional"
            desc = proj_descs.get(logical_key, "")
            proj_lines.append(f"| `{logical_key}` | `{json_key}` | {def_col} | {desc} |")

        return "\n".join(root_lines), "\n".join(proj_lines)

    @staticmethod
    def _replace_marker_block(doc_path: Path, marker_name: str, replacement_md: str) -> bool:
        if not doc_path.exists():
            return False
        text = doc_path.read_text(encoding="utf-8")
        pattern = re.compile(
            rf"(<!-- AUTO-REF:{re.escape(marker_name)}:START -->).*?(<!-- AUTO-REF:{re.escape(marker_name)}:END -->)",
            re.DOTALL,
        )
        if not pattern.search(text):
            return False
        updated = pattern.sub(rf"\1\n{replacement_md}\n\2", text)
        if updated != text:
            doc_path.write_text(updated, encoding="utf-8")
            return True
        return False

    @classmethod
    def generate(cls, target_dir: Path) -> Path:
        spec = cls.load_spec()
        cli_table = cls.build_cli_table(target_dir, spec)
        root_table, proj_table = cls.build_config_tables(target_dir, spec)

        lines = [
            spec.get("title", "# Technical Reference"),
            "",
            spec.get("intro", ""),
            "",
            spec.get("cli_section", "## CLI Flags"),
            "",
            cli_table,
            "",
        ]
        if root_table:
            lines.extend([
                spec.get("config_root_section", "## Configuration Root Keys"),
                "",
                root_table,
                "",
            ])
        if proj_table:
            lines.extend([
                spec.get("config_project_section", "## Project Entry Keys"),
                "",
                proj_table,
                "",
            ])

        out_path = target_dir / spec.get("target_file", "docs/REFERENCE.md")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")

        # Opcionális jelölők frissítése meglévő docs/ fájlokban
        cls._replace_marker_block(target_dir / "docs" / "CLI.md", "CLI", cli_table)
        if root_table and proj_table:
            combined_cfg = f"### Root Keys\n\n{root_table}\n\n### Project Keys\n\n{proj_table}"
            cls._replace_marker_block(target_dir / "docs" / "ARCHITECTURE.md", "CONFIG", combined_cfg)

        return out_path

