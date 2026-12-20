#!/usr/bin/env bash
# Crea etichette, milestone (e opzionalmente le issue iniziali) su GitHub
# leggendo i JSON in .github/. Usa solo `gh api` (REST) e jq. Idempotente.
#
# Uso: tools/scripts/setup_github.sh [owner/repo] [--issues]
#   owner/repo  default: Vale-P-95/GameStudio
#   --issues    crea anche le issue di .github/initial_issues.json
#               (salta quelle con lo stesso titolo già presenti)
set -euo pipefail

REPO="Vale-P-95/GameStudio"
CREATE_ISSUES=0
for arg in "$@"; do
  case "$arg" in
    --issues) CREATE_ISSUES=1 ;;
    -h|--help) sed -n '2,9p' "$0"; exit 0 ;;
    -*) echo "Opzione sconosciuta: $arg" >&2; exit 1 ;;
    *) REPO="$arg" ;;
  esac
done

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
GH_DIR="$ROOT/.github"

for cmd in gh jq; do
  command -v "$cmd" >/dev/null || { echo "Manca '$cmd'." >&2; exit 1; }
done
gh auth status >/dev/null 2>&1 || { echo "Esegui prima: gh auth login" >&2; exit 1; }

# post <endpoint> <json>: crea la risorsa, ignora "already_exists".
post() {
  local endpoint="$1" body="$2" out
  if out=$(printf '%s' "$body" | gh api -X POST "repos/$REPO/$endpoint" --input - 2>&1); then
    echo "  + creato"
  elif grep -q 'already_exists' <<<"$out"; then
    echo "  = esiste già"
  else
    echo "  ! errore: $out" >&2
    return 1
  fi
}

echo "Repo: $REPO"

echo "== Etichette"
jq -c '.[]' "$GH_DIR/labels.json" | while read -r label; do
  echo "- $(jq -r .name <<<"$label")"
  post labels "$label"
done

echo "== Milestone"
jq -c '.[]' "$GH_DIR/milestones.json" | while read -r ms; do
  echo "- $(jq -r .title <<<"$ms")"
  post milestones "$(jq -c '{title, description, state: "open"}' <<<"$ms")"
done

if [[ $CREATE_ISSUES -eq 1 ]]; then
  echo "== Issue iniziali"
  milestones=$(gh api --paginate "repos/$REPO/milestones?state=all&per_page=100" \
    | jq -s 'add | map({key: .title, value: .number}) | from_entries')
  existing=$(gh api --paginate "repos/$REPO/issues?state=all&per_page=100" \
    | jq -s 'add | map(select(has("pull_request") | not) | .title)')

  jq -c '.[]' "$GH_DIR/initial_issues.json" | while read -r issue; do
    title=$(jq -r .title <<<"$issue")
    echo "- $title"
    if jq -e --arg t "$title" 'index($t) != null' <<<"$existing" >/dev/null; then
      echo "  = esiste già"
      continue
    fi
    body=$(jq -c --argjson ms "$milestones" \
      '{title, body, labels} + (if $ms[.milestone] then {milestone: $ms[.milestone]} else {} end)' \
      <<<"$issue")
    post issues "$body"
  done
fi

echo "Fatto."
