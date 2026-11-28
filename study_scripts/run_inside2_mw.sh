B=/data/user/user/panel; T=/scratch/user/panel
export OMNIGENT_BIN=$T/ctools/omnivenv/bin/omnigent PIP_DISABLE_PIP_VERSION_CHECK=1 PIP_CACHE_DIR=/tmp/pipcache OMNIGENT_PER_TURN_TIMEOUT_S=3600
PORT=${PORT:-6767}; URL=http://127.0.0.1:$PORT; JOBTAG=${SLURM_JOB_ID:-x}; mkdir -p $T/runs $T/engines $T/test $T/logs
E=${TMPDIR:-$T}/engines; rm -rf $E && cp -R $B/engines $E;
[ -d $T/test/start ] || cp -R $B/test/start $T/test/; cp $B/test/dyn_arm_mw.py $T/test/
ENG=$E/panel; export CYCLECHECK_PY=$E/lg-evidence/cyclecheck.py
S=$T/test/start/work
if [ ! -x $S/.venv/bin/python ]; then
  python3 -m venv $S/.venv && $S/.venv/bin/pip install -q $(grep -v '^#' $B/test/first_draft_python_packages.txt) 2>&1 | tail -3
fi
$S/.venv/bin/python -c "import pandas, numpy; print('first-draft env ok: pandas', pandas.__version__)"
up() { curl -fsS -o /dev/null -m 3 $URL/health 2>/dev/null || curl -fsS -o /dev/null -m 3 $URL/ 2>/dev/null; }
omnigent server --port $PORT --no-open > $T/logs/omni-server-$JOBTAG.log 2>&1 & SERVER_PID=$!
for _ in $(seq 60); do up && break; sleep 1; done; up || { echo "SERVER DID NOT START"; tail -5 $T/logs/omni-server-$JOBTAG.log; exit 1; }
omnigent host --server $URL --background --no-open --non-interactive > $T/logs/omni-host-$JOBTAG.log 2>&1
for _ in $(seq 60); do omnigent host status 2>/dev/null | grep -q host=online && break; sleep 1; done
omnigent host status 2>&1 | head -3
omnigent host status 2>/dev/null | grep -q host=online || { echo "HOST NOT ONLINE"; tail -5 $T/logs/omni-host-$JOBTAG.log; kill $SERVER_PID; exit 1; }
echo "== live check $(date +%T)"; mkdir -p ${TMPDIR:-/tmp}/smoke && cd ${TMPDIR:-/tmp}/smoke
timeout 240 omnigent run $ENG/observe/anchor_writer --server $URL --prompt "Reply with the single word ok and do nothing else." 2>&1 | tail -4 | cut -c1-200
echo "== runs $(date +%T)"
for r in "$@"; do
  d=$T/runs/$r; [ -e $d ] && { echo "$r exists, skipped"; continue; }
  st=${START:-$T/test/start}; case $r in TY-*) t=${r#TY-}; st=$T/test/types/${t%%-*};; esac
  cp -R $st $d
  [ "${ARM:-D}" = F ] && rm -rf $d/work/agentloop $d/work/scripts $d/work/selfstop.txt $d/work/.venv $d/work.observe
  i=0; for p in ${PEERS//:/ }; do i=$((i+1)); pv=$d/work.peers/p$i/work/agentloop/versions
    mkdir -p $pv && cp -R $T/runs/$p/work/agentloop/versions/v1 $pv/; done
  ex=; case $r in *@*) ex=$B/test/roles_${r##*@}.json;; ML*) ex=$B/test/roles_luna_j.json;; MT*) ex=$B/test/roles_terra_j.json;; *__*) ex=$B/test/roles_${r%%__*}.json;; esac
  [ -n "$ex" ] && [ -e $d/work.observe/executor.json ] && mv $d/work.observe/executor.json $d/executor.json.sonnet-only
  ENGINE=$ENG MAXC=${MAXC:-2} EXECUTOR=$ex $T/ctools/lgvenv/bin/python $T/test/dyn_arm_mw.py ${ARM:-D} $d/work > $d.out 2>&1 & PIDS="$PIDS $!"
done
[ -n "$PIDS" ] && wait $PIDS
for r in "$@"; do echo "$r: $(tail -1 $T/runs/$r.out | cut -c1-150)"; done
mkdir -p $B/results; cd $T/runs && for r in "$@"; do tar -czf $B/results/$r.tgz --exclude 'data' --exclude '.venv' --exclude 'bundle' $r $r.out; done
omnigent host stop --server $URL > /dev/null 2>&1; kill $SERVER_PID 2>/dev/null
echo "JOB-DONE $(date +%T)"
