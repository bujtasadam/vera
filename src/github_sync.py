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

class GitHubSync:
    @staticmethod
    @contextmanager
    def _askpass_env(gh_user: str, gh_token: str):
        with tempfile.NamedTemporaryFile("w", delete=False, suffix=".sh") as askpass:
            askpass.write(
                '#!/bin/sh\n'
                'case "$1" in\n'
                '  *Username*) echo "$GH_USER" ;;\n'
                '  *) echo "$GH_TOKEN" ;;\n'
                'esac\n'
            )
            askpass_path = Path(askpass.name)

        try:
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
    def _handle_http_error(e: urllib.error.HTTPError) -> str:
        body = e.read().decode(errors="ignore")
        if ErrorViewer.open_if_html(body):
            return f"GitHub HTML hibaoldal ({e.code}) — megnyitva a böngészőben!"
        return f"GitHub API hiba ({e.code}): {body}"

    @classmethod
    def ensure_repo(
        cls,
        gh_user: str,
        gh_token: str,
        repo_name: str,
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
                    log(f"[=] A GitHub repó már létezik: {gh_user}/{repo_name}")
                    return
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise RuntimeError(cls._handle_http_error(e))

        log(f"[*] Repó létrehozása GitHubon: {gh_user}/{repo_name}...")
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
                    log(f"[+] GitHub repó sikeresen létrehozva: {gh_user}/{repo_name}")
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="ignore")
            if e.code == 422 and "already exists" in body:
                log(f"[=] A GitHub repó már létezik, folytatás: {gh_user}/{repo_name}")
            else:
                if ErrorViewer.open_if_html(body):
                    raise RuntimeError(f"GitHub HTML hibaoldal ({e.code}) — megnyitva a böngészőben!")
                raise RuntimeError(f"GitHub API hiba ({e.code}): {body}")

    @classmethod
    def push(
        cls,
        work_dir: Path,
        gh_user: str,
        gh_token: str,
        repo_name: str,
        commit_msg: str,
        version: str | None,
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
            log("[+] Git commit elkészült a README.md changelog alapján.")
        else:
            log("[=] Nincs új módosítás a commitoláshoz.")

        with cls._askpass_env(gh_user, gh_token) as env:
            if version:
                subprocess.run(["git", "tag", "-f", version], cwd=work_dir, check=True)

            push_res = subprocess.run(
                ["git", "push", "-u", "origin", "main", "--tags"],
                cwd=work_dir,
                env=env,
                capture_output=True,
                text=True,
            )
            if push_res.returncode != 0:
                raise RuntimeError(f"Git push hiba:\n{push_res.stderr}")
            log(f"[+] Sikeres feltöltés a GitHubra! ({remote_url})")

    @classmethod
    def pull(
        cls,
        work_dir: Path,
        gh_user: str,
        gh_token: str,
        repo_name: str,
        log: Callable[[str], None],
    ) -> None:
        if not (work_dir / ".git").exists():
            raise RuntimeError("A mappában még nincs inicializált .git repó.")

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
                raise RuntimeError(f"Git pull hiba:\n{pull_res.stderr}")
            log(f"[+] Sikeres szinkronizálás (git pull) innen: {remote_url}")

