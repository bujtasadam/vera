from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk

from .config_manager import ConfigManager
from .crypto_auth import CryptoAuth
from .github_sync import GitHubSync
from .i18n import I18n
from .readme_parser import ReadmeParser
from .snapshotter import Snapshotter

class VeraApp:
    def __init__(self, root: tk.Tk, cfg: ConfigManager, i18n: I18n):
        self.root = root
        self.cfg = cfg
        self.i18n = i18n
        self.root.geometry("700x520")

        self._build_ui()
        self._apply_texts()
        self.root.after(100, self._init_config)

    def _build_ui(self):
        top = tk.Frame(self.root, padx=12, pady=10)
        top.pack(fill=tk.X)

        self.lbl_proj = tk.Label(top, font=("Sans", 10, "bold"))
        self.lbl_proj.pack(side=tk.LEFT)
        self.project_var = tk.StringVar()
        self.combo = ttk.Combobox(top, textvariable=self.project_var, state="readonly", width=24)
        self.combo.pack(side=tk.LEFT, padx=8)
        self.combo.bind("<<ComboboxSelected>>", self._on_select)

        self.btn_new = tk.Button(top, command=self._add_project)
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
        self.btn_push = tk.Button(act, bg="#1f883d", fg="white", font=("Sans", 10, "bold"), pady=6, command=self.run_deploy)
        self.btn_push.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))
        self.btn_pull = tk.Button(act, bg="#0969da", fg="white", font=("Sans", 10, "bold"), pady=6, command=self.run_pull)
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
        new_lang = self.i18n.toggle()
        self.cfg.set_language(new_lang)
        self._apply_texts()

    def log(self, msg: str):
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, msg + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)
        self.root.update_idletasks()

    def _init_config(self):
        t = self.i18n.t
        if not self.cfg.exists():
            if not messagebox.askyesno(t("dlg_no_cfg_title"), t("dlg_no_cfg_msg", path=self.cfg.config_path)):
                self.log(t("log_exit_no_cfg"))
                return
            self.cfg.create_empty()
            self.cfg.set_language(self.i18n.lang)
            self.log(t("log_cfg_created", path=self.cfg.config_path))
            self._add_project()
        else:
            self._reload()

    def _reload(self):
        t = self.i18n.t
        try:
            self.cfg.load()
        except Exception as e:
            messagebox.showerror(t("dlg_bad_cfg_title"), t("dlg_bad_cfg_msg", err=e))
            return
        projects = self.cfg.get_projects()
        if not projects:
            if messagebox.askyesno(t("dlg_empty_cfg_title"), t("dlg_empty_cfg_msg")):
                self._add_project()
            return
        self.combo["values"] = [p["projec-name"] for p in projects]
        self.combo.current(0)
        self._on_select()

    def _add_project(self):
        t = self.i18n.t
        pname = simpledialog.askstring(t("dlg_new_proj_title"), t("dlg_new_proj_msg"))
        if not pname:
            return
        pname = pname.strip()
        ploc = filedialog.askdirectory(title=t("dlg_sel_loc", name=pname))
        if not ploc:
            return
        default_cred = str(Path(ploc).parent / f"{pname}.credentials.gpg")
        if messagebox.askyesno(t("dlg_cred_def_title"), t("dlg_cred_def_msg", path=default_cred)):
            pcred = default_cred
        else:
            pcred = filedialog.asksaveasfilename(title=t("dlg_cred_save"), initialfile=f"{pname}.credentials.gpg")
            if not pcred:
                return
        self.cfg.upsert_project(pname, ploc, pcred)
        self.log(t("log_proj_saved", name=pname))
        if not Path(pcred).exists():
            self._create_creds(Path(pcred))
        self._reload()
        self.project_var.set(pname)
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

    def _create_creds(self, cred_path: Path) -> tuple[str, str] | None:
        t = self.i18n.t
        user = simpledialog.askstring(t("dlg_gh_user_title"), t("dlg_gh_user_msg"))
        token = simpledialog.askstring(t("dlg_gh_token_title"), t("dlg_gh_token_msg"), show="*") if user else None
        pwd = simpledialog.askstring(t("dlg_pass_new_title"), t("dlg_pass_new_msg"), show="*") if token else None
        if not (user and token and pwd):
            return None
        try:
            CryptoAuth.encrypt_credentials(cred_path, user, token, pwd)
            self.log(t("log_cred_created", path=cred_path))
            return user.strip(), token.strip()
        except Exception as e:
            messagebox.showerror(t("dlg_gpg_err"), str(e))
            return None

    def _get_creds(self, cred_path: Path) -> tuple[str, str] | None:
        t = self.i18n.t
        if not cred_path.exists():
            if messagebox.askyesno(t("dlg_cred_miss_title"), t("dlg_cred_miss_msg", path=cred_path)):
                return self._create_creds(cred_path)
            return None
        pwd = simpledialog.askstring(t("dlg_unlock_title"), t("dlg_unlock_msg", name=cred_path.name), show="*")
        if not pwd:
            return None
        try:
            return CryptoAuth.decrypt_credentials(cred_path, pwd)
        except Exception as e:
            messagebox.showerror(t("dlg_auth_err"), str(e))
            return None

    def run_deploy(self):
        t = self.i18n.t
        proj = self.cfg.get_project(self.project_var.get())
        if not proj:
            messagebox.showwarning(t("dlg_no_proj_title"), t("dlg_no_proj_msg"))
            return
        repo, src_dir = proj["projec-name"], Path(proj["project-loc"])
        if not src_dir.exists():
            messagebox.showerror(t("dlg_no_dir_title"), t("dlg_no_dir_msg", path=src_dir))
            return
        self.log("-" * 50)
        self.log(t("log_deploy_start", name=repo))
        creds = self._get_creds(Path(proj["project-c"]))
        if not creds:
            self.log(t("log_aborted_auth"))
            return
        ver, changelog = ReadmeParser.parse(src_dir / "README.md")
        if ver:
            work_dir = Snapshotter.create_version_snapshot(src_dir, ver, self.i18n, self.log)
            self.cfg.update_project_location(repo, str(work_dir))
            self._on_select()
        else:
            work_dir = src_dir
            self.log(t("log_no_ver"))
        try:
            Snapshotter.inject_placeholders(work_dir, creds[0], repo, self.i18n, self.log)
            GitHubSync.ensure_repo(creds[0], creds[1], repo, self.i18n, self.log)
            GitHubSync.push(work_dir, creds[0], creds[1], repo, changelog, ver, self.i18n, self.log)
            messagebox.showinfo(t("dlg_done_title"), t("dlg_push_done", name=repo, ver=ver or "latest"))
        except Exception as e:
            self.log(t("log_err", err=e))
            messagebox.showerror(t("dlg_push_err"), str(e))

    def run_pull(self):
        t = self.i18n.t
        proj = self.cfg.get_project(self.project_var.get())
        if not proj:
            return
        repo, work_dir = proj["projec-name"], Path(proj["project-loc"])
        creds = self._get_creds(Path(proj["project-c"]))
        if not creds:
            return
        try:
            GitHubSync.pull(work_dir, creds[0], creds[1], repo, self.i18n, self.log)
            messagebox.showinfo(t("dlg_done_title"), t("dlg_pull_done", name=repo))
        except Exception as e:
            self.log(t("log_err", err=e))
            messagebox.showerror(t("dlg_pull_err"), str(e))

