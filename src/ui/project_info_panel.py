from pathlib import Path
import tkinter as tk
from tkinter import ttk

from ..doc_clean_code.changelog_processor import ChangelogProcessor
from ..i18n import I18n

class ProjectInfoPanel(ttk.LabelFrame):
    def __init__(self, parent: tk.Misc):
        super().__init__(parent, padding=(12, 8))
        self.lbl_loc = ttk.Label(self, anchor="w")
        self.lbl_loc.pack(fill=tk.X)

        self.lbl_cred = ttk.Label(self, anchor="w")
        self.lbl_cred.pack(fill=tk.X)

        self.lbl_ver = ttk.Label(self, anchor="w", style="Version.TLabel")
        self.lbl_ver.pack(fill=tk.X)

        self.lbl_doc_plan = ttk.Label(self, anchor="w", style="PlanWarn.TLabel")
        self.lbl_doc_plan.pack(fill=tk.X, pady=(4, 0))

    def apply_texts(self, i18n: I18n) -> None:
        self.config(text=i18n.t("frame_info"))

    def update_project(self, proj: dict | None, i18n: I18n) -> None:
        t = i18n.t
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
            self.lbl_doc_plan.config(text=t("plan_create_cl", count=plan["extracted_count"]), style="PlanWarn.TLabel")
        elif plan["needs_migration"]:
            self.lbl_doc_plan.config(text=t("plan_merge_cl", count=plan["extracted_count"]), style="PlanWarn.TLabel")
        else:
            self.lbl_doc_plan.config(text=t("plan_clean_cl", ver=ver or "-"), style="PlanOk.TLabel")

