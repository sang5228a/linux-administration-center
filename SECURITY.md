# Security policy

## Scope and threat model
LAC is an **educational** administration console for **one Ubuntu 22.04 Desktop machine with one trusted
administrator**, typically a lab VM. It is not designed for multi-tenant use or for exposure to a network.

- The web server binds to **127.0.0.1 only**; LAC refuses any other `LAC_HOST`. For remote use, tunnel over SSH
  (`ssh -L 8000:127.0.0.1:8000 user@vm`). Do not put LAC behind a public reverse proxy.
- LAC itself never runs as root (`install.sh`, `run.sh`, `update.sh`, `uninstall.sh` and `python -m lac` refuse root).
- **Granting the privileged helper is equivalent to giving the LAC account administrative power**: through the
  registered actions it can create users, change groups, format loop devices, change firewall rules and install
  packages. Only run `scripts/setup-privileged.sh` for an account you already trust as an administrator.

## How LAC protects itself
| Area | Measure |
|---|---|
| Admin login | One LAC admin account; password stored as an scrypt hash; 5 failed logins within 15 min lock that client for 5 min |
| Sessions | Server-side sessions (`HttpOnly`, `SameSite=Strict` cookie), 12 h lifetime, 2 h idle timeout; CSRF token required on every state-changing request |
| HTTP | Requests with an unexpected `Host` header are rejected (DNS-rebinding protection); CSP `default-src 'self'`, `X-Frame-Options: DENY`, `no-store` on API responses |
| Web terminal | Needs the LAC password again (one-time ticket, 60 s); runs as the LAC account, not root; 30 min idle timeout |
| Root actions | Only via `/usr/local/libexec/lac/lac-helper` (root-owned copy of `lac/core`), allowed by one sudo rule for that path with no arguments. The helper accepts only registry actions marked `helper=True`, checks that the sudo caller is the configured account, re-validates arguments and re-evaluates guards (a deny is final). It reports its core version; the UI shows a warning banner when it differs from the app |
| Commands | Always argv lists, never `shell=True`. Passwords and passphrases go through stdin/fd; `assert_no_secret_in_argv` blocks any plan that would put a secret in argv (visible in `ps`) |
| Logs and audit | Secrets are masked in the audit DB and in the helper's syslog line (`caller=… action=… args=…`) |
| Dangerous actions | Guards escalate warn → confirm → retype the name → deny (system accounts, privileged groups, deleting data, cutting the management network, formatting, critical files). Network/firewall changes auto-revert unless confirmed |
| Data at rest | `~/.local/share/lac` is `0700`, `lac.db` is `0600`; `update.sh` backups are written with `umask 077` |

## Known limitations
- Anyone who can log in as the LAC admin (or run code as the LAC account) can use every helper action.
- The admin password protects the web UI only; it is not a substitute for securing the OS account.
- No TLS: the server is loopback-only, so traffic stays on the machine (or inside your SSH tunnel).
- The helper must be reinstalled (`sudo bash scripts/setup-privileged.sh`) after every change to `lac/core`.
  Until then it keeps validating with its **old** copy of the core (the UI shows a warning banner; privileged
  actions are not blocked), so a fixed validator or guard only takes effect after reinstalling.

## Supported versions
Only the latest commit on `main` receives fixes.

## Reporting a vulnerability
Please **do not open a public issue**. Use GitHub's private vulnerability reporting:
*Security → Report a vulnerability* on
<https://github.com/hacknyang-back/linux-administration-center>. Include the LAC commit, Ubuntu version,
steps to reproduce and the impact. Never include real passwords, private keys or unredacted logs from a
production machine.
