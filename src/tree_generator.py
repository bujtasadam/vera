import fnmatch
from pathlib import Path

class TreeGenerator:
    @staticmethod
    def _is_ignored(path: Path, patterns: tuple[str, ...]) -> bool:
        return any(fnmatch.fnmatch(path.name, pat) or path.match(pat) for pat in patterns)

    @classmethod
    def build_tree(cls, root_dir: Path, repo_name: str, vcs: str | None = None) -> str:
        from .snapshotter import Snapshotter

        ignore_patterns = Snapshotter.get_ignore_patterns(
            project_dir=root_dir,
            vcs=vcs,
            include_vcs_metadata=True,
        )
        lines = [f"{repo_name}/"]

        def _walk(current: Path, prefix: str) -> None:
            entries = sorted(
                [p for p in current.iterdir() if not cls._is_ignored(p, ignore_patterns)],
                key=lambda p: (not (p.is_dir() and not p.is_symlink()), p.name.lower()),
            )
            for idx, entry in enumerate(entries):
                is_last = idx == len(entries) - 1
                connector = "└── " if is_last else "├── "
                is_real_dir = entry.is_dir() and not entry.is_symlink()
                suffix = "/" if is_real_dir else ""
                lines.append(f"{prefix}{connector}{entry.name}{suffix}")
                if is_real_dir:
                    extension = "    " if is_last else "│   "
                    _walk(entry, prefix + extension)

        _walk(root_dir, "")
        return "\n".join(lines)

