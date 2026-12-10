from pathlib import Path

class TreeGenerator:
    IGNORED_NAMES = {".git", "__pycache__", ".DS_Store"}
    IGNORED_PATTERNS = ("config*.json", "*.credentials.gpg", "*.pyc")

    @classmethod
    def _is_ignored(cls, path: Path) -> bool:
        if path.name in cls.IGNORED_NAMES:
            return True
        return any(path.match(pat) for pat in cls.IGNORED_PATTERNS)

    @classmethod
    def build_tree(cls, root_dir: Path, repo_name: str) -> str:
        lines = [f"{repo_name}/"]

        def _walk(current: Path, prefix: str) -> None:
            entries = sorted(
                [p for p in current.iterdir() if not cls._is_ignored(p)],
                key=lambda p: (p.is_file(), p.name.lower()),
            )
            for idx, entry in enumerate(entries):
                is_last = idx == len(entries) - 1
                connector = "└── " if is_last else "├── "
                suffix = "/" if entry.is_dir() else ""
                lines.append(f"{prefix}{connector}{entry.name}{suffix}")
                if entry.is_dir():
                    extension = "    " if is_last else "│   "
                    _walk(entry, prefix + extension)

        _walk(root_dir, "")
        return "\n".join(lines)

