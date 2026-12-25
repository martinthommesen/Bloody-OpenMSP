#!/usr/bin/env bash
set +x
set -euo pipefail
umask 077

TOTAL_STAGES=0
_STAGE_INDEX=0
# Inheriting the caller's working directory or environment could redirect a write.
WIZARD_PROJECT_ROOT=''
_WIZARD_WRITTEN=0
_WIZARD_DECLINED=0
_WIZARD_OUTSTANDING=0

say()  { printf '  %s\n' "$1"; }
step() { printf '  - %s\n' "$1"; }
warn() { printf '  %s\n' "$1" >&2; }
banner() { printf '\n%s (%s stages)\n' "$1" "$TOTAL_STAGES"; }
stage() {
  _STAGE_INDEX=$((_STAGE_INDEX + 1))
  printf '\nStage %s/%s · %s\n' "$_STAGE_INDEX" "$TOTAL_STAGES" "$1"
}
pause() {
  printf '%s ' "${1:-Press Enter to continue}"
  IFS= read -r _ || return 1
}
confirm() {
  local reply
  printf '%s [y/N] ' "$1"
  IFS= read -r reply || { warn "Confirmation interrupted."; return 2; }
  case "$reply" in
    [Yy]|[Yy][Ee][Ss]) return 0 ;;
    ''|[Nn]|[Nn][Oo]) return 1 ;;
    *) warn "Expected yes or no."; return 2 ;;
  esac
}
# The user controls when to open external links.
open_url() { say "$1"; }

_valid_key() { [[ "$1" =~ ^[A-Za-z_][A-Za-z0-9_]*$ ]]; }

# A user-selected destination could overwrite a shell variable.
# The local buffer shadows any caller variable named _wizard_reply.
ask() {
  local _wizard_reply
  _valid_key "$1" && [[ "$1" != _wizard_reply ]] || return 1
  printf '%s ' "$2"
  IFS= read -r _wizard_reply || return 1
  [[ -n "$_wizard_reply" ]] || return 1
  printf -v "$1" '%s' "$_wizard_reply"
}
ask_secret() {
  local _wizard_reply
  _valid_key "$1" && [[ "$1" != _wizard_reply ]] || return 1
  [[ -t 0 ]] || { warn "Secret entry requires a private terminal."; return 1; }
  printf '%s ' "$2"
  IFS= read -rs _wizard_reply || return 1
  printf '\n'
  [[ -n "$_wizard_reply" ]] || return 1
  printf -v "$1" '%s' "$_wizard_reply"
}

