#!/bin/bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
[[ $EUID != 0 ]] || { echo '일반 사용자로 ./install.sh 를 실행하세요.' >&2; exit 1; }
usage() { echo 'Usage: ./install.sh [--with-tests] [--service]' >&2; exit 2; }
WITH_TESTS=0; SERVICE=0
for arg in "$@"; do
  case "$arg" in
    --with-tests) WITH_TESTS=1 ;;
    --service) SERVICE=1 ;;
    *) usage ;;
  esac
done
if ! python3 -c 'import ensurepip, venv' 2>/dev/null; then
  echo 'Ubuntu의 Python 가상환경 패키지를 설치합니다.'
  sudo apt-get update && sudo apt-get install -y python3-venv
fi
python3 -m venv .venv
.venv/bin/python -m pip install --disable-pip-version-check -r requirements.txt
if [[ $WITH_TESTS == 1 ]]; then
  .venv/bin/python -m pip install -r requirements-dev.txt
  .venv/bin/playwright install chromium
fi

if [[ $SERVICE == 1 ]]; then
  # Render deploy/lac.service.in with the real project path into a systemd *user* unit.
  PROJECT_DIR=$(pwd -P)
  case "$PROJECT_DIR" in
    *'"'*|*'\'*|*$'\n'*) echo "프로젝트 경로에 따옴표, 역슬래시, 줄바꿈이 있으면 서비스를 설치할 수 없습니다: $PROJECT_DIR" >&2; exit 1 ;;
  esac
  UNIT_PATH=${PROJECT_DIR//%/%%}            # '%' is a systemd specifier
  UNIT_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user"
  TEMPLATE=$(<deploy/lac.service.in)
  mkdir -p -- "$UNIT_DIR"
  printf '%s\n' "${TEMPLATE//@PROJECT_DIR@/$UNIT_PATH}" > "$UNIT_DIR/lac.service.tmp"
  mv -- "$UNIT_DIR/lac.service.tmp" "$UNIT_DIR/lac.service"
  echo "사용자 서비스 파일을 만들었습니다: $UNIT_DIR/lac.service"
  if systemctl --user daemon-reload 2>/dev/null; then
    echo '시작:   systemctl --user enable --now lac.service'
    echo '상태:   systemctl --user status lac.service   (로그: journalctl --user -u lac)'
    echo '로그아웃 후에도 유지하려면 (선택): sudo loginctl enable-linger "$USER"'
  else
    echo '이 셸에서 systemd 사용자 세션에 연결할 수 없습니다. 데스크톱에 로그인한 터미널에서 다음을 실행하세요:'
    echo '  systemctl --user daemon-reload && systemctl --user enable --now lac.service'
  fi
fi

echo '설치 완료. ./run.sh 실행 후 터미널에 표시된 주소에서 관리자 계정을 만드세요.'
echo '시스템 변경에 필요한 선택적 권한 설정: sudo bash scripts/setup-privileged.sh'
