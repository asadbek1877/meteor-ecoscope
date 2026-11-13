#!/usr/bin/env bash
# Removes the Telegram bot token that was committed by mistake (local only, never pushed).
# What it deletes, in 4 local git repos (two working clones and their backups):
#   - outer clone + its backup: local branch "asadbek" (2 unpushed commits) and stash@{0}
#   - inner clone: local branch "outer-bot-work" (a copy made during the folder clean-up)
#   - all four: reflog history, then git gc --prune=now
# Everything else in those commits/stash was already saved without the token in
#   D:\nasa\backup-meteor-2026-11-13\_token-commits-without-token
# Other dangling commits (118ea58, 6a5caef, bd479bd, 3b11852) are protected under refs/keep/*.
# This cannot be undone. The token itself stays valid until you revoke it in @BotFather.
set -euo pipefail
I=/d/nasa/meteor-field-shift/meteor-field-shift
O=/d/nasa/meteor-field-shift
B=/d/nasa/backup-meteor-2026-11-13

cd "$I"
T=$(git show "outer-bot-work:.env.example" | sed -n 's/^BOT_TOKEN=//p')
[ ${#T} -eq 46 ] || { echo "could not read the token, stopping"; exit 1; }

cd "$O"; git branch -D asadbek; git stash drop "stash@{0}"
cd "$B"; git branch -D asadbek; git stash drop "stash@{0}"
cd "$I"; git branch -D outer-bot-work

for R in "$O" "$B" "$I" "$B/meteor-field-shift"; do
  cd "$R"; git reflog expire --expire=now --all; git gc --prune=now --quiet; echo "cleaned: $R"
done

for R in "$O" "$B" "$I" "$B/meteor-field-shift"; do
  cd "$R"; n=0; u=0
  for c in $(git rev-list --all); do git grep -q -F "$T" "$c" 2>/dev/null && n=$((n+1)); done
  for o in $(git fsck --unreachable --no-reflogs 2>/dev/null | awk '{print $3}'); do git cat-file -p "$o" 2>/dev/null | grep -q -F "$T" && u=$((u+1)); done
  echo "check $R: commits with token=$n, loose objects with token=$u (both should be 0)"
done
