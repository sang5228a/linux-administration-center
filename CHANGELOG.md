# Changelog

All notable changes to this project are documented here. Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/);
versions follow [Semantic Versioning](https://semver.org/). Dates are in KST (UTC+9).

## [Unreleased]

### Added
- `LICENSE` (Apache-2.0, the same as upstream), `NOTICE` (upstream text plus this fork's modifications) and
  `THIRD_PARTY_NOTICES.md` listing the bundled xterm.js (MIT) and the JetBrains Mono and
  Pretendard fonts (SIL OFL 1.1, full license texts in `lac/static/vendor/fonts/`).
- `pyproject.toml` with project metadata, the `lac` console script and the same pinned dependencies as
  `requirements.txt`. `install.sh` still installs from `requirements.txt`.
- `./install.sh --service`: renders `deploy/lac.service.in` with the real project path into a systemd
  **user** unit (`~/.config/systemd/user/lac.service`); it never creates a root/system unit.
- `update.sh`: refuses on local changes, backs up the data dir and config (owner-only tar.gz in `~/lac-backups`),
  `git pull --ff-only`, re-runs `install.sh`, reports an outdated root helper, restarts the user service if active.
- `uninstall.sh` (keeps data unless `--purge-data`, which requires typing `delete`) and
  `scripts/uninstall-privileged.sh` (removes exactly what `setup-privileged.sh` installed; apt packages are kept).
- `SECURITY.md` and `PERMISSIONS.md`.
- `scripts/compose_readme_shots.py`: composes the README hero, themes and workflow images from plain LAC
  screenshots (dev-only, needs Pillow; not in `requirements.txt`).
- `scripts/screenshots_extra.py`: captures the command palette and the web terminal, which `screenshots.py` does not cover.
- `scripts/e2e_ui.py`: `LAC_E2E_DIR=/path` uses that new or empty folder as the fixture and leaves it in place.

### Changed
- License aligned with upstream: the `LICENSE` first added in this fork on 2026-12-09 was MIT; it was replaced with
  Apache-2.0 on 2026-12-14, together with `NOTICE`, `THIRD_PARTY_NOTICES.md` and the `pyproject.toml` metadata.
- Repository URLs in `README.md`, `SECURITY.md`, `pyproject.toml` and `deploy/lac.service.in` point at this fork.
- `docs/screenshots/`: 18 images replaced with captures from the fresh test VM (host `lac-test`); `palette.webp` and
  `terminal.webp` are still from the earlier dev VM.
- `README.md`: fork notice, verification status, install/operations summary and a list of this fork's changes.
- `docs/DESIGN.md`: colors, fonts, sizes and component rules now match `lac/static/css/app.css`.
- `TROUBLESHOOTING.md`: describes how `install.sh` creates the venv today.
- `PROJECT_STATUS.md`: the installed helper is current again.
- `CLAUDE.md`, `TROUBLESHOOTING.md`: describe the management interface generically instead of naming `ens32`.
- `.gitignore`: `backups/` and Python packaging artifacts.
- Firewall page: the rule form's interface field placeholder is now `enp0s3 (optional)` instead of `ens32`.
- `VERIFICATION.md`, `PROJECT_STATUS.md`: record the fresh-VM verification (2026-12-09).

### Verified (fresh Ubuntu 22.04 VM, 2026-12-09)
- Clean install, `pytest` 51 passed, `verify_unprivileged.py` 22/22, `verify_privileged.py` 42/42 including
  firewall rule add/delete (previously pending after the delete-by-spec fix) and network auto-rollback.
- `install.sh --service`; `uninstall.sh` (default, `--purge-privileged`).
- `update.sh`: backup created (mode 0600), new commit applied, user service active afterwards.
- `uninstall.sh --purge-data`: deletion works.

### Not yet verified
- Firewall auto-rollback, killing another user's process, package install/remove, web terminal (not run on the fresh VM).
- `update.sh`: that the admin login still works after the update.
- `uninstall.sh --purge-data`: the cancel path of the `delete` confirmation prompt.

## [0.1.0] - 2026-12-07

### Added
- First public release for Ubuntu 22.04 Desktop: web GUI (FastAPI + vanilla JS) and Textual TUI sharing one
  action registry and runner.
- 18 areas: dashboard, users, groups, files and permissions, network (nmcli), firewall (UFW, nftables),
  processes and ports, services, logs, packages, scheduler (cron), storage (loop, mkfs, mount), encryption
  (GPG, LUKS), compression (incl. AES ZIP and encrypted 7z), backup, integrity, command guide, audit.
- Web terminal (PTY over WebSocket, re-authentication), auto-rollback for network/firewall changes.
- Root-owned helper behind a single sudo rule; every action shows planned and executed commands, output,
  exit code and verification results. Korean/English, light/dark themes.
