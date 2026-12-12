import json
from pathlib import Path
import re

class ReadmeProcessor:
    SPEC_PATH = Path(__file__).resolve().parents[2] / "doc_clean" / "readme.json"

    @classmethod
    def load_spec(cls) -> dict:
        if not cls.SPEC_PATH.exists():
            raise FileNotFoundError(f"Missing README cleaner specification: {cls.SPEC_PATH}")
        return json.loads(cls.SPEC_PATH.read_text(encoding="utf-8"))

    @classmethod
    def inspect(cls, project_dir: Path) -> dict:
        """Előzetes vizsgálat fájlírás nélkül (UI és CLI tervhez)."""
        spec = cls.load_spec()
        readme_path = project_dir / spec["target_file"]
        if not readme_path.exists():
            return {"exists": False, "versions": {}, "cleaned_text": ""}

        text = readme_path.read_text(encoding="utf-8")
        sec_re = re.compile(spec["history_section_pattern"])
        sec_match = sec_re.search(text)
        if not sec_match:
            return {"exists": True, "versions": {}, "cleaned_text": text}

        start_idx = sec_match.start()
        after_header = text[sec_match.end():]
        next_h2 = re.compile(spec["next_h2_pattern"]).search(after_header)
        end_idx = sec_match.end() + next_h2.start() if next_h2 else len(text)

        history_body = text[sec_match.end():end_idx]
        ver_re = re.compile(spec["version_block_pattern"])
        bullet_re = re.compile(spec["bullet_pattern"])

        matches = list(ver_re.finditer(history_body))
        versions: dict[str, list[str]] = {}
        for idx, m in enumerate(matches):
            ver = m.group(1)
            if not ver.startswith("v"):
                ver = f"v{ver}"
            b_start = m.end()
            b_end = matches[idx + 1].start() if idx + 1 < len(matches) else len(history_body)
            block = history_body[b_start:b_end]
            entries = []
            for line in block.splitlines():
                bm = bullet_re.match(line)
                if bm:
                    entries.append(bm.group(1).strip())
                elif line.strip():
                    entries.append(line.strip())
            versions[ver] = entries

        link_sec = spec.get("changelog_link_section", "").strip()
        before = text[:start_idx].rstrip()
        after = text[end_idx:].lstrip()
        parts = [p for p in (before, link_sec, after) if p]
        cleaned_text = "\n\n".join(parts) + "\n"

        return {
            "exists": True,
            "versions": versions,
            "cleaned_text": cleaned_text,
        }

    @classmethod
    def extract_and_clean(cls, project_dir: Path) -> dict[str, list[str]]:
        """Kivágja a changelogot a README.md-ből és visszaírja a megtisztított fájlt."""
        info = cls.inspect(project_dir)
        if info["exists"] and info["versions"]:
            spec = cls.load_spec()
            readme_path = project_dir / spec["target_file"]
            readme_path.write_text(info["cleaned_text"], encoding="utf-8")
        return info["versions"]

