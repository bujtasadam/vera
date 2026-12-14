# Architecture Overview

VERA follows a **data-driven, zero-dependency** design: Python modules act as generic processors, while commands, endpoints, schemas, themes, and rules reside in external declarative files.

## Module & Data Separation

```mermaid
flowchart TD
    Entry["main.py (GUI / Headless CLI)"] --> Workflow["ReleaseWorkflow"]
    Entry --> I18n["I18n (LocaleEngine)"]
    Entry --> Cfg["ConfigManager"]

    Cfg -.-> CfgSchema["config_schema/default.json"]
    I18n -.-> Locales["locales/global.json & locales/<lang>/*.json"]

    Workflow --> DocClean["ChangelogProcessor & ReadmeProcessor"]
    Workflow --> Snap["Snapshotter & TreeGenerator"]
    Workflow --> Comm["CommunityStandards"]
    Workflow --> Llms["LlmsGenerator"]
    Workflow --> Sync["ChpcSync (importlib)"]

    DocClean -.-> DocSpec["doc_clean/*.json"]
    Snap -.-> SnapSpec["snapshotter/*.json & .veraignore"]
    Comm -.-> CommSpec["community_standards/*"]
    Sync --> Plat["PlatformDriver (code_hosting_platform/*.json)"]
    Sync --> Vcs["VcsDriver (version_control_system/*.json)"]
```

## Release (`Push`) Execution Pipeline

```mermaid
sequenceDiagram
    participant U as User / AI Agent
    participant W as ReleaseWorkflow
    participant D as Doc & Snapshot Engines
    participant S as ChpcSync (Platform + VCS)
    participant R as Remote Repository

    U->>W: Trigger Push (credentials + optional version/notes)
    W->>D: Extract legacy README history & merge CHANGELOG.md
    W->>D: Create/update vX-Y-Z snapshot (excluding secrets)
    W->>D: Copy snapshot to isolated temp staging directory
    W->>D: Apply missing community standards & inject placeholders
    W->>D: Generate fresh llms.txt map
    W->>S: Ensure remote repository exists
    S->>R: Check remote ahead & push with --force-with-lease + tag
    W->>D: Sync VCS metadata back to local vX-Y-Z snapshot
```

## Design Principles

- **Convention Over Hardcoding:** `ChpcSync` discovers platform and VCS drivers at runtime using `importlib` (`src.code_hosting_platform_code.<vendor>_sync` and `src.version_control_system_code.<vcs>_driver`).
- **Staging Isolation:** Placeholders (`<USER>`, `<REPO>`, `<PROJECT_STRUCTURE>`) and community templates are injected only inside temporary staging copies so local source templates remain untouched.
- **Safety First:** Double-entry confirmation for new tokens/passphrases, sandboxed Tcl theme validation, secret pattern filtering, and remote-ahead checks prevent accidental data loss.

