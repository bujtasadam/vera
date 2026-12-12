from pathlib import Path
import shutil
import tempfile
from typing import Callable

from .chpc_sync import ChpcSync
from .config_locator import ConfigLocator
from .config_manager import ConfigManager
from .doc_clean_code.changelog_processor import ChangelogProcessor
from .i18n import I18n
from .snapshotter import Snapshotter

class ReleaseWorkflow:
    def __init__(self, app_dir: Path, cfg: ConfigManager, i18n: I18n, log: Callable[[str], None]):
        self.app_dir = app_dir
        self.cfg = cfg
        self.i18n = i18n
        self.log = log

    def execute_push(
        self,
        proj: dict,
        gh_user: str,
        gh_token: str,
        new_version: str | None = None,
        new_notes: str | None = None,
    ) -> str:
        repo = proj["projec-name"]
        src_dir = Path(proj["project-loc"])
        vendor = proj.get("code_hosting_platform", "github")
        vcs = proj.get("version_control_system", "git")
        is_private = bool(proj.get("private", False))

        plan = ChangelogProcessor.preview_plan(src_dir)
        if plan["needs_creation"]:
            self.log(self.i18n.t("log_cl_created", count=plan["extracted_count"]))
        elif plan["needs_migration"]:
            self.log(self.i18n.t("log_cl_merged", count=plan["extracted_count"]))

        ver, changelog = ChangelogProcessor.sync_and_add(
            src_dir,
            new_version=new_version,
            new_notes=new_notes,
        )

        if ver:
            work_dir = Snapshotter.create_version_snapshot(src_dir, ver, self.i18n, self.log)
        else:
            work_dir = src_dir
            self.log(self.i18n.t("log_no_ver"))

        if self.cfg.config_path:
            if work_dir.resolve() != self.cfg.config_path.parent.resolve():
                for old_cfg in work_dir.glob("config-*.json"):
                    old_cfg.unlink()
                copied_cfg = ConfigLocator.import_existing(self.cfg.config_path, work_dir)
                synced_cfg = ConfigLocator.sync_end_version(copied_cfg, work_dir, repo)
                self.cfg.switch_path(synced_cfg)
                self.log(self.i18n.t("log_cfg_imported", path=synced_cfg.name))
            else:
                synced_cfg = ConfigLocator.sync_end_version(self.cfg.config_path, work_dir, repo)
                self.cfg.switch_path(synced_cfg)

        self.cfg.update_project_location(repo, str(work_dir))

        with tempfile.TemporaryDirectory(prefix=f"vera_stage_{repo}_") as tmp_root:
            stage_dir = Path(tmp_root) / repo
            shutil.copytree(
                work_dir,
                stage_dir,
                ignore=shutil.ignore_patterns(*Snapshotter.SENSITIVE_PATTERNS),
            )

            Snapshotter.inject_placeholders(stage_dir, gh_user, repo, self.i18n, self.log)
            ChpcSync.ensure_repo(
                gh_user,
                gh_token,
                repo,
                self.i18n,
                self.log,
                private=is_private,
                vendor=vendor,
            )
            ChpcSync.push(
                stage_dir,
                gh_user,
                gh_token,
                repo,
                changelog,
                ver,
                self.i18n,
                self.log,
                vendor=vendor,
                vcs=vcs,
            )

            stage_git = stage_dir / ".git"
            work_git = work_dir / ".git"
            if stage_git.exists():
                if work_git.exists():
                    shutil.rmtree(work_git)
                shutil.copytree(stage_git, work_git)

        return ver or "latest"

    def execute_pull(self, proj: dict, gh_user: str, gh_token: str) -> None:
        repo = proj["projec-name"]
        work_dir = Path(proj["project-loc"])
        vendor = proj.get("code_hosting_platform", "github")
        vcs = proj.get("version_control_system", "git")
        ChpcSync.pull(work_dir, gh_user, gh_token, repo, self.i18n, self.log, vendor=vendor, vcs=vcs)

