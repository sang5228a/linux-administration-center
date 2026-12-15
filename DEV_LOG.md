# Dev log

## 2026-12-04
- Saved the spec to `docs/REQUIREMENTS.md`; checked the environment: Ubuntu 22.04.5, Python 3.10, `sudo -n`
  unavailable, no git/pip/venv/p7zip/cryptsetup. Git unpacked user-locally; venv via `--without-pip` + get-pip.
- Core: executor (argv only), registry, runner (validate → guards → precheck → plan → local/helper →
  verify → audit), audit log, root helper protocol, policy guards. Users/groups/files/archive actions.
- All 18 areas' actions (74 actions, 62 helper-allowed) + `scripts/setup-privileged.sh` (helper, helper-only
  sudo rule, test unit, optional dev rule).
- Web: FastAPI app, auth (scrypt, sessions, CSRF, throttling, Host allow-list, CSP), rollback manager,
  terminal PTY↔WebSocket with password ticket, command guide.
- Frontend SPA (vanilla ES modules, i18n ko/en, light/dark), 20 pages; Playwright screenshot loop.
  Fixed: syntax error in permissions page, empty disks (`df -T` + `--output`), clipped chart axis labels,
  snap loops cluttering the storage tree, narrow-screen header/perm wrapping.
- Textual TUI reusing the runner; headless pilot test.
- Tests (49) and browser e2e (chmod, ZIP-AES). Real unprivileged verification found and fixed two bugs:
  backup checksum check ran in the wrong directory; cron update/toggle/delete had no verification
  (now: `crontab -l` must equal the content written).
- Waiting for the user to run the privileged setup to verify root actions.

## 2026-12-04 (UI design pass)
- Plugins added (ponytail, ui-ux-pro-max, rtk); CLAUDE.md now states that REQUIREMENTS/CLAUDE.md win over plugin
  guidance, that the §7 architecture and i18n/theme structure are not "unnecessary abstraction", and that docs and
  on-screen GUI-CLI explanations are not shortened.
- Design system chosen with ui-ux-pro-max and written to `docs/DESIGN.md`: Swiss-minimal dense operations
  console, slate-navy neutrals, one trust-blue accent, violet for "permission required", local font stacks
  (CSP `self`), 4 px grid, radius/shadow/motion tokens, chart palette, component rules, accessibility checklist.
- `app.css` rewritten on those tokens with every existing class kept (pages unchanged structurally). New:
  focus rings, reduced-motion, desktop nav rail (`lac.nav`), mobile drawer + backdrop + Esc, terminal/code tokens.
  Hard-coded colours in JS (stderr, firewall highlight, xterm theme) now read CSS variables; three remaining
  literal strings ("live", "connected", "Server unreachable") became i18n keys.
- Screenshot review fixes: command guide as masonry (no equal-height gaps), explorer permission/date cells no longer
  wrap, empty dataTable toolbars hidden, read-only media get a neutral usage bar instead of red 100 %, audit
  "duration" column was labelled "time", narrow search fields full width, processes numeric cells nowrap.
- The root helper had been installed by the user, so `verify_privileged.py` ran for the first time. It found a
  real bug (`firewall.rule_delete_spec` KeyError) and several script bugs; see VERIFICATION.md.

## 2026-12-07 · 학생용 설치와 배포 검수

- Ubuntu 가상환경 패키지를 사용하도록 설치 절차를 정리하고 기본 런타임 의존성 버전을 이번에 설치·검증한 버전으로 고정했다.
- 포그라운드에서 실제 접속 주소를 안내하고 주소·포트 검증, 포트 충돌 및 Ctrl+C 종료 처리를 추가했다.
- 최초 계정 생성을 원자적으로 처리하고 복구 시 이전 관리자 및 세션을 폐기한다. 터미널의 일회용 티켓은 WebSocket 첫 메시지로 전달한다.
- 코드 변경을 사용자 권한으로 헬퍼에 재설치할 수 있게 하던 개발 전용 sudo 규칙 생성 옵션을 제거했다. 이 스크립트는 기존 머신의 수동 설치 규칙을 삭제하지 않는다. 과거 개발 옵션 사용자는 VERIFICATION.md의 제거 안내를 참고한다.
- 작업 인수가 바뀌면 새 미리보기가 도착할 때까지 실행 버튼을 잠근다. 검증용 파일은 실행마다 고유한 임시 폴더에서 만든다.
- 실제 대시보드, 명령어 가이드 및 Suite 마스코트를 README에 수록했다. 실제 브라우저·Linux 재검수와 이전 특권 작업의 기록은 VERIFICATION.md에 있다.

## 2026-12-09 · 배포 파일과 새 VM 클린 설치 검증

- 배포 파일을 추가했다: `install.sh --service`(systemd 사용자 서비스), `update.sh`, `uninstall.sh`, `scripts/uninstall-privileged.sh`, `pyproject.toml`, `SECURITY.md`, `PERMISSIONS.md`, `CHANGELOG.md`. 이때 넣은 `LICENSE`는 MIT였다. (`91bfe1c`)
- 헬퍼 상태 기록을 현재 값으로 고치고, `CLAUDE.md`와 `TROUBLESHOOTING.md`에서 특정 NIC 이름 대신 "기본 경로를 가진 인터페이스"로 설명했다. (`7428f82`)
- 새 Ubuntu 22.04.5 VM의 클린 설치 결과를 기록했다: pytest 51 통과, 일반 권한 22/22, 특권 42/42(방화벽 규칙과 네트워크 자동 롤백 포함), 서비스 설치·업데이트·제거. 사용자가 VM에서 실행하고 보고한 결과를 옮겨 적은 것이다. 방화벽 자동 롤백, 패키지 설치·제거 등 확인하지 않은 항목은 VERIFICATION.md에 있다. (`925f34e`)

## 2026-12-14 · 스크린샷 교체, 라이선스 정렬, v0.1.0

- README 이미지 합성 스크립트 `scripts/compose_readme_shots.py`와 `scripts/e2e_ui.py`의 `LAC_E2E_DIR` 옵션을 추가하고, 방화벽 화면의 인터페이스 예시를 `ens32`에서 `enp0s3`으로 바꿨다. (`9d344f4`)
- 명령 팔레트와 웹 터미널을 촬영하는 `scripts/screenshots_extra.py`를 추가했다. (`75206e9`)
- 스크린샷 18장을 테스트 VM(`lac-test`)에서 찍은 화면으로 교체했다. 명령 팔레트와 웹 터미널 이미지는 이전 개발 VM의 캡처를 그대로 쓴다. (`dde7eaf`)
- 문서와 서비스 파일의 저장소 주소를 이 포크로 바꿨다. (`bcdd006`)
- 이 저장소가 `hacknyang-back/linux-administration-center`의 `720f65f`(2026-12-07)에서 갈라진 포크임을 README와 `NOTICE`에 적고, `LICENSE`를 MIT에서 원본과 같은 Apache-2.0으로 바꿨다. (`1652418`)
- `1652418`에 `v0.1.0` 태그를 붙여 GitHub 릴리스를 게시했다.
- 릴리스 뒤 README에 검증 현황, 설치·운영 요약, 포크에서 한 일을 추가했다. 이 커밋은 `v0.1.0`에 포함되지 않는다. (`7913e44`)