# For a private, ignored, simple KEY=value file only. Never evaluate its contents.
# Fail on unsupported values or ambiguous assignments. Keep the original on error.
write_env() (
  local key="$1" value="$2" line found=0
  _valid_key "$key" || exit 1
  [[ "$value" =~ ^[a-zA-Z0-9_./:@%+=,-]+$ ]] ||
    { warn "Use the project's configuration writer for this value."; exit 1; }
  local project top metadata ENV_FILE=.env
  [[ "$WIZARD_PROJECT_ROOT" == /* ]] ||
    { warn "Set WIZARD_PROJECT_ROOT to the intended absolute project path."; exit 1; }
  cd -P -- "$WIZARD_PROJECT_ROOT" || exit 1
  project=$(pwd -P) || exit 1
  unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE
  top=$(git rev-parse --show-toplevel 2>/dev/null) ||
    { warn "Cannot verify the Git root."; exit 1; }
  [[ "$top" == "$project" ]] || exit 1
  # An exact .env ignore rule does not protect a temporary sibling file.
  # Stage privately in Git metadata and require an atomic same-device rename.
  metadata=$(git rev-parse --absolute-git-dir) || exit 1
  device_id() { stat -c %d "$1" 2>/dev/null || stat -f %d "$1"; }
  local project_dev metadata_dev
  project_dev=$(device_id "$project") || exit 1
  metadata_dev=$(device_id "$metadata") || exit 1
  [[ "$project_dev" == "$metadata_dev" ]] ||
    { warn "Use the project writer for a separate Git volume."; exit 1; }
  # The lock belongs to this worktree. Never remove another writer's directory.
  # Bash 3.2 can discard function locals before the subshell's EXIT trap runs.
  _wizard_env_lock="$metadata/wizard-env.lock"
  mkdir -m 700 "$_wizard_env_lock" 2>/dev/null ||
    { warn "Cannot lock .env. Check for another wizard or a stale lock at $_wizard_env_lock before retrying."; exit 1; }
  trap 'rm -f -- "$_wizard_env_lock/original" "$_wizard_env_lock/updated"; rmdir "$_wizard_env_lock"' EXIT
  trap 'exit 1' HUP INT TERM
  [[ ! -L "$ENV_FILE" && ( ! -e "$ENV_FILE" || ( -f "$ENV_FILE" && -r "$ENV_FILE" ) ) ]] ||
    { warn "Expected a readable, regular .env file or an unused path."; exit 1; }
  git check-ignore -q -- "$ENV_FILE" ||
    { warn "Refusing a tracked or unignored configuration file."; exit 1; }
  if [[ -f "$ENV_FILE" ]]; then
    cat "$ENV_FILE" > "$_wizard_env_lock/original" || exit 1
    while IFS= read -r line || [[ -n "$line" ]]; do
      if ! [[ "$line" =~ ^[[:space:]]*(#.*)?$ ||
              "$line" =~ ^[a-zA-Z_][a-zA-Z0-9_]*=[a-zA-Z0-9_./:@%+=,-]*$ ]]; then
        warn "Use the project writer for complex dotenv syntax."
        exit 1
      fi
      if [[ "$line" == "$key="* ]]; then
        (( found == 0 )) || { warn "Duplicate entry for $key."; exit 1; }
        found=1
        printf '%s=%s\n' "$key" "$value" >> "$_wizard_env_lock/updated" || exit 1
      else
        printf '%s\n' "$line" >> "$_wizard_env_lock/updated" || exit 1
      fi
    done < "$_wizard_env_lock/original" || exit 1
  fi
  if (( found == 0 )); then
    printf '%s=%s\n' "$key" "$value" >> "$_wizard_env_lock/updated" || exit 1
  fi
  # Editors outside the wizard can change or create .env without taking the lock.
  env_unchanged() {
    [[ ! -L "$ENV_FILE" ]] && git check-ignore -q -- "$ENV_FILE" || return 1
    if [[ -f "$_wizard_env_lock/original" ]]; then
      [[ -f "$ENV_FILE" ]] && cmp -s "$_wizard_env_lock/original" "$ENV_FILE"
    else
      [[ ! -e "$ENV_FILE" ]]
    fi
  }
  if ! env_unchanged; then
    warn "The .env file or its ignore rule changed. Review the current file and retry."
    exit 1
  fi
  mv -f -- "$_wizard_env_lock/updated" "$ENV_FILE" || exit 1
  say "Saved $key to $project/$ENV_FILE"
)

# The explicit host prevents writes from following the CLI's default host.
_set_github() {
  local kind="$1" target="$2" key="$3" value="$4" url
  if ! [[ "$target" =~ ^[a-zA-Z0-9][a-zA-Z0-9.-]*/[a-zA-Z0-9_-]+/[a-zA-Z0-9_.-]+$ ]] ||
     ! _valid_key "$key" || [[ -z "$value" ]]; then
    warn "Check the GitHub repository, name and value. No update sent."
    _WIZARD_OUTSTANDING=$((_WIZARD_OUTSTANDING + 1))
    return 1
  fi
  if ! command -v gh >/dev/null 2>&1 ||
     ! url=$(gh repo view "https://$target" --json url --jq .url 2>/dev/null) ||
     [[ "$url" != "https://$target" ]]; then
    warn "Cannot verify $target. Check the repository and GitHub CLI access. No update sent."
  elif confirm "Set GitHub $kind $key in $target?"; then
    if printf '%s' "$value" | gh "$kind" set "$key" --repo "$target" >/dev/null 2>&1; then
      _WIZARD_WRITTEN=$((_WIZARD_WRITTEN + 1))
      say "Submitted $kind $key to $target"
      return 0
    fi
    warn "Could not confirm the GitHub $kind $key update. Check its status before retrying."
  else
    case $? in
      1) _WIZARD_DECLINED=$((_WIZARD_DECLINED + 1))
         say "Declined optional GitHub $kind $key."
         return 0 ;;
      *) warn "No update sent." ;;
    esac
  fi
  _WIZARD_OUTSTANDING=$((_WIZARD_OUTSTANDING + 1))
}
set_secret() { _set_github secret "$@"; }
set_var() { _set_github variable "$@"; }
finish() {
  [[ "$_STAGE_INDEX" -eq "$TOTAL_STAGES" ]] || { warn "Incomplete stages."; return 1; }
  say "Stages completed: $_STAGE_INDEX. GitHub updates submitted: $_WIZARD_WRITTEN. Declined: $_WIZARD_DECLINED. Outstanding: $_WIZARD_OUTSTANDING."
  [[ "$_WIZARD_OUTSTANDING" -eq 0 ]]
}

run_wizard() {
  TOTAL_STAGES=1
  banner "Setup walkthrough"
  stage "Review the target"
  step "Check the project and account before making any changes."
  confirm "Is this the intended target?" || { warn "Stopped. No changes made."; return 1; }
  finish
}
if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
  run_wizard "$@"
fi
