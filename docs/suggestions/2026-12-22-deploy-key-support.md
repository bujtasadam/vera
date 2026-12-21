# Deploy key support for VERA (legacy preserved)

Prepared 2026-12-21 evening for review 2026-12-22.

Goal: manage little house Python apps with VERA via SSH deploy keys, legacy GPG mode unchanged.

Proposal: optional auth_mode (legacy default or deploy-key) and deploy_key_path config; GIT_SSH_COMMAND with key file; keys in closed files; pre-push checks in both modes.

Pilot: config schema, git driver, UI selector, CLI flags, hu/en locales, test with approval.
