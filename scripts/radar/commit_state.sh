#!/usr/bin/env bash
# Runs a radar step against the state branch and pushes it, retrying on a concurrent
# push. Each attempt starts again from the remote branch; the steps are idempotent.
#   scripts/radar/commit_state.sh BRANCH "commit message" 'node scripts/radar/run.cjs collect "$STATE"'
set -euo pipefail
BRANCH="$1"; MSG="$2"; CMD="$3"
export STATE="$PWD/.radar-state"
git config user.name "nexora-radar-bot"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
for attempt in 1 2 3 4 5; do
  git worktree remove --force "$STATE" 2>/dev/null || rm -rf "$STATE"
  git worktree prune
  if git fetch -q --depth 5 origin "$BRANCH" 2>/dev/null; then
    git worktree add -q --detach "$STATE" FETCH_HEAD
  else
    # First run of a new state branch: seed it from the production checkpoint.
    git fetch -q --depth 1 origin nexora-radar-state
    git worktree add -q --detach "$STATE" FETCH_HEAD
  fi
  FAILED=0; bash -c "$CMD" || FAILED=1   # a failed review still records its failure flag
  git -C "$STATE" add radar
  if git -C "$STATE" diff --cached --quiet; then echo "nothing to commit"; exit $FAILED; fi
  git -C "$STATE" commit -q -m "$MSG"
  if git -C "$STATE" push -q origin "HEAD:refs/heads/$BRANCH"; then exit $FAILED; fi
  # The other radar job writes different files: replay this commit on top of it.
  for replay in 1 2 3; do
    sleep $((replay * 3))
    git -C "$STATE" fetch -q --depth 5 origin "$BRANCH" || break
    git -C "$STATE" rebase -q FETCH_HEAD || { git -C "$STATE" rebase --abort; break; }
    if git -C "$STATE" push -q origin "HEAD:refs/heads/$BRANCH"; then exit $FAILED; fi
  done
  echo "push conflict, full retry $attempt"; sleep $((attempt * 7))
done
exit 1
