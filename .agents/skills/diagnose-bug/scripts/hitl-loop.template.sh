#!/usr/bin/env bash
# Optional terminal reproduction template. Adapt the actions to the reported symptom.
# Capture a fixed outcome only. Keep credentials and raw error text out of the log.
set -euo pipefail

printf '%s\n' 'Use the local test app with sample data and choose Export.' >&2
printf '%s' 'Was the reported error visible? [y/n/u for unsure] ' >&2
if ! IFS= read -r result; then
  printf '%s\n' 'No observation received.' >&2
  exit 2
fi
case "$result" in
  y|Y) printf '%s\n' 'ERRORED=yes' ;;
  n|N) printf '%s\n' 'ERRORED=no' ;;
  u|U) printf '%s\n' 'ERRORED=unknown' ;;
  *) printf '%s\n' 'Expected y, n or u.' >&2; exit 2 ;;
esac
