#!/usr/bin/env bash
# Before ANY push of a branch that rebuilt the doc3d people (library/3d/people/*.glb, 4-8 MB each): rewrite the branch so the .glb
# files appear ONCE, at its tip - every older generation of them is dropped from the branch's own commits (each rebuild otherwise adds
# ~55 MB of dead history to every member's clone).
#
#   bash tools/squash_people_glb.sh [base=origin/main]
#
# What it does: keeps a backup ref (refs/backup/<branch>-before-glb-squash, never pushed by a normal push), removes
# library/3d/people/*.glb from every commit in <base>..HEAD (git filter-branch --index-filter), then commits the current .glb files
# again on top ("doc3d people: the final built looks"). The commits in between then have no people .glb (only the tip is meant to be
# checked out). Check afterwards:  git rev-list --objects <base>..HEAD | git cat-file --batch-check | grep -c "\.glb"  (+ the sizes).
# Never merge an un-squashed branch that still carries the old .glb history (e.g. doc3d) into it again after this.
set -euo pipefail
base="${1:-origin/main}"
branch="$(git rev-parse --abbrev-ref HEAD)"
[ -z "$(git status --porcelain --untracked-files=no)" ] || { echo "commit or stash your changes first"; exit 1; }
tmp="$(mktemp -d)"
cp library/3d/people/*.glb "$tmp/"
git update-ref "refs/backup/${branch}-before-glb-squash" HEAD
FILTER_BRANCH_SQUELCH_WARNING=1 git filter-branch -f --index-filter \
  'git rm --cached --ignore-unmatch -q "library/3d/people/*.glb"' -- "${base}..HEAD"
cp "$tmp"/*.glb library/3d/people/
git add -f library/3d/people/*.glb
git -c user.name="${GIT_AUTHOR_NAME:-Papa Tahibou TALL}" -c user.email="${GIT_AUTHOR_EMAIL:-noreply@example.com}" commit -q -m "doc3d people: the final built looks (library/3d/people/*.glb, once in the branch history)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
rm -rf "$tmp"
git for-each-ref --format='%(refname)' refs/original/ | xargs -r -n1 git update-ref -d
echo "people .glb blobs in ${base}..HEAD:"
git rev-list --objects "${base}..HEAD" | git cat-file --batch-check='%(objecttype) %(objectname) %(objectsize) %(rest)' | grep "\.glb$" | awk '{n++; s+=$3} END {printf "  %d files, %.1f MB\n", n, s/1e6}'
echo "backup of the old history: refs/backup/${branch}-before-glb-squash (git update-ref -d it once the push is done)"
