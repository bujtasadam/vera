from contextlib import contextmanager
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import tempfile
from typing import Callable

from ..i18n import I18n

class VcsDriver:
    SPEC_PATH = Path(__file__).resolve().parents[2] / "version_control_system" / "git.json"
    ASKPASS_DIR = Path(__file__).resolve().parents[2] / "code_hosting_platform" / "askpass"

    @classmethod
    def load_spec(cls) -> dict:
        if not cls.SPEC_PATH.exists():
            raise FileNotFoundError(f"Missing VCS specification: {cls.SPEC_PATH}")
        return json.loads(cls.SPEC_PATH.read_text(encoding="utf-8"))

    @classmethod
    def _cmd(cls, spec: dict, key: str, **kwargs) -> list[str]:
        binary = spec["binary"]
        template = spec["commands"][key]
        return [binary] + [arg.format(**kwargs) for arg in template]

    @classmethod
    @contextmanager
    def _auth_env(cls, spec: dict, user: str, token: str):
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
            env[spec["askpass_env_var"]] = str(askpass_path)
            env[spec["terminal_prompt_env_var"]] = "0"
            env["GH_USER"] = user
            env["GH_TOKEN"] = token
            yield env
        finally:
            if askpass_path.exists():
                askpass_path.unlink()

    @classmethod
    def sync_metadata(cls, src_dir: Path, dst_dir: Path) -> None:
        spec = cls.load_spec()
        meta_name = spec.get("metadata_dir")
        if not meta_name:
            return
        src_meta = src_dir / meta_name
        dst_meta = dst_dir / meta_name
        if src_meta.exists():
            if dst_meta.exists():
                shutil.rmtree(dst_meta)
            shutil.copytree(src_meta, dst_meta)

    @classmethod
    def push(
        cls,
        work_dir: Path,
        user: str,
        token: str,
        user_email: str,
        remote_url: str,
        commit_msg: str,
        version: str | None,
        i18n: I18n,
        log: Callable[[str], None],
    ) -> None:
        spec = cls.load_spec()
        branch = spec["default_branch"]
        remote = spec["remote_name"]
        meta_dir = work_dir / spec["metadata_dir"]

        if not meta_dir.exists():
            subprocess.run(cls._cmd(spec, "init", branch=branch), cwd=work_dir, check=True)
            subprocess.run(cls._cmd(spec, "config_user", user=user), cwd=work_dir, check=True)
            subprocess.run(cls._cmd(spec, "config_email", email=user_email), cwd=work_dir, check=True)
            subprocess.run(cls._cmd(spec, "remote_add", remote=remote, url=remote_url), cwd=work_dir, check=True)
        else:
            subprocess.run(cls._cmd(spec, "remote_set_url", remote=remote, url=remote_url), cwd=work_dir, check=True)

        subprocess.run(cls._cmd(spec, "stage_all"), cwd=work_dir, check=True)
        status = subprocess.run(cls._cmd(spec, "status_porcelain"), cwd=work_dir, capture_output=True, text=True)

        if status.stdout.strip():
            subprocess.run(cls._cmd(spec, "commit", message=commit_msg), cwd=work_dir, check=True)
            log(i18n.t("gh_commit_done"))
        else:
            log(i18n.t("gh_no_changes"))

        with cls._auth_env(spec, user, token) as env:
            subprocess.run(cls._cmd(spec, "fetch", remote=remote, branch=branch), cwd=work_dir, env=env, capture_output=True, text=True)

            remote_ref = subprocess.run(cls._cmd(spec, "verify_remote_ref", remote=remote, branch=branch), cwd=work_dir, capture_output=True, text=True)
            if remote_ref.returncode == 0:
                merge_base = subprocess.run(cls._cmd(spec, "merge_base", remote=remote, branch=branch), cwd=work_dir, capture_output=True, text=True)
                if merge_base.returncode != 0:
                    subprocess.run(cls._cmd(spec, "reset_soft", remote=remote, branch=branch), cwd=work_dir, check=True)
                    subprocess.run(cls._cmd(spec, "commit_allow_empty", message=commit_msg), cwd=work_dir, check=True)
                else:
                    behind = subprocess.run(cls._cmd(spec, "rev_list_behind", remote=remote, branch=branch), cwd=work_dir, capture_output=True, text=True)
                    if behind.returncode == 0 and int(behind.stdout.strip() or "0") > 0:
                        raise RuntimeError(i18n.t("gh_remote_ahead"))

            push_res = subprocess.run(
                cls._cmd(spec, "push", remote=remote, branch=branch),
                cwd=work_dir,
                env=env,
                capture_output=True,
                text=True,
            )
            if push_res.returncode != 0:
                raise RuntimeError(i18n.t("gh_push_err", err=push_res.stderr))

            if version:
                head_sha = subprocess.run(cls._cmd(spec, "rev_parse_head"), cwd=work_dir, capture_output=True, text=True, check=True).stdout.strip()
                tag_sha = subprocess.run(cls._cmd(spec, "rev_parse_tag", tag=version), cwd=work_dir, capture_output=True, text=True)
                if tag_sha.returncode == 0 and tag_sha.stdout.strip() != head_sha:
                    raise RuntimeError(i18n.t("gh_tag_exists", tag=version))
                if tag_sha.returncode != 0:
                    subprocess.run(cls._cmd(spec, "tag_create", tag=version), cwd=work_dir, check=True)
                    tag_push = subprocess.run(cls._cmd(spec, "tag_push", remote=remote, tag=version), cwd=work_dir, env=env, capture_output=True, text=True)
                    if tag_push.returncode != 0:
                        raise RuntimeError(i18n.t("gh_push_err", err=tag_push.stderr))

            log(i18n.t("gh_push_ok", url=remote_url))

    @classmethod
    def pull(
        cls,
        work_dir: Path,
        user: str,
        token: str,
        remote_url: str,
        i18n: I18n,
        log: Callable[[str], None],
    ) -> None:
        spec = cls.load_spec()
        branch = spec["default_branch"]
        remote = spec["remote_name"]
        meta_dir = work_dir / spec["metadata_dir"]

        if not meta_dir.exists():
            raise RuntimeError(i18n.t("gh_no_git"))

        subprocess.run(cls._cmd(spec, "remote_set_url", remote=remote, url=remote_url), cwd=work_dir, check=True)

        with cls._auth_env(spec, user, token) as env:
            pull_res = subprocess.run(
                cls._cmd(spec, "pull_rebase", remote=remote, branch=branch),
                cwd=work_dir,
                env=env,
                capture_output=True,
                text=True,
            )
            if pull_res.returncode != 0:
                raise RuntimeError(i18n.t("gh_pull_err", err=pull_res.stderr))
            log(i18n.t("gh_pull_ok", url=remote_url))

