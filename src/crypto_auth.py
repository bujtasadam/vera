import json
from pathlib import Path
import subprocess


class CryptoAuth:
    @staticmethod
    def encrypt_credentials(cred_path: Path, username: str, token: str, passphrase: str) -> None:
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
            raise RuntimeError(f"GPG titkosítási hiba: {err}")

    @staticmethod
    def decrypt_credentials(cred_path: Path, passphrase: str) -> tuple[str, str]:
        if not cred_path.exists():
            raise FileNotFoundError(f"Hiányzó hitelesítő fájl: {cred_path}")

        res = subprocess.run(
            ["gpg", "--batch", "--yes", "--decrypt", "--passphrase-fd", "0", str(cred_path)],
            input=(passphrase + "\n").encode("utf-8"),
            capture_output=True,
        )
        if res.returncode != 0:
            raise ValueError("Hibás jelszó vagy sérült GPG fájl.")

        data = json.loads(res.stdout.decode("utf-8"))
        return data["username"], data["token"]

