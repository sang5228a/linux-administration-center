#!/bin/bash
# LAC uninstall. Run as the normal user from the project directory.
#   ./uninstall.sh                      stop/remove the user service, delete .venv  (data and config are KEPT)
#   ./uninstall.sh --purge-data         also delete the LAC data dir and config file (asks you to type "delete")
#   ./uninstall.sh --purge-privileged   also remove the root helper, sudo rule and test unit (runs sudo)
# The project directory itself (source) is never deleted; remove it yourself afterwards if you want.
# apt packages installed by setup-privileged.sh (git, p7zip-full, cryptsetup, python3-venv, file) are kept,
# because other software may use them.
set -euo pipefail
cd -- "$(dirname -- "$0")"
[[ $EUID != 0 ]] || { echo '일반 사용자로 ./uninstall.sh 를 실행하세요 (root 부분은 sudo로 따로 묻습니다).' >&2; exit 1; }
usage() { echo 'Usage: ./uninstall.sh [--purge-data] [--purge-privileged]' >&2; exit 2; }
PURGE_DATA=0; PURGE_PRIV=0
for arg in "$@"; do
  case "$arg" in
    --purge-data) PURGE_DATA=1 ;;
    --purge-privileged) PURGE_PRIV=1 ;;
    *) usage ;;
  esac
done

# Resolve the real data dir / config path before .venv is gone (honours LAC_DATA_DIR, LAC_CONFIG, config.json).
DATA_DIR="${LAC_DATA_DIR:-$HOME/.local/share/lac}"
if [[ -x .venv/bin/python ]]; then
  DATA_DIR=$(.venv/bin/python -c 'from lac.config import settings; print(settings().data_dir)' 2>/dev/null || echo "$DATA_DIR")
fi
CONFIG_FILE="${LAC_CONFIG:-$HOME/.config/lac/config.json}"

echo '== [1/4] 사용자 서비스'
UNIT="${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user/lac.service"
if [[ -f $UNIT ]]; then
  systemctl --user disable --now lac.service 2>/dev/null || true
  rm -f -- "$UNIT"
  systemctl --user daemon-reload 2>/dev/null || true
  echo "   삭제: $UNIT"
else
  echo '   없음 (건너뜀)'
fi

echo '== [2/4] 가상환경'
if [[ -d .venv ]]; then rm -rf -- .venv; echo '   삭제: .venv'; else echo '   없음 (건너뜀)'; fi

echo '== [3/4] 데이터와 설정'
if [[ $PURGE_DATA == 1 ]]; then
  echo "   삭제 대상: $DATA_DIR  (관리자 계정, 세션, 감사 기록, 롤백 상태)"
  [[ -f $CONFIG_FILE ]] && echo "   삭제 대상: $CONFIG_FILE"
  case "$DATA_DIR" in ''|/|"$HOME"|"$HOME/") echo "   위험한 경로라서 삭제하지 않습니다: '$DATA_DIR'" >&2; exit 1 ;; esac
  read -r -p '   되돌릴 수 없습니다. 계속하려면 delete 를 입력하세요: ' answer
  if [[ $answer == delete ]]; then
    rm -rf -- "$DATA_DIR"
    [[ -f $CONFIG_FILE ]] && rm -f -- "$CONFIG_FILE"
    rmdir -- "$(dirname -- "$CONFIG_FILE")" 2>/dev/null || true
    echo '   삭제했습니다.'
  else
    echo '   입력이 일치하지 않아 데이터를 보존했습니다.'
  fi
else
  echo "   보존: $DATA_DIR"
  [[ -f $CONFIG_FILE ]] && echo "   보존: $CONFIG_FILE"
  echo '   (지우려면 --purge-data)'
fi

echo '== [4/4] 권한 구성 (root helper, sudo 규칙)'
if [[ $PURGE_PRIV == 1 ]]; then
  sudo bash scripts/uninstall-privileged.sh
else
  if [[ -e /etc/sudoers.d/lac-helper || -e /usr/local/libexec/lac/lac-helper ]]; then
    echo '   설치되어 있어 보존했습니다. 제거하려면: sudo bash scripts/uninstall-privileged.sh'
  else
    echo '   설치되어 있지 않음'
  fi
fi
echo '완료. 소스 디렉터리는 그대로 있습니다.'
