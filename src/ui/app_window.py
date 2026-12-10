from pathlib import Path
import tkinter as tk
from tkinter import ttk

from ..config_manager import ConfigManager
from ..i18n import I18n
from ..readme_parser import ReadmeParser
from ..release_workflow import ReleaseWorkflow
from .auth_prompts import AuthPrompts
from .dialogs import Dialogs
from .project_wizard import ProjectWizard

class VeraApp:
    def __init__(self, root: tk.Tk, app_dir: Path, cfg: ConfigManager, i18n: I18n):
        self.root = root
        self.app_dir = app_dir
        self.cfg = cfg
        self.i18n = i18n
        self.root.geometry("700x520")

        self.auth = AuthPrompts(i18n, self.log)
        self.wizard = ProjectWizard(app_dir, cfg, i18n, self.auth, self.log)
        self.workflow = ReleaseWorkflow(app_dir, cfg, i18n, self.log)

        self._build_ui()
        self._apply_texts()
        self.root.after(100, self._startup)

    def _build_ui(self):
        top = tk.Frame(self.root, padx=12, pady=10)
        top.pack(fill=tk.X)

        self.lbl_proj = tk.Label(top, font=("Sans", 10, "bold"))
        self.lbl_proj.pack(side=tk.LEFT)
        self.project_var = tk.StringVar()
        self.combo = ttk.Combobox(top, textvariable=self.project_var, state="readonly", width=24)
        self.combo.pack(side=tk.LEFT, padx=8)
        self.combo.bind("<<ComboboxSelected>>", self._on_select)

        self.btn_new = tk.Button(top, command=self._on_add_project)
        self.btn_new.pack(side=tk.LEFT, padx=4)
        self.btn_reload = tk.Button(top, command=self._reload)
        self.btn_reload.pack(side=tk.LEFT, padx=4)
        self.btn_lang = tk.Button(top, width=4, command=self._toggle_lang)
        self.btn_lang.pack(side=tk.RIGHT)

        self.info_frame = tk.LabelFrame(self.root, padx=12, pady=8)
        self.info_frame.pack(fill=tk.X, padx=12, pady=4)
        self.lbl_loc = tk.Label(self.info_frame, anchor="w")
        self.lbl_loc.pack(fill=tk.X)
        self.lbl_cred = tk.Label(self.info_frame, anchor="w")
        self.lbl_cred.pack(fill=tk.X)
        self.lbl_ver = tk.Label(self.info_frame, anchor="w", fg="#1a73e8")
        self.lbl_ver.pack(fill=tk.X)

        act = tk.Frame(self.root, padx=12, pady=8)
        act.pack(fill=tk.X)
        self.btn_push = tk.Button(act, bg="#1f883d", fg="white", font=("Sans", 10, "bold"), pady=6, command=self._on_push)
        self.btn_push.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))
        self.btn_pull = tk.Button(act, bg="#0969da", fg="white", font=("Sans", 10, "bold"), pady=6, command=self._on_pull)
        self.btn_pull.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(6, 0))

        self.log_frame = tk.LabelFrame(self.root, padx=8, pady=8)
        self.log_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=(4, 12))
        self.log_text = tk.Text(self.log_frame, height=14, state=tk.DISABLED, bg="#18181c", fg="#e6edf3", font=("Monospace", 9))
        self.log_text.pack(fill=tk.BOTH, expand=True)

    def _apply_texts(self):
        t = self.i18n.t
        self.root.title(t("app_title"))
        self.lbl_proj.config(text=t("lbl_project"))
        self.btn_new.config(text=t("btn_new_project"))
        self.btn_reload.config(text=t("btn_reload"))
        self.btn_lang.config(text=t("lang_btn"))
        self.info_frame.config(text=t("frame_info"))
        self.btn_push.config(text=t("btn_push"))
        self.btn_pull.config(text=t("btn_pull"))
        self.log_frame.config(text=t("frame_log"))
        self._on_select()

    def _toggle_lang(self):
        self.cfg.set_language(self.i18n.toggle())
        self._apply_texts()

    def log(self, msg: str):
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, msg + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)
        self.root.update_idletasks()

    def _startup(self):
        if self.wizard.ensure_initial_config():
            self._reload()

    def _reload(self):
        t = self.i18n.t
        try:
            self.cfg.load()
        except Exception as e:
            Dialogs.error(t("dlg_bad_cfg_title"), t("dlg_bad_cfg_msg", err=e))
            return

        projects = self.cfg.get_projects()
        if not projects:
            if Dialogs.ask_yes_no(t("dlg_empty_cfg_title"), t("dlg_empty_cfg_msg")):
                self._on_add_project()
            return

        self.combo["values"] = [p["projec-name"] for p in projects]
        if self.project_var.get() not in self.combo["values"]:
            self.combo.current(0)
        self._on_select()

    def _on_add_project(self):
        added = self.wizard.add_project()
        if added:
            self._reload()
            self.project_var.set(added)
            self._on_select()

    def _on_select(self, _event=None):
        t = self.i18n.t
        proj = self.cfg.get_project(self.project_var.get())
        if not proj:
            self.lbl_loc.config(text=t("lbl_loc", val="-"))
            self.lbl_cred.config(text=t("lbl_cred", val="-"))
            self.lbl_ver.config(text=t("lbl_ver", val="-"))
            return

        self.lbl_loc.config(text=t("lbl_loc", val=proj.get("project-loc", "-")))
        self.lbl_cred.config(text=t("lbl_cred", val=proj.get("project-c", "-")))
        ver, _ = ReadmeParser.parse(Path(proj["project-loc"]) / "README.md")
        self.lbl_ver.config(text=t("lbl_ver", val=ver or t("ver_missing")))

    def _on_push(self):
        t = self.i18n.t
        proj = self.cfg.get_project(self.project_var.get())
        if not proj:
            Dialogs.warn(t("dlg_no_proj_title"), t("dlg_no_proj_msg"))
            return

        repo = proj["projec-name"]
        if not Path(proj["project-loc"]).exists():
            Dialogs.error(t("dlg_no_dir_title"), t("dlg_no_dir_msg", path=proj["project-loc"]))
            return

        self.log("-" * 50)
        self.log(t("log_deploy_start", name=repo))
        creds = self.auth.obtain_credentials(Path(proj["project-c"]))
        if not creds:
            self.log(t("log_aborted_auth"))
            return

        try:
            ver = self.workflow.execute_push(proj, creds[0], creds[1])
            self._on_select()
            Dialogs.info(t("dlg_done_title"), t("dlg_push_done", name=repo, ver=ver))
        except Exception as e:
            self.log(t("log_err", err=e))
            Dialogs.error(t("dlg_push_err"), str(e))

    def _on_pull(self):
        t = self.i18n.t
        proj = self.cfg.get_project(self.project_var.get())
        if not proj:
            return

        creds = self.auth.obtain_credentials(Path(proj["project-c"]))
        if not creds:
            return

        try:
            self.workflow.execute_pull(proj, creds[0], creds[1])
            Dialogs.info(t("dlg_done_title"), t("dlg_pull_done", name=proj["projec-name"]))
        except Exception as e:
            self.log(t("log_err", err=e))
            Dialogs.error(t("dlg_pull_err"), str(e))

