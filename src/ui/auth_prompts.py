from pathlib import Path
from typing import Callable

from ..crypto_auth import CryptoAuth
from ..i18n import I18n
from .dialogs import Dialogs

class AuthPrompts:
    def __init__(self, i18n: I18n, log: Callable[[str], None]):
        self.i18n = i18n
        self.log = log

    def create_credentials(self, cred_path: Path) -> tuple[str, str] | None:
        t = self.i18n.t
        user = Dialogs.ask_text(t("dlg_gh_user_title"), t("dlg_gh_user_msg"))
        if not user:
            return None

        token = Dialogs.ask_text(t("dlg_gh_token_title"), t("dlg_gh_token_msg"), secret=True)
        if not token:
            return None

        pwd = Dialogs.ask_text(t("dlg_pass_new_title"), t("dlg_pass_new_msg"), secret=True)
        if not pwd:
            return None

        try:
            CryptoAuth.encrypt_credentials(cred_path, user, token, pwd)
            self.log(t("log_cred_created", path=cred_path))
            return user, token
        except Exception as e:
            Dialogs.error(t("dlg_gpg_err"), str(e))
            return None

    def obtain_credentials(self, cred_path: Path) -> tuple[str, str] | None:
        t = self.i18n.t
        if not cred_path.exists():
            if Dialogs.ask_yes_no(t("dlg_cred_miss_title"), t("dlg_cred_miss_msg", path=cred_path)):
                return self.create_credentials(cred_path)
            return None

        pwd = Dialogs.ask_text(t("dlg_unlock_title"), t("dlg_unlock_msg", name=cred_path.name), secret=True)
        if not pwd:
            return None

        try:
            return CryptoAuth.decrypt_credentials(cred_path, pwd)
        except Exception as e:
            Dialogs.error(t("dlg_auth_err"), str(e))
            return None

