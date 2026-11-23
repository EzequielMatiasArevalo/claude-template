#!/usr/bin/env bash
# Add a git repository as a submodule under repo/<name>.
#
# Usage: clone_repo.sh <git-url|local-path> [name] [branch]
# Prints the resolved name and path as the last line: "OK name=<name> path=repo/<name>"
set -euo pipefail

usage() { echo "Usage: $0 <git-url|local-path> [name] [branch]" >&2; exit 64; }
[[ $# -ge 1 && $# -le 3 ]] || usage

URL="$1"; NAME="${2:-}"; BRANCH="${3:-}"
ROOT="$(git rev-parse --show-toplevel 2>/dev/null)" || { echo "ERROR: not inside a git repository" >&2; exit 1; }
cd "$ROOT"

# Reject URLs with embedded credentials (https://user:token@host/...).
if [[ "$URL" =~ ^https?://[^/@]+:[^/@]+@ ]]; then
  echo "ERROR: URL contains embedded credentials. Use SSH or a credential helper instead." >&2
  exit 65
fi

# Derive and sanitize name: last path segment without .git, lowercase, [a-z0-9._-].
if [[ -z "$NAME" ]]; then
  NAME="$(basename "${URL%/}")"; NAME="${NAME%.git}"
fi
NAME="$(printf '%s' "$NAME" | tr '[:upper:]' '[:lower:]' | sed -E 's/[^a-z0-9._-]+/-/g; s/^-+|-+$//g')"
[[ -n "$NAME" && "$NAME" != "_template" ]] || { echo "ERROR: invalid repo name '$NAME'" >&2; exit 65; }

DEST="repo/$NAME"
if git config -f .gitmodules --get-regexp '^submodule\..*\.path$' 2>/dev/null | awk '{print $2}' | grep -qx "$DEST"; then
  echo "ERROR: $DEST is already a submodule. Use /refresh-repo-memory $NAME instead." >&2
  exit 66
fi
if [[ -e "$DEST" ]]; then
  echo "ERROR: $DEST already exists and is not a registered submodule." >&2
  exit 66
fi

ARGS=(submodule add)
[[ -n "$BRANCH" ]] && ARGS+=(-b "$BRANCH")
ARGS+=(--name "$NAME" -- "$URL" "$DEST")

GITC=()
# Local paths need the file protocol explicitly allowed (git >= 2.38.1 default denies it).
if [[ -d "$URL" || "$URL" == file://* ]]; then
  GITC=(-c protocol.file.allow=always)
fi

git "${GITC[@]}" "${ARGS[@]}"
git "${GITC[@]}" submodule update --init --recursive -- "$DEST"

echo "OK name=$NAME path=$DEST branch=${BRANCH:-$(git -C "$DEST" rev-parse --abbrev-ref HEAD)} commit=$(git -C "$DEST" rev-parse --short HEAD)"
