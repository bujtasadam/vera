from pathlib import Path
from typing import Callable

from .code_hosting_platform_code.github_sync import GitHubPlatformDriver
from .i18n import I18n
from .version_control_system_code.git_driver import GitVcsDriver


class ChpcSync:
    PLATFORMS_DIR = Path(__file__).resolve().parent.parent / "code_hosting_platform"
    VCS_DIR = Path(__file__).resolve().parent.parent / "version_control_system"

    PLATFORM_DRIVERS = {
        "github": GitHubPlatformDriver,
    }

    VCS_DRIVERS = {
        "git": GitVcsDriver,
    }

    @classmethod
    def _get_platform(cls, vendor: str = "github"):
        driver = cls.PLATFORM_DRIVERS.get(vendor.lower())
        if not driver:
            raise ValueError(f"Unsupported code hosting platform: {vendor}")
        return driver

    @classmethod
    def _get_vcs(cls, vcs: str = "git"):
        driver = cls.VCS_DRIVERS.get(vcs.lower())
        if not driver:
            raise ValueError(f"Unsupported version control system: {vcs}")
        return driver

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
        platform = cls._get_platform(vendor)
        platform.ensure_repo(gh_user, gh_token, repo_name, i18n, log, private=private)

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
        vcs: str = "git",
    ) -> None:
        platform = cls._get_platform(vendor)
        vcs_driver = cls._get_vcs(vcs)
        vcs_driver.push(
            work_dir=work_dir,
            user=gh_user,
            token=gh_token,
            user_email=platform.user_email(gh_user),
            remote_url=platform.remote_url(gh_user, repo_name),
            commit_msg=commit_msg,
            version=version,
            i18n=i18n,
            log=log,
        )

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
        vcs: str = "git",
    ) -> None:
        platform = cls._get_platform(vendor)
        vcs_driver = cls._get_vcs(vcs)
        vcs_driver.pull(
            work_dir=work_dir,
            user=gh_user,
            token=gh_token,
            remote_url=platform.remote_url(gh_user, repo_name),
            i18n=i18n,
            log=log,
        )


GitHubSync = ChpcSync

