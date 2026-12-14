import ast
import json
from pathlib import Path
from typing import Any

from ..tree_generator import TreeGenerator

class LlmsGenerator:
    SPEC_PATH = Path(__file__).resolve().parents[2] / "doc_clean" / "llms.json"

    @classmethod
    def load_spec(cls) -> dict[str, Any]:
        if not cls.SPEC_PATH.exists():
            raise FileNotFoundError(f"Missing llms.txt specification: {cls.SPEC_PATH}")
        return json.loads(cls.SPEC_PATH.read_text(encoding="utf-8"))

    @staticmethod
    def _extract_cli_flags(project_dir: Path) -> list[tuple[str, str]]:
        """Kinyeri az argparse kapcsolókat a main.py-ból AST elemzéssel."""
        main_py = project_dir / "main.py"
        if not main_py.exists():
            return []

        try:
            tree = ast.parse(main_py.read_text(encoding="utf-8"))
        except SyntaxError:
            return []

        flags: list[tuple[str, str]] = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                if node.func.attr == "add_argument":
                    opt_names = [
                        arg.value
                        for arg in node.args
                        if isinstance(arg, ast.Constant) and isinstance(arg.value, str)
                    ]
                    help_text = ""
                    choices_text = ""
                    for kw in node.keywords:
                        if kw.arg == "help" and isinstance(kw.value, ast.Constant):
                            help_text = str(kw.value.value)
                        elif kw.arg == "choices" and isinstance(kw.value, ast.List):
                            vals = [
                                str(e.value)
                                for e in kw.value.elts
                                if isinstance(e, ast.Constant)
                            ]
                            if vals:
                                choices_text = f" [choices: {', '.join(vals)}]"
                    if opt_names:
                        flags.append((", ".join(opt_names), f"{help_text}{choices_text}".strip()))
        return flags

    @staticmethod
    def _list_stems(folder: Path, pattern: str = "*.json", exclude: set[str] | None = None) -> list[str]:
        if not folder.exists():
            return []
        excl = exclude or set()
        return sorted(p.stem for p in folder.glob(pattern) if p.name not in excl)

    @classmethod
    def generate(cls, target_dir: Path, repo_name: str, version: str | None = None, vcs: str | None = None) -> Path:
        spec = cls.load_spec()
        sec = spec.get("sections", {})
        ver_label = f" ({version})" if version else ""

        lines: list[str] = [
            f"# {repo_name}{ver_label}",
            "",
            f"> {spec.get('summary', '')}",
            "",
            f"## {sec.get('overview', 'Overview & Quick Rules')}",
            "",
        ]

        for rule in spec.get("agent_quick_rules", []):
            lines.append(f"- {rule}")
        lines.append("")

        # 1. CLI Referencia (élőben a main.py-ból)
        cli_flags = cls._extract_cli_flags(target_dir)
        if cli_flags:
            lines.extend([
                f"## {sec.get('cli', 'Headless CLI Reference')}",
                "",
                "```bash",
                "VERA_PASSPHRASE=\"<passphrase>\" python3 main.py --headless --project <name> --action push",
                "```",
                "",
                "| Flag | Description |",
                "| :--- | :--- |",
            ])
            for flag, desc in cli_flags:
                lines.append(f"| `{flag}` | {desc} |")
            lines.append("")

        # 2. Konfigurációs séma (élőben a config_schema/default.json-ból)
        schema_file = target_dir / "config_schema" / "default.json"
        if schema_file.exists():
            schema = json.loads(schema_file.read_text(encoding="utf-8"))
            lines.extend([
                f"## {sec.get('config', 'Configuration Schema')}",
                "",
                "- **Root keys:** " + ", ".join(f"`{k}`" for k in schema.get("root_defaults", {}).keys()),
                "- **Project entry keys:** " + ", ".join(f"`{v}`" for v in schema.get("project_key_map", {}).values()),
                "",
            ])

        # 3. Elérhető pluginek, témák és nyelvek
        platforms = cls._list_stems(target_dir / "code_hosting_platform")
        vcs_list = cls._list_stems(target_dir / "version_control_system")
        themes = cls._list_stems(target_dir / "themes", pattern="*.tcl")
        locales_dir = target_dir / "locales"
        langs = sorted(p.name for p in locales_dir.iterdir() if p.is_dir()) if locales_dir.exists() else []

        lines.extend([
            f"## {sec.get('plugins', 'Available Drivers, Themes & Locales')}",
            "",
            f"- **Code Hosting Platforms (`code_hosting_platform/`):** {', '.join(f'`{x}`' for x in platforms) or 'none'}",
            f"- **Version Control Systems (`version_control_system/`):** {', '.join(f'`{x}`' for x in vcs_list) or 'none'}",
            f"- **Tcl/ttk Themes (`themes/`):** {', '.join(f'`{x}`' for x in themes) or 'system default'}",
            f"- **Locales (`locales/`):** {', '.join(f'`{x}`' for x in langs) or 'none'}",
            "",
        ])

        # 4. Aktuális könyvtárszerkezet
        tree_str = TreeGenerator.build_tree(target_dir, repo_name, vcs=vcs)
        lines.extend([
            f"## {sec.get('structure', 'Repository Structure')}",
            "",
            "```text",
            tree_str,
            "```",
            "",
        ])

        out_path = target_dir / spec.get("target_file", "llms.txt")
        out_path.write_text("\n".join(lines), encoding="utf-8")
        return out_path

