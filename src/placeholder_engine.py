import json
from pathlib import Path
from typing import Callable

from .i18n import I18n
from .tree_generator import TreeGenerator


class PlaceholderEngine:
    ESCAPE_PREFIX = "\\"

    def __init__(self, target_dir: Path, gh_user: str, repo_name: str, i18n: I18n, log: Callable[[str], None]):
        self.target_dir = target_dir
        self.gh_user = gh_user
        self.repo_name = repo_name
        self.i18n = i18n
        self.log = log

        self.resolvers: dict[str, Callable[[], str]] = {
            "github_user": self._resolve_user,
            "repo_name": self._resolve_repo,
            "project_tree": self._resolve_tree,
        }

    def _resolve_user(self) -> str:
        return self.gh_user

    def _resolve_repo(self) -> str:
        return self.repo_name

    def _resolve_tree(self) -> str:
        return TreeGenerator.build_tree(self.target_dir, self.repo_name)

    def _load_rules(self) -> list[dict]:
        cfg_file = self.target_dir / "placeholders.json"
        if not cfg_file.exists():
            return [
                {
                    "file_patterns": ["*.user.js"],
                    "mappings": {"<USER>": "github_user", "<USR>": "github_user", "<REPO>": "repo_name"},
                },
                {
                    "file_patterns": ["LICENSE"],
                    "mappings": {
                        "<USER>": "github_user",
                        "<USR>": "github_user",
                        "<YOUR NAME OR GITHUB USERNAME>": "github_user",
                    },
                },
                {
                    "file_patterns": ["README.md"],
                    "mappings": {
                        "<USER>": "github_user",
                        "<REPO>": "repo_name",
                        "<PROJECT_STRUCTURE>": "project_tree",
                    },
                },
            ]
        data = json.loads(cfg_file.read_text(encoding="utf-8"))
        return data.get("rules", [])

    def process_all(self) -> None:
        rules = self._load_rules()
        cache: dict[str, str] = {}

        for rule in rules:
            patterns = rule.get("file_patterns", [])
            mappings = rule.get("mappings", {})
            matched_files: set[Path] = set()

            for pat in patterns:
                matched_files.update(self.target_dir.rglob(pat))

            for file_path in sorted(matched_files):
                if not file_path.is_file():
                    continue
                content = file_path.read_text(encoding="utf-8")
                updated = content
                escaped_tokens: dict[str, str] = {}

                for idx, placeholder in enumerate(mappings.keys()):
                    for protected_form in (f"{self.ESCAPE_PREFIX}{placeholder}", f"`{placeholder}`"):
                        if protected_form in updated:
                            sentinel = f"__VERA_ESC_{idx}_{len(escaped_tokens)}__"
                            escaped_tokens[sentinel] = protected_form.removeprefix(self.ESCAPE_PREFIX)
                            updated = updated.replace(protected_form, sentinel)

                for placeholder, resolver_name in mappings.items():
                    if placeholder in updated and resolver_name in self.resolvers:
                        if resolver_name not in cache:
                            cache[resolver_name] = self.resolvers[resolver_name]()
                        updated = updated.replace(placeholder, cache[resolver_name])

                for sentinel, original_placeholder in escaped_tokens.items():
                    updated = updated.replace(sentinel, original_placeholder)

                if updated != content:
                    file_path.write_text(updated, encoding="utf-8")
                    self.log(self.i18n.t("snap_placeholders", file=file_path.name))

