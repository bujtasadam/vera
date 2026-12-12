from contextlib import contextmanager
import os
from pathlib import Path
import shutil
import stat
import subprocess
import tempfile
from typing import Callable

from .code_hosting_platform_code.github_sync import GitHubPlatformDriver
from .i18n import I18n


class ChpcSync:
    ASKPASS_DIR = Path(__file__).resolve().parent.parent / "code_hosting_platform" / "askpass"

    DRIVERS = {
        "github": GitHubPlatformDriver,
    }

    @classmethod
    def _get_driver(cls, vendor: str = "github"):
        driver = cls.DRIVERS.get(vendor.lower())
        if not driver:
            raise ValueError(f"Unsupported code hosting platform: {vendor}")
        return driver

    @classmethod
    @contextmanager
    def _askpass_env(cls, gh_user: str, gh_token: str):
        is_windows = os.name == "nt"
        suffix = ".bat" if is_windows else ".sh"
        template_path = cls.ASKPASS_DIR / f"askpass{suffix}"

        if not template_path.exists():
            raise FileNotFoundError(f"Missing askpass template: {template_path}")

        with tempfile.NamedTemporaryFile("w", delete=False, suffix=suffix, encoding="utf-8") as tmp:
            askpass_path = Path(tmp.name)

        shutil.copyfile(template_path, askpass_path)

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

    @classmethod
    def ensure_repo(
        cls,
        gh_user: str,
        gh_token: str,
        repo_name: str,
        i18n: I18n,
        log: Callable[[str], None],
        private: bool = False,
        vendor: str = "github",
    ) -> None:
        driver = cls._get_driver(vendor)
        driver.ensure_repo(gh_user, gh_token, repo_name, i18n, log, private=private)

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
        vendor: str = "github",
    ) -> None:
        driver = cls._get_driver(vendor)
        remote_url = driver.remote_url(gh_user, repo_name)

        if not (work_dir / ".git").exists():
            subprocess.run(["git", "init", "-b", "main"], cwd=work_dir, check=True)
            subprocess.run(["git", "config", "user.name", gh_user], cwd=work_dir, check=True)
            subprocess.run(["git", "config", "user.email", driver.user_email(gh_user)], cwd=work_dir, check=True)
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
            subprocess.run(["git", "fetch", "origin", "main", "--tags"], cwd=work_dir, env=env, capture_output=True, text=True)

            remote_ref = subprocess.run(["git", "rev-parse", "--verify", "origin/main"], cwd=work_dir, capture_output=True, text=True)
            if remote_ref.returncode == 0:
                merge_base = subprocess.run(["git", "merge-base", "HEAD", "origin/main"], cwd=work_dir, capture_output=True, text=True)
                if merge_base.returncode != 0:
                    subprocess.run(["git", "reset", "--soft", "origin/main"], cwd=work_dir, check=True)
                    subprocess.run(["git", "commit", "--allow-empty", "-m", commit_msg], cwd=work_dir, check=True)
                else:
                    behind = subprocess.run(["git", "rev-list", "--count", "HEAD..origin/main"], cwd=work_dir, capture_output=True, text=True)
                    if behind.returncode == 0 and int(behind.stdout.strip() or "0") > 0:
                        raise RuntimeError(i18n.t("gh_remote_ahead"))

            push_res = subprocess.run(
                ["git", "push", "-u", "--force-with-lease", "origin", "main"],
                cwd=work_dir,
                env=env,
                capture_output=True,
                text=True,
            )
            if push_res.returncode != 0:
                raise RuntimeError(i18n.t("gh_push_err", err=push_res.stderr))

            if version:
                head_sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=work_dir, capture_output=True, text=True, check=True).stdout.strip()
                tag_sha = subprocess.run(["git", "rev-parse", f"{version}^{{commit}}"], cwd=work_dir, capture_output=True, text=True)
                if tag_sha.returncode == 0 and tag_sha.stdout.strip() != head_sha:
                    raise RuntimeError(i18n.t("gh_tag_exists", tag=version))
                if tag_sha.returncode != 0:
                    subprocess.run(["git", "tag", version], cwd=work_dir, check=True)
                    tag_push = subprocess.run(["git", "push", "origin", version], cwd=work_dir, env=env, capture_output=True, text=True)
                    if tag_push.returncode != 0:
                        raise RuntimeError(i18n.t("gh_push_err", err=tag_push.stderr))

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
        vendor: str = "github",
    ) -> None:
        if not (work_dir / ".git").exists():
            raise RuntimeError(i18n.t("gh_no_git"))

        driver = cls._get_driver(vendor)
        remote_url = driver.remote_url(gh_user, repo_name)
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


GitHubSync = ChpcSync

