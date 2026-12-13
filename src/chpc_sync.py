import importlib
from pathlib import Path
from typing import Callable

from .i18n import I18n

class ChpcSync:
    PLATFORMS_DIR = Path(__file__).resolve().parent.parent / "code_hosting_platform"
    VCS_DIR = Path(__file__).resolve().parent.parent / "version_control_system"

    PLATFORM_PKG = "src.code_hosting_platform_code"
    PLATFORM_MODULE_SUFFIX = "_sync"
    PLATFORM_CLASS = "PlatformDriver"

    VCS_PKG = "src.version_control_system_code"
    VCS_MODULE_SUFFIX = "_driver"
    VCS_CLASS = "VcsDriver"

    @staticmethod
    def _resolve_spec_name(spec_dir: Path, requested: str | None, i18n: I18n) -> str:
        if requested:
            name = requested.strip().lower()
            if not (spec_dir / f"{name}.json").exists():
                raise FileNotFoundError(i18n.t("chpc_spec_missing", name=name, dir=spec_dir))
            return name

        specs = sorted(p.stem.lower() for p in spec_dir.glob("*.json"))
        if not specs:
            raise FileNotFoundError(i18n.t("chpc_no_specs", dir=spec_dir))
        return specs[0]

    @classmethod
    def _load_driver(
        cls,
        spec_dir: Path,
        pkg_name: str,
        module_suffix: str,
        class_name: str,
        requested: str | None,
        i18n: I18n,
    ):
        name = cls._resolve_spec_name(spec_dir, requested, i18n)
        module_path = f"{pkg_name}.{name}{module_suffix}"
        try:
            mod = importlib.import_module(module_path)
        except ModuleNotFoundError as exc:
            raise ImportError(i18n.t("chpc_missing_driver", module=module_path)) from exc

        driver = getattr(mod, class_name, None)
        if driver is None:
            raise AttributeError(i18n.t("chpc_no_driver_cls", module=module_path, cls=class_name))
        return driver

    @classmethod
    def _get_platform(cls, vendor: str | None, i18n: I18n):
        return cls._load_driver(
            cls.PLATFORMS_DIR,
            cls.PLATFORM_PKG,
            cls.PLATFORM_MODULE_SUFFIX,
            cls.PLATFORM_CLASS,
            vendor,
            i18n,
        )

    @classmethod
    def _get_vcs(cls, vcs: str | None, i18n: I18n):
        return cls._load_driver(
            cls.VCS_DIR,
            cls.VCS_PKG,
            cls.VCS_MODULE_SUFFIX,
            cls.VCS_CLASS,
            vcs,
            i18n,
        )

    @classmethod
    def ensure_repo(
        cls,
        username: str,
        token: str,
        repo_name: str,
        i18n: I18n,
        log: Callable[[str], None],
        private: bool = False,
        vendor: str | None = None,
    ) -> None:
        platform = cls._get_platform(vendor, i18n)
        platform.ensure_repo(username, token, repo_name, i18n, log, private=private)

    @classmethod
    def push(
        cls,
        work_dir: Path,
        username: str,
        token: str,
        repo_name: str,
        commit_msg: str,
        version: str | None,
        i18n: I18n,
        log: Callable[[str], None],
        vendor: str | None = None,
        vcs: str | None = None,
    ) -> None:
        platform = cls._get_platform(vendor, i18n)
        vcs_driver = cls._get_vcs(vcs, i18n)
        vcs_driver.push(
            work_dir=work_dir,
            user=username,
            token=token,
            user_email=platform.user_email(username),
            remote_url=platform.remote_url(username, repo_name),
            commit_msg=commit_msg,
            version=version,
            i18n=i18n,
            log=log,
        )

    @classmethod
    def pull(
        cls,
        work_dir: Path,
        username: str,
        token: str,
        repo_name: str,
        i18n: I18n,
        log: Callable[[str], None],
        vendor: str | None = None,
        vcs: str | None = None,
    ) -> None:
        platform = cls._get_platform(vendor, i18n)
        vcs_driver = cls._get_vcs(vcs, i18n)
        vcs_driver.pull(
            work_dir=work_dir,
            user=username,
            token=token,
            remote_url=platform.remote_url(username, repo_name),
            i18n=i18n,
            log=log,
        )

    @classmethod
    def sync_metadata(cls, src_dir: Path, dst_dir: Path, i18n: I18n, vcs: str | None = None) -> None:
        vcs_driver = cls._get_vcs(vcs, i18n)
        vcs_driver.sync_metadata(src_dir, dst_dir)

    @classmethod
    def list_contributors(
        cls,
        username: str,
        token: str,
        repo_name: str,
        i18n: I18n,
        vendor: str | None = None,
    ) -> list[str]:
        platform = cls._get_platform(vendor, i18n)
        fn = getattr(platform, "list_contributors", None)
        if callable(fn):
            return fn(username, token, repo_name)
        return [username]

