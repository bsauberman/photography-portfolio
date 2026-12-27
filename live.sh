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
sheets() { python3 _tools/export.py >/dev/null 2>&1 || echo "Could not write _trackers-data"; }   # his private spreadsheets
sheets
(
  while sleep 10; do
    git fetch -q origin "+refs/heads/$BRANCH:refs/remotes/origin/$BRANCH" 2>/dev/null || continue
    [ "$(git rev-list --count "HEAD..origin/$BRANCH")" = 0 ] && continue
    [ "$(git branch --show-current)" = "$BRANCH" ] || continue
    git merge -q --ff-only "origin/$BRANCH" && echo "Updated: $(git log -1 --format=%s). Refresh the page." && sheets
  done
) &
PULL=$!
trap 'kill $PULL 2>/dev/null' EXIT
echo "http://localhost:$PORT  (ctrl-C to stop)"
# like python3 -m http.server, but tells the browser to check for a newer copy every time
python3 - "$PORT" <<'PY'
import sys, http.server as h
class NoCache(h.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache'); super().end_headers()
    def log_message(self, *a): pass
h.ThreadingHTTPServer.request_queue_size = 128      # the default 5 drops images on busy pages
try: h.ThreadingHTTPServer(('', int(sys.argv[1])), NoCache).serve_forever()
except KeyboardInterrupt: pass
except OSError: sys.exit('Port %s is already in use. Another preview is still running: close it, then run live.sh again.' % sys.argv[1])
PY
