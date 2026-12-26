#!/bin/sh
# What the hints add. The programs that send them, three ways through ghossh:
#   guess  without their hints, so that its server has to guess
#   hints  with them
#   alone  with them, but without any help from its server: what a terminal could
#          do by itself, at the end of a plain ssh
# Usage: demo/hints.sh [app...]   Prints a table; the runs go to demo/out/hints.jsonl
set -u
root=$(cd "$(dirname "$0")/.." && pwd)
out=$root/demo/out; mkdir -p "$out/work"; cd "$out/work"
. "$root/demo/apps.sh"
[ $# -gt 0 ] || set -- emacs nvim pi js
: > "$out/hints.jsonl"
run() { # app way link
  prog=$1 flag=''
  case $2 in guess) prog=$1-plain ;; alone) flag=-alone ;; esac
  # shellcheck disable=SC2086
  timeout 150 "$root/bin/lagbench" -json -app "$1 $2" -edit $3 $flag -setup "$(setup "$prog")" -- "$root/demo/apps.sh" "$prog" \
    >> "$out/hints.jsonl" 2>> "$out/errors.log" || echo "failed: $1 $2 $3" >&2
}
jobs=""
for app in "$@"; do
  (
  for link in "-rtt 150ms" "-rtt 400ms -jitter 50ms -loss 0.05"; do
    for _ in $(seq "${REPEAT:-3}"); do
      for way in guess hints alone; do
        [ "$app $way" = "js guess" ] || run "$app" "$way" "$link" # it always sends them
      done
    done
  done
  ) & jobs="$jobs $!"
done
# shellcheck disable=SC2086
wait $jobs
python3 - "$out/hints.jsonl" <<'P'
import json, sys
from collections import defaultdict
runs = defaultdict(list)
for line in open(sys.argv[1]):
    r = json.loads(line)
    app, way = r["app"].split()
    runs[app, f"{r['rtt_ms']:.0f} ms" + (f", {r['loss']:.0%} loss" if r["loss"] else ""), way].append(r)
def share(rs, pre):
    keys = sum(r[pre + "keys"] for r in rs)
    return f"{sum(x <= 16 for r in rs for x in r.get(pre + 'latencies_ms') or []) / keys:.0%}" if keys else "–"
print("| Program | Link | guess | hints | hints, no server | edits: guess | hints | hints, no server |")
print("|---|---|" + "---:|" * 6)
for app, link in sorted({k[:2] for k in runs}):
    print(f"| {app} | {link} | " + " | ".join(share(runs[app, link, w], p) for p in ("", "edit_") for w in ("guess", "hints", "alone")) + " |")
for k, rs in runs.items():
    if back := sum(r["taken_back"] for r in rs): print(*k, "taken back", back, "times", file=sys.stderr)
    if bad := sum(not r["ends_right"] for r in rs): print(*k, "wrong at the end in", bad, file=sys.stderr)
P
