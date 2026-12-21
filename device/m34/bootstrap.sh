#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail

REPO_URL="${ULTRON_REPO_URL:-https://github.com/midas459/ultron-plus.git}"
ROOT="${ULTRON_HOME:-$HOME/ULTRON}"
PROJECTS="$ROOT/projects"
CHECKOUT="$PROJECTS/ultron-plus"
INIT_UPSTREAM="${ULTRON_INIT_UPSTREAM:-0}"

log() { printf '\n[ULTRON-M34] %s\n' "$*"; }
die() { printf '\n[ULTRON-M34][ERROR] %s\n' "$*" >&2; exit 1; }

[[ -n "${PREFIX:-}" && "$PREFIX" == *com.termux* ]] || die "This installer is for Termux on Android. Open Termux and run it there."
command -v pkg >/dev/null 2>&1 || die "Termux package manager (pkg) was not found."

mkdir -p "$PROJECTS" "$ROOT"/{agents,tools,assets,knowledge,research,automation,game-lab,logs,backups,artifacts}
log "Workspace: $ROOT"

log "Updating Termux package indexes"
pkg update -y

install_pkg() {
  local package="$1"
  if pkg install -y "$package"; then
    log "Installed/verified: $package"
  else
    log "Optional package unavailable or failed: $package (continuing)"
  fi
}

for package in git gh python openssh curl wget nano tmux zsh jq ripgrep fzf zip unzip; do
  install_pkg "$package"
done

# Prefer the LTS package name; fall back to nodejs if this Termux mirror does not provide it.
if ! command -v node >/dev/null 2>&1; then
  install_pkg nodejs-lts
  command -v node >/dev/null 2>&1 || install_pkg nodejs
fi

if ! command -v git >/dev/null 2>&1 || ! command -v python >/dev/null 2>&1; then
  die "Git and Python are required but could not be installed."
fi

log "Checking Python version"
python - <<'PY'
import sys
print("Python", sys.version.split()[0])
if sys.version_info < (3, 11):
    raise SystemExit("ULTRON PLUS Core requires Python 3.11 or newer.")
PY

if [[ -d "$CHECKOUT/.git" ]]; then
  log "Existing ULTRON PLUS checkout found; updating with fast-forward only"
  git -C "$CHECKOUT" pull --ff-only
else
  log "Cloning ULTRON PLUS"
  git clone --depth 1 "$REPO_URL" "$CHECKOUT"
fi

if [[ "$INIT_UPSTREAM" == "1" ]]; then
  log "Initializing pinned OpenUltron submodule (may use significant data)"
  git -C "$CHECKOUT" submodule update --init --depth 1 vendor/openultron
else
  log "Skipping optional OpenUltron submodule. Set ULTRON_INIT_UPSTREAM=1 to fetch it."
fi

log "Creating isolated Python environment"
python -m venv "$ROOT/.venv"
"$ROOT/.venv/bin/python" -m pip install --upgrade pip
"$ROOT/.venv/bin/python" -m pip install -e "$CHECKOUT"

log "Running ULTRON PLUS Core tests"
(
  cd "$CHECKOUT"
  "$ROOT/.venv/bin/python" -m unittest discover -s tests -v
)

log "Bootstrap complete"
printf '\nWorkspace: %s\nProject:   %s\nPython:    %s\n' "$ROOT" "$CHECKOUT" "$ROOT/.venv/bin/python"
printf '\nNext: bash "%s/device/m34/doctor.sh"\n' "$CHECKOUT"
printf 'CLI:  "%s/.venv/bin/ultron-plus" --help\n' "$ROOT"
