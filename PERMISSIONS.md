# Permissions

What LAC installs, which privileges it uses and how to take them back. LAC runs as a normal user; root is
used only through the helper described below, and only if you install it.

## 1. Files and directories

### Installed by the normal user (`./install.sh`)
| Path | Owner | Mode | Purpose |
|---|---|---|---|
| `<project>/.venv/` | user | default (umask) | Python virtual environment |
| `~/.local/share/lac/` (or `LAC_DATA_DIR`) | user | `0700` | data directory |
| `~/.local/share/lac/lac.db` | user | `0600` | admin scrypt hash, sessions, audit log |
| `~/.local/share/lac/state/` | user | `0700` | rollback state |
| `~/.config/lac/config.json` (or `LAC_CONFIG`) | user | user-managed, optional | settings (port, data dir, …) |
| `~/.config/systemd/user/lac.service` | user | `0644` | only with `./install.sh --service`; systemd **user** unit |
| `~/lac-backups/lac-*.tar.gz` | user | `0600` (dir `0700`) | written by `update.sh` before updating |

### Installed by root (`sudo bash scripts/setup-privileged.sh`, optional)
| Path | Owner | Mode | Purpose |
|---|---|---|---|
| `/usr/local/libexec/lac/lac-helper` | root:root | `0755` | helper entry point (the only file sudo allows) |
| `/usr/local/lib/lac/lac/` | root:root | `0644` files, `0755` dirs | root-owned copy of `lac/core` used by the helper (the user-owned project is never executed as root) |
| `/etc/lac/helper.json` | root:root | `0644` | `{"app_user": "<account>"}`: the only account the helper serves |
| `/etc/sudoers.d/lac-helper` | root:root | `0440` | the sudo rule below (checked with `visudo -cf` before install) |
| `/etc/systemd/system/lac-test-sleep.service` | root:root | default | harmless test unit (`/bin/sleep` as `nobody`, disabled) for service tests |

The same script also runs `apt-get install git p7zip-full cryptsetup python3-venv file`.

## 2. The sudo rule
```
<app_user> ALL=(root) NOPASSWD: /usr/local/libexec/lac/lac-helper ""
```
- Exactly one command, and `""` means **no command-line arguments** are allowed; the request is sent as JSON on stdin.
- No `NOPASSWD: ALL`, no polkit rules, and no user-owned file is ever referenced from sudoers.
- Check it with `sudo -l` (as the LAC account).

The helper then:
1. refuses callers whose `SUDO_USER` is not `app_user` from `/etc/lac/helper.json`;
2. accepts only actions marked `helper=True` in the registry (list below);
3. re-validates every argument and re-evaluates the guards itself; a deny is final;
4. logs `caller=… action=… args=…` (secrets masked) to syslog.

## 3. Actions and privileges
`root` = always needs root · `cond.` = needs root only when the target is not owned/writable by the LAC
account (e.g. chmod of another user's file, another user's crontab, killing another user's process) ·
`no` = always runs as the LAC account. **Helper** = the root helper may run it.
74 actions in total, 62 of them allowed in the helper.

| Area | Action | Root | Helper |
|---|---|---|---|
| Users | `user.create`, `user.modify`, `user.password`, `user.lock`, `user.unlock`, `user.delete`, `user.status_all` | root | ✓ |
| Groups | `group.create`, `group.modify`, `group.delete`, `group.add_member`, `group.remove_member`, `user.set_primary_group` | root | ✓ |
| Files & permissions | `file.chown` | root | ✓ |
| | `file.chmod`, `file.chgrp`, `file.mkdir`, `file.touch`, `file.rename`, `file.delete` | cond. | ✓ |
| Processes | `process.kill` | cond. | ✓ |
| | `storage.read_ports` (port → process mapping for all users) | root | ✓ |
| Services | `service.start`, `service.stop`, `service.restart`, `service.reload`, `service.enable`, `service.disable` | root | ✓ |
| Packages | `package.install`, `package.remove`, `package.upgrade`, `package.update_index` | root | ✓ |
| Scheduler | `cron.add`, `cron.update`, `cron.delete`, `cron.toggle` | cond. | ✓ |
| | `cron.read` | root | ✓ |
| Network | `network.modify`, `network.up`, `network.down`, `network.add`, `network.delete`, `network.read_netplan` | root | ✓ |
| Firewall | `firewall.read`, `firewall.enable`, `firewall.disable`, `firewall.default`, `firewall.rule_add`, `firewall.rule_delete`, `firewall.rule_delete_spec`, `firewall.nft_rule_add`, `firewall.nft_rule_delete`, `firewall.nft_table_delete` | root | ✓ |
| Storage | `storage.mount`, `storage.umount`, `storage.loop_attach`, `storage.loop_detach`, `storage.format` | root | ✓ |
| | `storage.image_create` | no | — |
| Encryption | `luks.open`, `luks.close`, `luks.format`, `luks.dump` | root | ✓ |
| | `gpg.encrypt`, `gpg.decrypt` | no | — |
| Compression | `archive.create`, `archive.extract` | no | — |
| Backup | `backup.create`, `backup.verify`, `backup.restore` | no | — |
| Integrity | `integrity.hash`, `integrity.compare`, `integrity.baseline_create`, `integrity.baseline_check` | no | — |

Without the helper, `root` actions return `permission_required` and `cond.` actions work only on the LAC
account's own objects. Dangerous cases are additionally guarded (confirm, retype or deny) regardless of
privileges; see `docs/REQUIREMENTS.md`.

The table reflects the registry at the time of writing. To regenerate it:
```bash
.venv/bin/python -c "
import importlib, pkgutil, lac.core.actions as a
for m in pkgutil.iter_modules(a.__path__): importlib.import_module('lac.core.actions.' + m.name)
from lac.core.registry import REGISTRY
for x in REGISTRY.values():
    print(x.area, x.id, 'cond' if callable(x.privileged) else x.privileged, x.helper)"
```

## 4. Taking privileges back
| Goal | Command |
|---|---|
| Remove the helper, sudo rule, `/etc/lac` and the test unit | `sudo bash scripts/uninstall-privileged.sh` (or `./uninstall.sh --purge-privileged`) |
| Remove the user service and `.venv`, keep data | `./uninstall.sh` |
| Also delete data and config | `./uninstall.sh --purge-data` (asks you to type `delete`) |
| Check nothing is left | `sudo -l`, `ls /etc/sudoers.d /usr/local/libexec` |

apt packages installed by `setup-privileged.sh` are not removed, because other software may depend on them.
