from pathlib import Path
import tkinter as tk
from tkinter import ttk

from ..config_manager import ConfigManager
from ..doc_clean_code.changelog_processor import ChangelogProcessor
from ..i18n import I18n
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
        self.root.geometry("740x680")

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
        self.lbl_doc_plan = tk.Label(self.info_frame, anchor="w", fg="#9a6700", font=("Sans", 9, "bold"))
        self.lbl_doc_plan.pack(fill=tk.X, pady=(4, 0))

        act = tk.Frame(self.root, padx=12, pady=6)
        act.pack(fill=tk.X)
        self.btn_push = tk.Button(act, bg="#1f883d", fg="white", font=("Sans", 10, "bold"), pady=6, command=self._on_push)
        self.btn_push.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))
        self.btn_pull = tk.Button(act, bg="#0969da", fg="white", font=("Sans", 10, "bold"), pady=6, command=self._on_pull)
        self.btn_pull.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(6, 0))

        self.log_frame = tk.LabelFrame(self.root, padx=8, pady=6)
        self.log_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=4)
        self.log_text = tk.Text(self.log_frame, height=10, state=tk.DISABLED, bg="#18181c", fg="#e6edf3", font=("Monospace", 9))
        self.log_text.pack(fill=tk.BOTH, expand=True)

        # Új verzió és changelog beviteli doboz az ablak alján
        self.notes_frame = tk.LabelFrame(self.root, padx=10, pady=8)
        self.notes_frame.pack(fill=tk.X, padx=12, pady=(4, 12))

        ver_row = tk.Frame(self.notes_frame)
        ver_row.pack(fill=tk.X, pady=(0, 4))
        self.lbl_new_ver = tk.Label(ver_row, font=("Sans", 9, "bold"))
        self.lbl_new_ver.pack(side=tk.LEFT)
        self.new_ver_var = tk.StringVar()
        self.entry_new_ver = tk.Entry(ver_row, textvariable=self.new_ver_var, width=16)
        self.entry_new_ver.pack(side=tk.LEFT, padx=8)
        self.lbl_notes_hint = tk.Label(ver_row, fg="#57606a", font=("Sans", 8))
        self.lbl_notes_hint.pack(side=tk.LEFT)

        self.notes_text = tk.Text(self.notes_frame, height=4, font=("Monospace", 9))
        self.notes_text.pack(fill=tk.X)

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
        self.notes_frame.config(text=t("frame_new_release"))
        self.lbl_new_ver.config(text=t("lbl_new_ver"))
        self.lbl_notes_hint.config(text=t("lbl_notes_hint"))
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
            self.lbl_doc_plan.config(text="")
            return

        loc_path = Path(proj.get("project-loc", ""))
        self.lbl_loc.config(text=t("lbl_loc", val=str(loc_path)))
        self.lbl_cred.config(text=t("lbl_cred", val=proj.get("project-c", "-")))

        if not loc_path.exists():
            self.lbl_ver.config(text=t("lbl_ver", val=t("ver_missing")))
            self.lbl_doc_plan.config(text="")
            return

        plan = ChangelogProcessor.preview_plan(loc_path)
        ver = plan["latest_ver"]
        self.lbl_ver.config(text=t("lbl_ver", val=ver or t("ver_missing")))

        if plan["needs_creation"]:
            self.lbl_doc_plan.config(
                text=t("plan_create_cl", count=plan["extracted_count"]),
                fg="#9a6700",
            )
        elif plan["needs_migration"]:
            self.lbl_doc_plan.config(
                text=t("plan_merge_cl", count=plan["extracted_count"]),
                fg="#9a6700",
            )
        else:
            self.lbl_doc_plan.config(
                text=t("plan_clean_cl", ver=ver or "-"),
                fg="#1a7f37",
            )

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

        new_ver = self.new_ver_var.get().strip() or None
        new_notes = self.notes_text.get("1.0", tk.END).strip() or None

        self.log("-" * 50)
        self.log(t("log_deploy_start", name=repo))
        creds = self.auth.obtain_credentials(Path(proj["project-c"]))
        if not creds:
            self.log(t("log_aborted_auth"))
            return

        try:
            ver = self.workflow.execute_push(
                proj,
                creds[0],
                creds[1],
                new_version=new_ver,
                new_notes=new_notes,
            )
            self.new_ver_var.set("")
            self.notes_text.delete("1.0", tk.END)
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
            self._on_select()
            Dialogs.info(t("dlg_done_title"), t("dlg_pull_done", name=proj["projec-name"]))
        except Exception as e:
            self.log(t("log_err", err=e))
            Dialogs.error(t("dlg_pull_err"), str(e))

