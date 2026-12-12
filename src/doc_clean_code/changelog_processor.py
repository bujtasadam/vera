from datetime import date
import json
from pathlib import Path
import re

from .readme_processor import ReadmeProcessor

class ChangelogProcessor:
    SPEC_PATH = Path(__file__).resolve().parents[2] / "doc_clean" / "changelog.json"

    @classmethod
    def load_spec(cls) -> dict:
        if not cls.SPEC_PATH.exists():
            raise FileNotFoundError(f"Missing CHANGELOG specification: {cls.SPEC_PATH}")
        return json.loads(cls.SPEC_PATH.read_text(encoding="utf-8"))

    @staticmethod
    def _semver_key(ver: str) -> tuple[int, ...]:
        nums = [int(x) for x in re.findall(r"\d+", ver)]
        while len(nums) < 3:
            nums.append(0)
        return tuple(nums)

    @classmethod
    def parse_existing(cls, project_dir: Path) -> tuple[bool, dict[str, dict]]:
        """Visszaadja: (létezik_e_a_fájl, {verzió: {'date': ..., 'entries': [...]}})."""
        spec = cls.load_spec()
        cl_path = project_dir / spec["target_file"]
        if not cl_path.exists():
            return False, {}

        text = cl_path.read_text(encoding="utf-8")
        head_re = re.compile(spec["version_heading_pattern"])
        bullet_re = re.compile(spec["bullet_pattern"])

        matches = list(head_re.finditer(text))
        parsed: dict[str, dict] = {}
        for idx, m in enumerate(matches):
            ver = m.group(1)
            if not ver.startswith("v"):
                ver = f"v{ver}"
            ver_date = m.group(2) or date.today().isoformat()
            b_start = m.end()
            b_end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
            block = text[b_start:b_end]
            entries = []
            for line in block.splitlines():
                bm = bullet_re.match(line)
                if bm:
                    entries.append(bm.group(1).strip())
                elif line.strip():
                    entries.append(line.strip())
            parsed[ver] = {"date": ver_date, "entries": entries}

        return True, parsed

    @classmethod
    def preview_plan(cls, project_dir: Path) -> dict:
        """Összefoglalja, mit kell tenni a README.md és CHANGELOG.md szinkronizálásához."""
        readme_info = ReadmeProcessor.inspect(project_dir)
        cl_exists, existing = cls.parse_existing(project_dir)
        extracted_vers = list(readme_info["versions"].keys())
        new_from_readme = [v for v in extracted_vers if v not in existing]

        all_vers = sorted(
            set(existing.keys()) | set(extracted_vers),
            key=cls._semver_key,
            reverse=True,
        )
        latest_ver = all_vers[0] if all_vers else None

        return {
            "cl_exists": cl_exists,
            "extracted_count": len(extracted_vers),
            "new_from_readme": new_from_readme,
            "latest_ver": latest_ver,
            "needs_migration": len(extracted_vers) > 0,
            "needs_creation": not cl_exists and len(extracted_vers) > 0,
        }

    @classmethod
    def sync_and_add(
        cls,
        project_dir: Path,
        new_version: str | None = None,
        new_notes: str | None = None,
    ) -> tuple[str | None, str]:
        """
        1. Kivágja a README.md-ből az ott lévő changelogot.
        2. Összefésüli a meglévő CHANGELOG.md-vel.
        3. Ha van megadva új verzió/jegyzet, beszúrja a megfelelő szemantikus helyre.
        4. Visszaadja a legfrissebb (verzió, commit_üzenet) párost.
        """
        spec = cls.load_spec()
        _, merged = cls.parse_existing(project_dir)
        today = date.today().isoformat()

        # 1. README.md-ből érkező blokkok fésülése
        from_readme = ReadmeProcessor.extract_and_clean(project_dir)
        for ver, entries in from_readme.items():
            if ver not in merged:
                merged[ver] = {"date": today, "entries": entries}
            else:
                for item in entries:
                    if item not in merged[ver]["entries"]:
                        merged[ver]["entries"].append(item)

        # 2. UI / CLI-ből érkező új verzió és jegyzet fésülése
        clean_notes = (new_notes or "").strip()
        clean_ver = (new_version or "").strip()
        if clean_ver and not clean_ver.startswith("v"):
            clean_ver = f"v{clean_ver}"

        if clean_ver and clean_notes:
            bullet_re = re.compile(spec["bullet_pattern"])
            note_items = []
            for line in clean_notes.splitlines():
                bm = bullet_re.match(line)
                if bm:
                    note_items.append(bm.group(1).strip())
                elif line.strip():
                    note_items.append(line.strip())

            if clean_ver not in merged:
                merged[clean_ver] = {"date": today, "entries": note_items}
            else:
                merged[clean_ver]["date"] = today
                for item in note_items:
                    if item not in merged[clean_ver]["entries"]:
                        merged[clean_ver]["entries"].append(item)

        if not merged:
            return None, "Release update"

        # 3. Csökkenő szemantikus verziósorrendben visszaírás
        sorted_versions = sorted(merged.keys(), key=cls._semver_key, reverse=True)
        lines = [spec["header"].rstrip(), ""]
        for ver in sorted_versions:
            data = merged[ver]
            heading = spec["version_heading_template"].format(version=ver, date=data["date"])
            lines.append(heading)
            lines.append("")
            for item in data["entries"]:
                lines.append(spec["entry_template"].format(item=item))
            lines.append("")

        cl_path = project_dir / spec["target_file"]
        cl_path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")

        latest_ver = sorted_versions[0]
        latest_entries = merged[latest_ver]["entries"]
        commit_body = "\n".join(spec["entry_template"].format(item=i) for i in latest_entries)
        commit_msg = f"{latest_ver}\n\n{commit_body}" if commit_body else latest_ver
        return latest_ver, commit_msg

