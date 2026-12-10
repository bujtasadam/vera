from pathlib import Path
import shutil
import tempfile
from typing import Callable

from .config_locator import ConfigLocator
from .config_manager import ConfigManager
from .github_sync import GitHubSync
from .i18n import I18n
from .readme_parser import ReadmeParser
from .snapshotter import Snapshotter

class ReleaseWorkflow:
    def __init__(self, app_dir: Path, cfg: ConfigManager, i18n: I18n, log: Callable[[str], None]):
        self.app_dir = app_dir
        self.cfg = cfg
        self.i18n = i18n
        self.log = log

    def execute_push(self, proj: dict, gh_user: str, gh_token: str) -> str:
        repo = proj["projec-name"]
        src_dir = Path(proj["project-loc"])

        ver, changelog = ReadmeParser.parse(src_dir / "README.md")
        if ver:
            work_dir = Snapshotter.create_version_snapshot(src_dir, ver, self.i18n, self.log)
            self.cfg.update_project_location(repo, str(work_dir))

            # Ha új verziómappába léptünk, a config-ot is átvisszük és szinkronizáljuk benne a végverziót
            if self.cfg.config_path and work_dir.resolve() != self.app_dir.resolve():
                copied_cfg = ConfigLocator.import_existing(self.cfg.config_path, work_dir)
                synced_cfg = ConfigLocator.sync_end_version(copied_cfg, work_dir, repo)
                self.cfg.switch_path(synced_cfg)
                self.cfg.update_project_location(repo, str(work_dir))
                self.log(self.i18n.t("log_cfg_imported", path=synced_cfg.name))
        else:
            work_dir = src_dir
            self.log(self.i18n.t("log_no_ver"))

        # Ideiglenes staging könyvtár: a lokális forrásfájlokban megmaradnak a kulcsszavak
        with tempfile.TemporaryDirectory(prefix=f"vera_stage_{repo}_") as tmp_root:
            stage_dir = Path(tmp_root) / repo
            shutil.copytree(
                work_dir,
                stage_dir,
                ignore=shutil.ignore_patterns("__pycache__", "config.json", "config-*.json"),
            )

            Snapshotter.inject_placeholders(stage_dir, gh_user, repo, self.i18n, self.log)
            GitHubSync.ensure_repo(gh_user, gh_token, repo, self.i18n, self.log)
            GitHubSync.push(stage_dir, gh_user, gh_token, repo, changelog, ver, self.i18n, self.log)

            # Az újonnan létrejött/frissült .git előzményt visszamentjük a lokális verziómappába
            stage_git = stage_dir / ".git"
            work_git = work_dir / ".git"
            if stage_git.exists():
                if work_git.exists():
                    shutil.rmtree(work_git)
                shutil.copytree(stage_git, work_git)

        if self.cfg.config_path:
            synced = ConfigLocator.sync_end_version(self.cfg.config_path, self.app_dir, repo)
            self.cfg.switch_path(synced)

        return ver or "latest"

    def execute_pull(self, proj: dict, gh_user: str, gh_token: str) -> None:
        repo = proj["projec-name"]
        work_dir = Path(proj["project-loc"])
        GitHubSync.pull(work_dir, gh_user, gh_token, repo, self.i18n, self.log)

