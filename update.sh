#!/bin/bash
# LAC update. Run as the normal user from the project directory.
#   1. refuses if tracked files have local changes
#   2. backs up the data dir and config file (owner-only tar.gz in ~/lac-backups)
#   3. git pull --ff-only, then ./install.sh  (arguments are passed to install.sh, e.g. --with-tests)
#   4. reports whether the root helper is outdated (it never runs sudo itself)
#   5. restarts the user service if it is running; otherwise reminds you to restart ./run.sh
set -euo pipefail
# Everything runs inside main(): bash reads the whole function before `git pull` may rewrite this file.
main() {
  cd -- "$(dirname -- "$0")"
  [[ $EUID != 0 ]] || { echo '일반 사용자로 ./update.sh 를 실행하세요.' >&2; exit 1; }
  [[ -x .venv/bin/python ]] || { echo '먼저 ./install.sh 를 실행하세요.' >&2; exit 1; }

  echo '== [1/5] 로컬 변경 확인'
  if [[ -n "$(git status --porcelain --untracked-files=no)" ]]; then
    git status --short --untracked-files=no
    echo '수정한 파일이 있어 업데이트를 중단합니다. 먼저 커밋하거나 보관하세요 (git stash).' >&2
    exit 1
  fi

  echo '== [2/5] 데이터 백업'
  DATA_DIR=$(.venv/bin/python -c 'from lac.config import settings; print(settings().data_dir)')
  CONFIG_FILE="${LAC_CONFIG:-$HOME/.config/lac/config.json}"
  BACKUP_DIR="$HOME/lac-backups"
  STAMP=$(date +%Y%m%d-%H%M%S)
  umask 077
  mkdir -p -- "$BACKUP_DIR"
  items=()
  [[ -d $DATA_DIR ]] && items+=("$DATA_DIR")
  [[ -f $CONFIG_FILE ]] && items+=("$CONFIG_FILE")
  if (( ${#items[@]} )); then
    tar -czf "$BACKUP_DIR/lac-$STAMP.tar.gz" --absolute-names -- "${items[@]}"
    echo "   $BACKUP_DIR/lac-$STAMP.tar.gz  (관리자 해시와 감사 기록이 들어 있으니 공유하지 마세요)"
  else
    echo '   백업할 데이터가 없습니다.'
  fi
  umask 022

  echo '== [3/5] 소스 업데이트와 재설치'
  git pull --ff-only
  ./install.sh "$@"

  echo '== [4/5] 권한 헬퍼 버전'
  STATUS=$(.venv/bin/python -c '
  from lac.config import settings
  from lac.core.executor import LocalExecutor
  from lac.core.runner import Runner
  s = settings(); st = Runner(LocalExecutor(s.helper_path), None, s.app_user).helper_status()
  print("none" if not st.get("installed") else ("current" if st.get("current") else "outdated"))')
  case "$STATUS" in
    current) echo '   최신입니다.' ;;
    outdated) echo '   헬퍼가 이전 버전입니다. 다음을 직접 실행하세요: sudo bash scripts/setup-privileged.sh' ;;
    *) echo '   설치되어 있지 않습니다 (선택 사항).' ;;
  esac

  echo '== [5/5] 재시작'
  if systemctl --user is-active --quiet lac.service 2>/dev/null; then
    systemctl --user restart lac.service && echo '   systemctl --user restart lac.service 완료'
  else
    echo '   ./run.sh 로 실행 중이었다면 Ctrl+C로 종료한 뒤 다시 ./run.sh 를 실행하세요.'
  fi
}
main "$@"
exit $?
