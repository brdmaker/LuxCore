#!/usr/bin/env bash
# Copy .claude/skills of this checkout into skills/ on the newest luxcore-cli-<date> branch
# and push it, so fetching that one branch gives the binary AND the current skills/scripts.
# Run from a clean checkout of the source branch, after pushing the skill change itself.
# Usage: publish_skills_snapshot.sh [branch]      (default: newest origin/luxcore-cli-*)
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
cd "$repo"
if [ -n "$(git status --porcelain -- .claude/skills)" ]; then
  echo "commit .claude/skills first (uncommitted changes)" >&2; exit 1
fi
git fetch -q origin 'refs/heads/luxcore-cli-*:refs/remotes/origin/luxcore-cli-*'
br=${1:-$(git branch -r --list 'origin/luxcore-cli-*' | sort | tail -1 | tr -d ' ' | sed 's#^origin/##')}
[ -n "$br" ] || { echo "no luxcore-cli-* branch on origin" >&2; exit 1; }
src=$(git rev-parse --short HEAD)
wt=$(mktemp -d)
trap 'git worktree remove --force "$wt" >/dev/null 2>&1 || true' EXIT
git worktree add -q --detach "$wt" "origin/$br"
rm -rf "$wt/skills"
mkdir -p "$wt/skills"
cp -r .claude/skills/. "$wt/skills/"
find "$wt/skills" -name __pycache__ -prune -exec rm -rf {} +
cd "$wt"
git add -A skills
if git diff --cached --quiet; then
  echo "$br: skills snapshot already current ($src)"; exit 0
fi
git commit -q -m "Refresh skills snapshot from $(git -C "$repo" rev-parse --abbrev-ref HEAD) $src"
git push -q origin "HEAD:refs/heads/$br"
echo "$br: skills snapshot updated to $src"
