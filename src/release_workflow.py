from pathlib import Path
import shutil
import tempfile
from typing import Callable

from .chpc_sync import ChpcSync
from .doc_clean_code.llms_generator import LlmsGenerator
from .doc_clean_code.reference_generator import ReferenceGenerator
from .community_standards import CommunityStandards
from .config_locator import ConfigLocator
from .config_manager import ConfigManager
from .doc_clean_code.changelog_processor import ChangelogProcessor
from .i18n import I18n
from .snapshotter import Snapshotter
from .pre_push_checks import run_checks

class ReleaseWorkflow:
    def __init__(self, app_dir: Path, cfg: ConfigManager, i18n: I18n, log: Callable[[str], None]):
        self.app_dir = app_dir
        self.cfg = cfg
        self.i18n = i18n
        self.log = log

    def execute_push(
        self,
        proj: dict,
        username: str,
        token: str,
        new_version: str | None = None,
        new_notes: str | None = None,
        contacts: list[str] | None = None,
        headless: bool = False,
    ) -> str:
        repo = proj.get("project-name") or proj["projec-name"]
        src_dir = Path(proj["project-loc"])
        vendor = proj.get("code_hosting_platform")
        vcs = proj.get("version_control_system")
        is_private = bool(proj.get("private", False))

        checks = proj.get("pre_push_checks") or []
        if checks:
            errors = run_checks(src_dir, checks)
            if errors:
                raise RuntimeError("Pre-push checks failed:\n" + "\n".join(errors))
            self.log("Pre-push checks passed")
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
            work_dir = Snapshotter.create_version_snapshot(src_dir, ver, self.i18n, self.log, vcs=vcs)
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

        stage_ignores = Snapshotter.get_ignore_patterns(
            project_dir=work_dir,
            vcs=vcs,
            include_vcs_metadata=False,
        )

        with tempfile.TemporaryDirectory(prefix=f"vera_stage_{repo}_") as tmp_root:
            stage_dir = Path(tmp_root) / repo
            shutil.copytree(
                work_dir,
                stage_dir,
                ignore=shutil.ignore_patterns(*stage_ignores),
            )

            CommunityStandards.apply_missing(
                stage_dir,
                vendor=vendor,
                target_subdir=proj.get("community_standards_dir"),
                i18n=self.i18n,
                log=self.log,
            )

            from .ui.dialogs import Dialogs

            if contacts:
                contact_label = Dialogs.format_contact_list(contacts, conjunction="and")
            elif headless:
                contact_label = username
            else:
                contributors = ChpcSync.list_contributors(username, token, repo, self.i18n, vendor=vendor)
                contact_label = username
                if len(contributors) > 1:
                    picked = Dialogs.ask_multi_select(
                        self.i18n.t("dlg_contacts_title"),
                        self.i18n.t("dlg_contacts_msg"),
                        contributors,
                        default_selected=username,
                    )
                    contact_label = Dialogs.format_contact_list(picked, conjunction="and")

            Snapshotter.inject_placeholders(stage_dir, contact_label, repo, self.i18n, self.log)
            llms_file = LlmsGenerator.generate(stage_dir, repo, version=ver, vcs=vcs)
            ref_file = ReferenceGenerator.generate(stage_dir)
            work_ref = work_dir / ref_file.relative_to(stage_dir)
            work_ref.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ref_file, work_ref)
            self.log(self.i18n.t("log_ref_generated", file=str(ref_file.relative_to(stage_dir))))
            shutil.copy2(llms_file, work_dir / llms_file.name)
            self.log(self.i18n.t("log_llms_generated", file=llms_file.name))

            ChpcSync.ensure_repo(
                username,
                token,
                repo,
                self.i18n,
                self.log,
                private=is_private,
                vendor=vendor,
            )
            ChpcSync.push(
                stage_dir,
                username,
                token,
                repo,
                changelog,
                ver,
                self.i18n,
                self.log,
                vendor=vendor,
                vcs=vcs,
            )
            ChpcSync.sync_metadata(stage_dir, work_dir, self.i18n, vcs=vcs)

        return ver or "latest"

    def execute_pull(self, proj: dict, username: str, token: str) -> None:
        repo = proj.get("project-name") or proj["projec-name"]
        work_dir = Path(proj["project-loc"])
        vendor = proj.get("code_hosting_platform")
        vcs = proj.get("version_control_system")
        ChpcSync.pull(work_dir, username, token, repo, self.i18n, self.log, vendor=vendor, vcs=vcs)

