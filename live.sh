#!/bin/bash
# Local preview that keeps up with a cloud session: serves the site and pulls the
# session's branch every 10 seconds. Refresh the browser to see an update.
# Never touches main. Usage: ./live.sh [branch] [port]
cd "$(dirname "$0")" || exit 1
BRANCH="${1:-main-26008u}"
PORT="${2:-8000}"
[ "$BRANCH" = main ] && { echo "live.sh is for preview branches, not main"; exit 1; }
git fetch -q origin "+refs/heads/$BRANCH:refs/remotes/origin/$BRANCH" || exit 1
git switch -q "$BRANCH" 2>/dev/null || git switch -q -c "$BRANCH" "origin/$BRANCH" || exit 1
git merge -q --ff-only "origin/$BRANCH" || exit 1
(
  while sleep 10; do
    git fetch -q origin "+refs/heads/$BRANCH:refs/remotes/origin/$BRANCH" 2>/dev/null || continue
    [ "$(git rev-list --count "HEAD..origin/$BRANCH")" = 0 ] && continue
    [ "$(git branch --show-current)" = "$BRANCH" ] || continue
    git merge -q --ff-only "origin/$BRANCH" && echo "Updated: $(git log -1 --format=%s). Refresh the page."
  done
) &
PULL=$!
trap 'kill $PULL 2>/dev/null' EXIT
echo "http://localhost:$PORT  (ctrl-C to stop)"
python3 -m http.server "$PORT"
