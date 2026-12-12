from pathlib import Path
from typing import Callable

from ..chpc_sync import ChpcSync
from ..config_locator import ConfigLocator
from ..config_manager import ConfigManager
from ..i18n import I18n
from .auth_prompts import AuthPrompts
from .dialogs import Dialogs


class ProjectWizard:
    def __init__(
        self,
        app_dir: Path,
        cfg: ConfigManager,
        i18n: I18n,
        auth: AuthPrompts,
        log: Callable[[str], None],
    ):
        self.app_dir = app_dir
        self.cfg = cfg
        self.i18n = i18n
        self.auth = auth
        self.log = log

    def _detect_platforms(self) -> list[str]:
        if ChpcSync.PLATFORMS_DIR.exists():
            found = sorted(p.stem.lower() for p in ChpcSync.PLATFORMS_DIR.glob("*.json"))
            if found:
                return found
        return ["github"]

    def _detect_vcs(self) -> list[str]:
        if ChpcSync.VCS_DIR.exists():
            found = sorted(p.stem.lower() for p in ChpcSync.VCS_DIR.glob("*.json"))
            if found:
                return found
        return ["git"]

    def ensure_initial_config(self) -> bool:
        t = self.i18n.t
        if self.cfg.exists():
            return True

        if Dialogs.ask_yes_no(t("dlg_import_cfg_title"), t("dlg_import_cfg_msg")):
            selected = Dialogs.pick_open_file(
                title=t("dlg_browse_cfg"),
                initial_dir=self.app_dir.parent,
                filetypes=[("JSON config", "config*.json"), ("All files", "*.*")],
            )
            if selected:
                imported = ConfigLocator.import_existing(selected, self.app_dir)
                self.cfg.switch_path(imported)
                self.log(t("log_cfg_imported", path=imported.name))
                return True

        default_new = ConfigLocator.build_target_path(self.app_dir, "default")
        if not Dialogs.ask_yes_no(t("dlg_no_cfg_title"), t("dlg_no_cfg_msg", path=default_new)):
            self.log(t("log_exit_no_cfg"))
            return False

        self.cfg.create_empty(default_new)
        self.cfg.set_language(self.i18n.lang)
        self.log(t("log_cfg_created", path=default_new.name))
        return self.add_project() is not None

    def add_project(self) -> str | None:
        t = self.i18n.t
        pname = Dialogs.ask_text(t("dlg_new_proj_title"), t("dlg_new_proj_msg"))
        if not pname:
            return None

        ploc = Dialogs.pick_directory(t("dlg_sel_loc", name=pname))
        if not ploc:
            return None

        default_cred = ploc.parent / f"{pname}.credentials.gpg"
        if Dialogs.ask_yes_no(t("dlg_cred_def_title"), t("dlg_cred_def_msg", path=default_cred)):
            pcred = default_cred
        else:
            pcred = Dialogs.pick_save_file(t("dlg_cred_save"), f"{pname}.credentials.gpg")
            if not pcred:
                return None

        platforms = self._detect_platforms()
        if len(platforms) > 1:
            chosen = Dialogs.ask_text(
                t("dlg_platform_title"),
                t("dlg_platform_msg", options=", ".join(platforms)),
            )
            if not chosen:
                return None
            platform = chosen.strip().lower()
            if platform not in platforms:
                platform = platforms[0]
        else:
            platform = platforms[0]

        vcs_list = self._detect_vcs()
        if len(vcs_list) > 1:
            chosen_vcs = Dialogs.ask_text(
                t("dlg_vcs_title"),
                t("dlg_vcs_msg", options=", ".join(vcs_list)),
            )
            if not chosen_vcs:
                return None
            vcs = chosen_vcs.strip().lower()
            if vcs not in vcs_list:
                vcs = vcs_list[0]
        else:
            vcs = vcs_list[0]

        is_private = Dialogs.ask_yes_no(t("dlg_private_title"), t("dlg_private_msg", name=pname))

        if self.cfg.config_path and "-default-" in self.cfg.config_path.name:
            renamed = ConfigLocator.build_target_path(self.app_dir, pname)
            self.cfg.config_path.rename(renamed)
            self.cfg.switch_path(renamed)

        self.cfg.upsert_project(
            pname,
            str(ploc),
            str(pcred),
            code_hosting_platform=platform,
            version_control_system=vcs,
            private=is_private,
        )
        self.log(t("log_proj_saved", name=pname))

        if not pcred.exists():
            self.auth.create_credentials(pcred)

        return pname

