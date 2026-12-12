from pathlib import Path
from typing import Callable

from ..crypto_auth import CryptoAuth
from ..i18n import I18n
from .dialogs import Dialogs

class AuthPrompts:
    def __init__(self, i18n: I18n, log: Callable[[str], None]):
        self.i18n = i18n
        self.log = log

    def _ask_confirmed_secret(self, title: str, first_prompt: str, confirm_prompt: str, mismatch_msg: str) -> str | None:
        while True:
            first = Dialogs.ask_text(title, first_prompt, secret=True)
            if not first:
                return None
            second = Dialogs.ask_text(title, confirm_prompt, secret=True)
            if not second:
                return None
            if first == second:
                return first
            Dialogs.warn(title, mismatch_msg)

    def create_credentials(self, cred_path: Path) -> bool:
        t = self.i18n.t
        gh_user = Dialogs.ask_text(t("dlg_gh_user_title"), t("dlg_gh_user_msg"))
        if not gh_user:
            return False

        gh_tok = self._ask_confirmed_secret(
            t("dlg_gh_tok_title"),
            t("dlg_gh_tok_msg"),
            t("dlg_gh_tok_confirm"),
            t("dlg_tok_mismatch"),
        )
        if not gh_tok:
            return False

        pw = self._ask_confirmed_secret(
            t("dlg_gpg_new_title"),
            t("dlg_gpg_new_msg"),
            t("dlg_gpg_new_confirm"),
            t("dlg_pw_mismatch"),
        )
        if not pw:
            return False

        CryptoAuth.encrypt_credentials(cred_path, gh_user, gh_tok, pw, self.i18n)
        self.log(t("log_cred_saved", path=cred_path.name))
        return True

    def obtain_credentials(self, cred_path: Path) -> tuple[str, str] | None:
        t = self.i18n.t
        if not cred_path.exists():
            if not Dialogs.ask_yes_no(t("dlg_no_cred_title"), t("dlg_no_cred_msg", path=cred_path)):
                return None
            if not self.create_credentials(cred_path):
                return None

        pw = Dialogs.ask_text(t("dlg_unlock_title"), t("dlg_unlock_msg", name=cred_path.name), secret=True)
        if not pw:
            return None
        return CryptoAuth.decrypt_credentials(cred_path, pw, self.i18n)

