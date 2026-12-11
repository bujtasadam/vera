from contextlib import contextmanager
import json
import os
from pathlib import Path
import stat
import subprocess
import tempfile
from typing import Callable
import urllib.error
import urllib.request

from .error_viewer import ErrorViewer
from .i18n import I18n

class GitHubSync:
    @staticmethod
    @contextmanager
    def _askpass_env(gh_user: str, gh_token: str):
        is_windows = os.name == "nt"
        suffix = ".bat" if is_windows else ".sh"

        with tempfile.NamedTemporaryFile("w", delete=False, suffix=suffix, encoding="utf-8") as askpass:
            if is_windows:
                askpass.write(
                    '@echo off\r\n'
                    'echo %~1 | findstr /I "Username" >nul\r\n'
                    'if %errorlevel%==0 (\r\n'
                    '  echo %GH_USER%\r\n'
                    ') else (\r\n'
                    '  echo %GH_TOKEN%\r\n'
                    ')\r\n'
                )
            else:
                askpass.write(
                    '#!/bin/sh\n'
                    'case "$1" in\n'
                    '  *Username*) echo "$GH_USER" ;;\n'
                    '  *) echo "$GH_TOKEN" ;;\n'
                    'esac\n'
                )
            askpass_path = Path(askpass.name)

        try:
            if not is_windows:
                askpass_path.chmod(stat.S_IRWXU)
            env = os.environ.copy()
            env["GIT_ASKPASS"] = str(askpass_path)
            env["GIT_TERMINAL_PROMPT"] = "0"
            env["GH_USER"] = gh_user
            env["GH_TOKEN"] = gh_token
            yield env
        finally:
            if askpass_path.exists():
                askpass_path.unlink()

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
    ) -> None:
        api_host = "api." + "github.com"
        api_base = "https://" + api_host
        repo_url = f"{api_base}/repos/{gh_user}/{repo_name}"

        req = urllib.request.Request(
            repo_url,
            headers={
                "Authorization": f"Bearer {gh_token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "VERA-Release-Automator",
            },
        )
        try:
            with urllib.request.urlopen(req) as resp:
                if resp.status == 200:
                    log(i18n.t("gh_repo_exists", owner=gh_user, repo=repo_name))
                    return
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise RuntimeError(cls._handle_http_error(e, i18n))

        log(i18n.t("gh_repo_creating", owner=gh_user, repo=repo_name))
        create_req = urllib.request.Request(
            f"{api_base}/user/repos",
            data=json.dumps({
                "name": repo_name,
                "private": False,
                "description": f"{repo_name} - Automated release via VERA",
            }).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {gh_token}",
                "Accept": "application/vnd.github+json",
                "Content-Type": "application/json",
                "User-Agent": "VERA-Release-Automator",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(create_req) as resp:
                if resp.status in (200, 201):
                    log(i18n.t("gh_repo_created", owner=gh_user, repo=repo_name))
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="ignore")
            if e.code == 422 and "already exists" in body:
                log(i18n.t("gh_repo_exists_cont", owner=gh_user, repo=repo_name))
            else:
                if ErrorViewer.open_if_html(body):
                    raise RuntimeError(i18n.t("gh_html_err", code=e.code))
                raise RuntimeError(i18n.t("gh_api_err", code=e.code, body=body))

    @classmethod
    def push(
        cls,
        work_dir: Path,
        gh_user: str,
        gh_token: str,
        repo_name: str,
        commit_msg: str,
        version: str | None,
        i18n: I18n,
        log: Callable[[str], None],
    ) -> None:
        web_host = "github.com"
        remote_url = "https://" + f"{web_host}/{gh_user}/{repo_name}.git"

        if not (work_dir / ".git").exists():
            subprocess.run(["git", "init", "-b", "main"], cwd=work_dir, check=True)
            subprocess.run(["git", "config", "user.name", gh_user], cwd=work_dir, check=True)
            subprocess.run(
                ["git", "config", "user.email", f"{gh_user}@users.noreply.{web_host}"],
                cwd=work_dir,
                check=True,
            )
            subprocess.run(["git", "remote", "add", "origin", remote_url], cwd=work_dir, check=True)
        else:
            subprocess.run(["git", "remote", "set-url", "origin", remote_url], cwd=work_dir, check=True)

        subprocess.run(["git", "add", "."], cwd=work_dir, check=True)
        status = subprocess.run(["git", "status", "--porcelain"], cwd=work_dir, capture_output=True, text=True)

        if status.stdout.strip():
            subprocess.run(["git", "commit", "-m", commit_msg], cwd=work_dir, check=True)
            log(i18n.t("gh_commit_done"))
        else:
            log(i18n.t("gh_no_changes"))

        with cls._askpass_env(gh_user, gh_token) as env:
            subprocess.run(
                ["git", "fetch", "origin"],
                cwd=work_dir,
                env=env,
                capture_output=True,
                text=True,
            )
            if version:
                subprocess.run(["git", "tag", "-f", version], cwd=work_dir, check=True)

            push_res = subprocess.run(
                ["git", "push", "-u", "--force", "origin", "main", "--tags"],
                cwd=work_dir,
                env=env,
                capture_output=True,
                text=True,
            )
            if push_res.returncode != 0:
                raise RuntimeError(i18n.t("gh_push_err", err=push_res.stderr))
            log(i18n.t("gh_push_ok", url=remote_url))

    @classmethod
    def pull(
        cls,
        work_dir: Path,
        gh_user: str,
        gh_token: str,
        repo_name: str,
        i18n: I18n,
        log: Callable[[str], None],
    ) -> None:
        if not (work_dir / ".git").exists():
            raise RuntimeError(i18n.t("gh_no_git"))

        web_host = "github.com"
        remote_url = "https://" + f"{web_host}/{gh_user}/{repo_name}.git"
        subprocess.run(["git", "remote", "set-url", "origin", remote_url], cwd=work_dir, check=True)

        with cls._askpass_env(gh_user, gh_token) as env:
            pull_res = subprocess.run(
                ["git", "pull", "--rebase", "origin", "main"],
                cwd=work_dir,
                env=env,
                capture_output=True,
                text=True,
            )
            if pull_res.returncode != 0:
                raise RuntimeError(i18n.t("gh_pull_err", err=pull_res.stderr))
            log(i18n.t("gh_pull_ok", url=remote_url))

