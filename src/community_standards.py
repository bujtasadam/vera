import json
from pathlib import Path
import shutil
from typing import Callable

from .i18n import I18n

class CommunityStandards:
    SPEC_DIR = Path(__file__).resolve().parent.parent / "community_standards"

    @classmethod
    def _resolve_spec_path(cls, vendor: str | None) -> Path | None:
        if vendor:
            candidate = cls.SPEC_DIR / f"{vendor.strip().lower()}.json"
            if candidate.exists():
                return candidate
        if cls.SPEC_DIR.exists():
            specs = sorted(cls.SPEC_DIR.glob("*.json"))
            if specs:
                return specs[0]
        return None

    @classmethod
    def apply_missing(
        cls,
        stage_dir: Path,
        vendor: str | None,
        target_subdir: str | None,
        i18n: I18n,
        log: Callable[[str], None],
    ) -> list[Path]:
        spec_path = cls._resolve_spec_path(vendor)
        if not spec_path:
            return []

        spec = json.loads(spec_path.read_text(encoding="utf-8"))
        templates_root = cls.SPEC_DIR / spec.get("templates_dir", "templates")
        subdir = spec.get("target_subdir", "") if target_subdir is None else target_subdir
        subdir = subdir.strip().strip("/\\")
        base_target = stage_dir / subdir if subdir else stage_dir

        copied: list[Path] = []
        for entry in spec.get("files", []):
            src = templates_root / entry["template"]
            if not src.exists():
                continue
            rel_target = entry["target"].lstrip("/\\")
            dst = base_target / rel_target
            # Nem írjuk felül, ha akár a célhelyen, akár a gyökérben már létezik saját fájl
            if dst.exists() or (stage_dir / rel_target).exists():
                continue
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            copied.append(dst)
            log(i18n.t("cs_file_added", path=str(dst.relative_to(stage_dir))))

        return copied

