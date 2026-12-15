# Troubleshooting

## Usage
- **"권한 필요 / Permission required" everywhere** — the root helper is not installed or the sudo rule is missing:
  `sudo bash scripts/setup-privileged.sh`, then `./run.sh status`.
- **"Helper outdated"** — the core code changed after installing the helper; re-run the setup script.
- **Forgot the LAC password** — `.venv/bin/python -m lac set-admin`.
- **Locked out after failed logins** — wait 5 minutes (5 failures / 15 min).
- **"host not allowed" (421)** — open LAC as `http://127.0.0.1:8000` or `http://localhost:8000`
  (other Host headers are rejected against DNS rebinding). From another PC use an SSH tunnel.
- **A network/firewall change reverted itself** — that's the auto-rollback: click *Keep changes* within the countdown.

## [AI-PITFALL] entries (mistakes an AI agent is likely to make here)
- [AI-PITFALL] `zip -e` / `zip -P` create **ZipCrypto**, not AES. Use pyzipper (`WZ_AES`, 256-bit) and verify
  each member has `compress_type == 99` and the AE-x extra field 0x9901.
- [AI-PITFALL] `7z a -pPASSWORD` puts the password in argv → visible in `ps`. Use py7zr in-process.
- [AI-PITFALL] py7zr with header encryption raises `PasswordRequired` already on *open* without a password —
  treat that as "encrypted", not as an error. A wrong password with header encryption surfaces as an
  obscure `TypeError`/"Unknown field" — translate it to "wrong password or corrupted archive".
- [AI-PITFALL] gpg-agent caches symmetric passphrases: without `--no-symkey-cache` a "wrong passphrase"
  test can pass by accident. Always verify that decrypting with a wrong passphrase fails.
- [AI-PITFALL] Primary-group members are not listed in `/etc/group`; compute them from the passwd GID.
  `gpasswd -d user group` fails for a user's primary group — explain instead of failing silently.
- [AI-PITFALL] Ubuntu Desktop: netplan only renders to NetworkManager. Edit with `nmcli`, not by writing netplan YAML.
- [AI-PITFALL] Ubuntu 22.04 package for the `7z` CLI is `p7zip-full`.
- [AI-PITFALL] `df -T` and `df --output=…` are mutually exclusive (df exits with an error → empty disk list).
- [AI-PITFALL] `crontab -l -u SELF` fails for non-root users; use plain `crontab -l` for your own crontab.
- [AI-PITFALL] `sha256sum -c FILE.sha256` resolves the names inside relative to the *current directory*;
  run the check with `cwd` set to the archive's folder.
- [AI-PITFALL] Verification checks of privileged actions must run inside the helper when they read
  root-only data (`passwd -S`, `ufw status`), otherwise they "fail" for permission reasons.
- [AI-PITFALL] `pkill -f "lac serve"` from a shell whose own command line contains that text kills the shell itself.
- [AI-PITFALL] Never test firewall/network changes on the management interface (the one carrying the default
  route, e.g. `ens32`/`enp0s3`), the default route or outbound rules of the dev VM; use `lac-test-dummy0` and port 9999 — and never *enable* UFW on a remote VM without an SSH allow rule.
- [AI-PITFALL] `sudo -n` without a configured rule fails: don't try to bypass it. Collect root steps in
  `scripts/setup-privileged.sh` for the user to run once.

## Development
- Python venv support missing: `install.sh` checks for the `ensurepip` and `venv` modules and, only when one is missing, runs
  `sudo apt-get update && sudo apt-get install -y python3-venv`; then it creates `.venv` with `python3 -m venv`.
  (The first dev VM had no system git/pip: git was unpacked user-locally to `~/.local/bin/git` and the venv was made with
  `--without-pip` + get-pip.py. `install.sh` no longer does this.)
- Port 8000 busy: `ss -ltnp 'sport = :8000'`; stop the old server.

## 설치·운영 장애 사례 (2026-12)

사용자가 직접 겪고 보고한 내용을 정리한 것이다. VM 관련 명령과 결과는 사용자가 VM에서 실행하고 보고한 것이며, 이 문서를 작성하면서 다시 실행하지 않았다.

### 1. `setup-privileged.sh`가 apt 단계에서 멈춤
- **증상:** `sudo bash scripts/setup-privileged.sh`가 apt 단계에서 응답 없이 멈췄다. 이후 새 터미널이 열리지 않았다.
- **원인:** 닫힌 터미널(pts)에서 apt/dpkg가 대화형 입력(needrestart/debconf)을 기다린 것으로 관찰됐다.
  참고: `setup-privileged.sh`는 `DEBIAN_FRONTEND=noninteractive`를 설정하지만 `NEEDRESTART_MODE`는 설정하지 않아, needrestart의 대화형 입력이 원인일 가능성이 있다(확인되지 않음).
- **해결:** VM을 재시작한 뒤 중단된 패키지 작업을 복구하고, 비대화형으로 설치 스크립트를 다시 실행했다.
  ```bash
  sudo dpkg --configure -a
  sudo apt-get -f install -y
  sudo DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a bash scripts/setup-privileged.sh
  ```
- **확인 방법:** `.venv/bin/python scripts/verify_privileged.py` → 42/42.
- **교훈:** 설치 도중 Ctrl+C로 끊지 않는다.

### 2. VMware 복제 VM의 IP 충돌
- **증상:** 복제한 VM과 원본 VM이 같은 고정 IP(사설 IP)를 써서 복제 VM이 인터넷에 연결되지 않았다.
- **원인:** VM을 복제할 때 고정 IP 설정이 그대로 복사됐다.
- **해결:** 복제 VM의 고정 IP를 다른 주소로 바꿨다(사용한 명령: `nmcli`, `hostnamectl`).
- **확인 방법:** `ip addr`, `ping`.

### 3. 호스트 PC가 갑자기 꺼진 뒤 VM 파일 손상
- **증상:** 터미널이 열리지 않고 null 바이트 관련 오류와 dpkg 오류가 나왔다.
- **원인:** 호스트 PC가 갑자기 꺼진 뒤 VM 파일이 손상됐다.
- **해결:** 손상된 VM을 폐기하고 새 VM에서 다시 시작했다.
- **확인 방법:** 새 VM에서 터미널이 정상으로 열리고 설치·검증이 진행됨(사용자 보고).
- **교훈:** 호스트를 끄기 전에 VM을 먼저 정상 종료한다.

### 4. GitHub 인증과 저장소 권한
- **증상:** `git push`에서 비밀번호 인증이 거부됐고, 이후 원본 저장소에 push할 때 403 오류가 났다.
- **원인:** GitHub는 Git 작업에 비밀번호 인증을 지원하지 않는다. 원본 저장소는 내 계정 소유가 아니었다.
- **해결:** 개인 액세스 토큰(PAT)을 사용하고, 포크한 내 저장소(`sang5228a`)로 push했다.
- **확인 방법:** `git push`가 성공하고 GitHub 저장소에서 커밋이 보임(사용자 보고).
- **교훈:** 토큰은 채팅에 붙이지 않고, 사용한 뒤 삭제한다.
