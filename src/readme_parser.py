from pathlib import Path
import re


class ReadmeParser:
    @staticmethod
    def parse(readme_path: Path) -> tuple[str | None, str]:
        if not readme_path.exists():
            return None, "Initial commit"

        text = readme_path.read_text(encoding="utf-8")
        ver_match = re.search(
            r"CURRENT_VERSION:\s*(v[0-9]+\.[0-9]+(?:\.[0-9]+)?)",
            text,
            re.IGNORECASE,
        )
        version = ver_match.group(1) if ver_match else None

        changelog = f"Release {version}" if version else "Update project files"
        if version:
            sec_pattern = re.compile(
                rf"###\s*{re.escape(version)}\s*\n(.*?)(?=\n###\s*v|\Z)",
                re.DOTALL | re.IGNORECASE,
            )
            sec_match = sec_pattern.search(text)
            if sec_match:
                lines = [
                    line.strip()
                    for line in sec_match.group(1).strip().splitlines()
                    if line.strip()
                ]
                if lines:
                    changelog = f"{version}\n\n" + "\n".join(lines)

        return version, changelog

