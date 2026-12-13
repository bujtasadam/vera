import json
from pathlib import Path
from typing import Callable
import urllib.error
import urllib.request

from ..error_viewer import ErrorViewer
from ..i18n import I18n

class PlatformDriver:
    SPEC_PATH = Path(__file__).resolve().parents[2] / "code_hosting_platform" / "github.json"

    @classmethod
    def load_spec(cls) -> dict:
        if not cls.SPEC_PATH.exists():
            raise FileNotFoundError(f"Missing platform specification: {cls.SPEC_PATH}")
        return json.loads(cls.SPEC_PATH.read_text(encoding="utf-8"))

    @classmethod
    def remote_url(cls, gh_user: str, repo_name: str) -> str:
        spec = cls.load_spec()
        return spec["remote_url_template"].format(user=gh_user, repo=repo_name)

    @classmethod
    def user_email(cls, gh_user: str) -> str:
        spec = cls.load_spec()
        return spec["noreply_email_template"].format(user=gh_user)

    @staticmethod
    def _handle_http_error(e: urllib.error.HTTPError, i18n: I18n) -> str:
        body = e.read().decode(errors="ignore")
        if ErrorViewer.open_if_html(body):
            return i18n.t("gh_html_err", code=e.code)
        return i18n.t("gh_api_err", code=e.code, body=body)

    @classmethod
    def ensure_repo(
        cls,
        gh_user: str,
        gh_token: str,
        repo_name: str,
        i18n: I18n,
        log: Callable[[str], None],
        private: bool = False,
    ) -> None:
        spec = cls.load_spec()
        api_base = spec["api_base"].rstrip("/")
        repo_url = f"{api_base}{spec['repo_check_endpoint'].format(user=gh_user, repo=repo_name)}"

        headers = dict(spec.get("headers", {}))
        headers["Authorization"] = spec["auth_header_template"].format(token=gh_token)

        req = urllib.request.Request(repo_url, headers=headers)
        try:
            with urllib.request.urlopen(req) as resp:
                if resp.status == 200:
                    log(i18n.t("gh_repo_exists", owner=gh_user, repo=repo_name))
                    return
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise RuntimeError(cls._handle_http_error(e, i18n))

        log(i18n.t("gh_repo_creating", owner=gh_user, repo=repo_name))
        p_cfg = spec["create_payload"]
        payload = {
            p_cfg["name_key"]: repo_name,
            p_cfg["private_key"]: private,
            p_cfg["description_key"]: p_cfg["description_template"].format(user=gh_user, repo=repo_name),
        }

        create_headers = {**headers, "Content-Type": "application/json"}
        create_ep = spec["repo_create_endpoint"].format(user=gh_user, repo=repo_name)
        create_req = urllib.request.Request(
            f"{api_base}{create_ep}",
            data=json.dumps(payload).encode("utf-8"),
            headers=create_headers,
            method="POST",
        )
        try:
            with urllib.request.urlopen(create_req) as resp:
                if resp.status in (200, 201):
                    log(i18n.t("gh_repo_created", owner=gh_user, repo=repo_name))
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="ignore")
            if e.code == spec.get("already_exists_status", 422) and spec.get("already_exists_substring", "already exists") in body:
                log(i18n.t("gh_repo_exists_cont", owner=gh_user, repo=repo_name))
            else:
                if ErrorViewer.open_if_html(body):
                    raise RuntimeError(i18n.t("gh_html_err", code=e.code))
                raise RuntimeError(i18n.t("gh_api_err", code=e.code, body=body))

    @classmethod
    def list_contributors(cls, username: str, token: str, repo_name: str) -> list[str]:
        spec = cls.load_spec()
        ep_template = spec.get("contributors_endpoint")
        if not ep_template:
            return [username]
        api_base = spec["api_base"].rstrip("/")
        url = f"{api_base}{ep_template.format(user=username, repo=repo_name)}"
        headers = dict(spec.get("headers", {}))
        headers["Authorization"] = spec["auth_header_template"].format(token=token)
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req) as resp:
                if resp.status != 200:
                    return [username]
                items = json.loads(resp.read().decode("utf-8"))
        except Exception:
            return [username]

        names = [
            item["login"]
            for item in items
            if isinstance(item, dict) and item.get("login")
        ]
        return names or [username]
