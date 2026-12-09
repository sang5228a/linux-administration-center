#!/bin/bash
# LAC — remove exactly what scripts/setup-privileged.sh installed. Run as:  sudo bash scripts/uninstall-privileged.sh
#   /etc/sudoers.d/lac-helper, /usr/local/libexec/lac, /usr/local/lib/lac, /etc/lac,
#   /etc/systemd/system/lac-test-sleep.service
# apt packages are kept (other software may use them).
set -euo pipefail
if [[ $EUID -ne 0 ]]; then echo "run with sudo" >&2; exit 1; fi
[[ $# == 0 ]] || { echo "Usage: sudo bash scripts/uninstall-privileged.sh" >&2; exit 2; }

echo "== [1/3] sudoers rule"
if [[ -f /etc/sudoers.d/lac-helper ]]; then
  rm -f /etc/sudoers.d/lac-helper; echo "   removed /etc/sudoers.d/lac-helper"
else
  echo "   not present"
fi
visudo -c >/dev/null && echo "   visudo -c: OK"

echo "== [2/3] helper files"
for p in /usr/local/libexec/lac /usr/local/lib/lac /usr/local/lib/lac.new /etc/lac; do
  if [[ -e $p ]]; then rm -rf -- "$p"; echo "   removed $p"; fi
done

echo "== [3/3] test unit lac-test-sleep.service"
if [[ -f /etc/systemd/system/lac-test-sleep.service ]]; then
  systemctl disable --now lac-test-sleep.service 2>/dev/null || true
  rm -f /etc/systemd/system/lac-test-sleep.service
  systemctl daemon-reload
  echo "   removed"
else
  echo "   not present"
fi
echo
echo "Check:  sudo -l   (no lac-helper line should remain)"
