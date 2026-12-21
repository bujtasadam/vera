from pathlib import Path
import tkinter as tk

from ..config_manager import ConfigManager
from ..i18n import I18n
from ..release_workflow import ReleaseWorkflow
from .auth_prompts import AuthPrompts
from .dialogs import Dialogs
from .log_panel import LogPanel
from .project_info_panel import ProjectInfoPanel
from .project_wizard import ProjectWizard
from .release_notes_panel import ReleaseNotesPanel
from .theme_loader import ThemeLoader
from .top_bar import TopBar

class VeraApp:
    def __init__(self, root: tk.Tk, app_dir: Path, cfg: ConfigManager, i18n: I18n):
        self.root = root
        self.app_dir = app_dir
        self.cfg = cfg
        self.i18n = i18n
        self.root.geometry("760x700")

        self.themes = ThemeLoader(root, default_theme=cfg.get_theme())
        self.auth = AuthPrompts(i18n, self.log)
        self.wizard = ProjectWizard(app_dir, cfg, i18n, self.auth, self.log)
        self.workflow = ReleaseWorkflow(app_dir, cfg, i18n, self.log)

        self._build_ui()
        self._apply_theme_and_texts()
        self.root.after(100, self._startup)

    def _build_ui(self) -> None:
        self.top_bar = TopBar(
            self.root,
            on_select=self._on_select,
            on_new=self._on_add_project,
            on_reload=self._reload,
            on_select_theme=self._on_select_theme,
            on_recheck_themes=self.themes.rescan,
            on_toggle_lang=self._toggle_lang,
        )
        self.top_bar.pack(fill=tk.X)

        self.info_panel = ProjectInfoPanel(self.root)
        self.info_panel.pack(fill=tk.X, padx=12, pady=4)

        self.log_panel = LogPanel(
            self.root,
            on_push=self._on_push,
            on_pull=self._on_pull,
            on_toggle_classic=self.cfg.set_log_classic,
            initial_classic=self.cfg.get_log_classic(),
        )

        self.log_panel.pack(fill=tk.BOTH, expand=True)

        self.notes_panel = ReleaseNotesPanel(self.root)
        self.notes_panel.pack(fill=tk.X, padx=12, pady=(4, 12))

    def _apply_theme_and_texts(self) -> None:
        t = self.i18n.t
        self.root.title(t("app_title"))
        self.top_bar.apply_texts(
            self.i18n,
            current_theme=self.themes.current,
            results=self.themes.results,
            menu_colors=self.themes.menu_colors(),
        )
        self.info_panel.apply_texts(self.i18n)
        self.log_panel.apply_texts(self.i18n)
        self.notes_panel.apply_texts(self.i18n)

        colors = self.themes.text_colors()
        self.log_panel.apply_theme_colors(colors)
        self.notes_panel.apply_theme_colors(colors)
        self._on_select()

    def _on_select_theme(self, theme_name: str) -> None:
        applied = self.themes.apply(theme_name)
        self.cfg.set_theme(applied)
        self._apply_theme_and_texts()

    def _toggle_lang(self) -> None:
        self.cfg.set_language(self.i18n.toggle())
        self._apply_theme_and_texts()

    def log(self, msg: str) -> None:
        self.log_panel.append(msg)
        self.root.update_idletasks()

    def _startup(self) -> None:
        if self.wizard.ensure_initial_config():
            self._reload()

    def _reload(self) -> None:
        t = self.i18n.t
        try:
            self.cfg.load()
        except Exception as e:
            Dialogs.error(t("dlg_bad_cfg_title"), t("dlg_bad_cfg_msg", err=e))
            return

        self.themes.apply(self.cfg.get_theme())
        self.log_panel.set_classic(self.cfg.get_log_classic())
        self._apply_theme_and_texts()

        projects = self.cfg.get_projects()
        if not projects:
            if Dialogs.ask_yes_no(t("dlg_empty_cfg_title"), t("dlg_empty_cfg_msg")):
                self._on_add_project()
            return

        self.top_bar.set_projects([p["projec-name"] for p in projects])
        self._on_select()

    def _on_add_project(self) -> None:
        added = self.wizard.add_project()
        if added:
            self._reload()
            self.top_bar.select_project(added)
            self._on_select()

    def _on_select(self) -> None:
        proj = self.cfg.get_project(self.top_bar.selected_project())
        self.info_panel.update_project(proj, self.i18n)

    def _on_push(self) -> None:
        t = self.i18n.t
        proj = self.cfg.get_project(self.top_bar.selected_project())
        if not proj:
            Dialogs.warn(t("dlg_no_proj_title"), t("dlg_no_proj_msg"))
            return

        repo = proj["projec-name"]
        if not Path(proj["project-loc"]).exists():
            Dialogs.error(t("dlg_no_dir_title"), t("dlg_no_dir_msg", path=proj["project-loc"]))
            return

        new_ver, new_notes = self.notes_panel.get_input()
        self.log("-" * 50)
        self.log(t("log_deploy_start", name=repo))
        creds = self.auth.obtain_credentials(Path(proj["project-c"]))
        if not creds:
            self.log(t("log_aborted_auth"))
            return

        try:
            if self.notes_panel.pre_push_var.get() and not proj.get("pre_push_checks"):
                proj = dict(proj, pre_push_checks=[{"type": "python-syntax"}, {"type": "json-valid"}])
            ver = self.workflow.execute_push(proj, creds[0], creds[1], new_version=new_ver, new_notes=new_notes)
            self.notes_panel.clear()
            self._on_select()
            Dialogs.info(t("dlg_done_title"), t("dlg_push_done", name=repo, ver=ver))
        except Exception as e:
            self.log(t("log_err", err=e))
            Dialogs.error(t("dlg_push_err"), str(e))

    def _on_pull(self) -> None:
        t = self.i18n.t
        proj = self.cfg.get_project(self.top_bar.selected_project())
        if not proj:
            return

        creds = self.auth.obtain_credentials(Path(proj["project-c"]))
        if not creds:
            return

        try:
            self.workflow.execute_pull(proj, creds[0], creds[1])
            self._on_select()
            Dialogs.info(t("dlg_done_title"), t("dlg_pull_done", name=proj["projec-name"]))
        except Exception as e:
            self.log(t("log_err", err=e))
            Dialogs.error(t("dlg_pull_err"), str(e))

