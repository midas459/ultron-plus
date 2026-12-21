#!/data/data/com.termux/files/usr/bin/bash
set -u

section() { printf '\n===== %s =====\n' "$1"; }

section "ULTRON M34 DEVICE REPORT"
printf 'Date: '; date
printf 'Termux prefix: %s\n' "${PREFIX:-not detected}"
printf 'Model: '; getprop ro.product.model 2>/dev/null || true
printf 'Manufacturer: '; getprop ro.product.manufacturer 2>/dev/null || true
printf 'Android release: '; getprop ro.build.version.release 2>/dev/null || true
printf 'SDK level: '; getprop ro.build.version.sdk 2>/dev/null || true
printf 'Board platform: '; getprop ro.board.platform 2>/dev/null || true

section "CPU"
if [[ -r /proc/cpuinfo ]]; then
  grep -m 1 -E 'Hardware|model name|Processor' /proc/cpuinfo || true
  printf 'Logical processors visible: '
  grep -c '^processor' /proc/cpuinfo 2>/dev/null || true
fi

section "MEMORY"
if [[ -r /proc/meminfo ]]; then
  grep -E '^(MemTotal|MemAvailable|SwapTotal|SwapFree):' /proc/meminfo || true
fi

section "STORAGE VISIBLE TO TERMUX"
df -h "$HOME" 2>/dev/null || df -h
printf '\nTermux home: %s\n' "$HOME"

section "TOOL VERSIONS"
for tool in git python node npm gh; do
  if command -v "$tool" >/dev/null 2>&1; then
    printf '%s: ' "$tool"
    case "$tool" in
      git) git --version ;;
      python) python --version ;;
      node) node --version ;;
      npm) npm --version ;;
      gh) gh --version | head -n 1 ;;
    esac
  else
    printf '%s: not installed\n' "$tool"
  fi
done

section "ULTRON WORKSPACE"
if [[ -d "$HOME/ULTRON" ]]; then
  du -sh "$HOME/ULTRON" 2>/dev/null || true
  find "$HOME/ULTRON" -maxdepth 2 -type d 2>/dev/null | sort | head -n 40
else
  printf 'Not created yet. Run bootstrap.sh first.\n'
fi

printf '\nReport complete. Share this output only after reviewing it for personal paths or other private details.\n'
