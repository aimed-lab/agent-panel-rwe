#!/bin/bash
# usage: drive_pairs.sh <first pair> <last pair>     Submits pairs one after another as the locked plan says (section 6),
# checks the stop conditions (section 8) between pairs, and pauses on anything unusual. No reruns, no replacements.
D="[home]/PANEL/additional runs/matched_worker"
LOCK="$D/PLAN_matched_worker_2026-11-27.sha256"; R="$D/runs"; LOG="$R/driver.log"; T=[run root]
say()  { echo "$(date '+%F %T') $*" >> "$LOG"; }
stop() { say "STOP before/after pair $k: $*"; exit 1; }
rs()   { ssh -o BatchMode=yes -o ConnectTimeout=30 cluster "$@"; }
verify() {   # every cluster checksum of the lock file, same method
  exp=$(grep -v '^#' "$LOCK" | grep -E '  (TREE )?/' | sort)
  files=$(echo "$exp" | grep -v ' TREE ' | awk '{print $2}' | tr '\n' ' '); trees=$(echo "$exp" | grep ' TREE ' | awk '{print $3}' | tr '\n' ' ')
  got=$(rs "sha256sum $files; for d in $trees; do h=\$(cd \$d && find . -type f | grep -viE 'label|key|gold|private' | LC_ALL=C sort | xargs -d '\n' sha256sum | sha256sum | cut -d' ' -f1); echo \"\$h  TREE \$d\"; done" | sort) || return 2
  [ "$exp" = "$got" ]
}
for k in $(seq -w "$1" "$2"); do
  k=$(printf %02d "$((10#$k))"); a=TY-hab1-mwa$k; b=TY-hab1-mwb$k
  verify; v=$?; [ $v = 2 ] && stop "ssh failed at checksum check"; [ $v = 0 ] || stop "cluster checksums differ from the lock file"
  say "pair $k: checksums equal the lock file (13 lines)"
  q=$(rs "squeue -u \$USER -h -o '%i %j %T' ; ls -d $T/runs/$a $T/runs/$b $T/runs/$a.out $T/runs/$b.out 2>/dev/null | sed 's/^/EXISTS /'") || stop "ssh failed at squeue"
  say "pair $k: queue before: $(echo "$q" | tr '\n' ';')"
  echo "$q" | grep -q -e EXISTS -e ' mw[AB]' && stop "a run folder or mw job already exists"
  s=$(rs "cd $T && sbatch --job-name=mwA$k --partition=short --time=06:00:00 --export=ALL,ENTER=enter_job_api.sh,ARM=N,MAXC=2 run2.sbatch $a && sbatch --job-name=mwB$k --partition=short --time=06:00:00 --export=ALL,ENTER=enter_job_api.sh,ARM=B,MAXC=2 run2_mw.sbatch $b"); rc=$?
  ja=$(echo "$s" | awk '/Submitted batch job/{print $4}' | sed -n 1p); jb=$(echo "$s" | awk '/Submitted batch job/{print $4}' | sed -n 2p)
  say "pair $k: submitted A=$ja B=$jb (ssh rc=$rc)"
  [ -n "$ja" ] && [ -n "$jb" ] || stop "submission did not return two job ids: $s"
  sshfail=0
  while :; do
    sleep 60
    st=$(rs "sacct -X -n -P -j $ja,$jb -o JobID,JobName,State,Start,End,Elapsed,NodeList") || { sshfail=1; say "pair $k: ssh failed while waiting"; continue; }
    [ "$(echo "$st" | grep -c .)" = 2 ] || continue
    echo "$st" | grep -qE 'PENDING|RUNNING|COMPLETING|CONFIGURING|REQUEUED|SUSPENDED|RESIZING' || break
  done
  say "pair $k: ended: $(echo "$st" | tr '\n' ';')"
  c=$(rs "python3 - $a $ja $b $jb" < "$D/run_scripts/check_pair.py") || stop "ssh failed at the pair check"
  echo "$c" | sed "s/^/$(date '+%F %T') pair $k: /" >> "$LOG"
  for x in "A $a $ja" "B $b $jb"; do set -- $x
    echo -e "$k\t$1\t$2\t$3\t$(echo "$st" | grep "^$3|" | cut -d'|' -f3-7 | tr '|' '\t')\t$(echo "$c" | awk -v r=$2 '$1=="COST"&&$2==r{print $3}')" >> "$R/jobs.tsv"; done
  [ $sshfail = 1 ] && stop "ssh failed during the pair"
  [ "$(echo "$st" | grep -c '|COMPLETED|')" = 2 ] || stop "a job did not end COMPLETED"
  echo "$c" | grep -q '^FLAG' && stop "flag raised (see lines above)"
done
say "ALL REQUESTED PAIRS DONE"
