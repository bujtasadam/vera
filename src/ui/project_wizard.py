from pathlib import Path
from typing import Callable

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

        if self.cfg.config_path and "-default-" in self.cfg.config_path.name:
            renamed = ConfigLocator.build_target_path(self.app_dir, pname)
            self.cfg.config_path.rename(renamed)
            self.cfg.switch_path(renamed)

        self.cfg.upsert_project(pname, str(ploc), str(pcred))
        self.log(t("log_proj_saved", name=pname))

        if not pcred.exists():
            self.auth.create_credentials(pcred)

        return pname

