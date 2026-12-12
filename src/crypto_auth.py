import json
from pathlib import Path
import subprocess

from .i18n import I18n


class CryptoAuth:
    @staticmethod
    def encrypt_credentials(
        cred_path: Path,
        username: str,
        token: str,
        passphrase: str,
        i18n: I18n | None = None,
    ) -> None:
        cred_path.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps({"username": username.strip(), "token": token.strip()})

        res = subprocess.run(
            [
                "gpg", "--batch", "--yes", "--symmetric",
                "--cipher-algo", "AES256",
                "--passphrase-fd", "0",
                "-o", str(cred_path),
            ],
            input=(passphrase + "\n" + payload).encode("utf-8"),
            capture_output=True,
        )
        if res.returncode != 0:
            err = res.stderr.decode(errors="ignore").strip()
            msg = i18n.t("gpg_enc_err", err=err) if i18n else f"GPG encryption error: {err}"
            raise RuntimeError(msg)

    @staticmethod
    def decrypt_credentials(
        cred_path: Path,
        passphrase: str,
        i18n: I18n | None = None,
    ) -> tuple[str, str]:
        if not cred_path.exists():
            msg = i18n.t("gpg_cred_missing", path=cred_path) if i18n else f"Missing credentials file: {cred_path}"
            raise FileNotFoundError(msg)

        res = subprocess.run(
            ["gpg", "--batch", "--yes", "--decrypt", "--passphrase-fd", "0", str(cred_path)],
            input=(passphrase + "\n").encode("utf-8"),
            capture_output=True,
        )
        if res.returncode != 0:
            msg = i18n.t("gpg_dec_err") if i18n else "Invalid passphrase or corrupted GPG file."
            raise ValueError(msg)

        data = json.loads(res.stdout.decode("utf-8"))
        return data["username"], data["token"]

