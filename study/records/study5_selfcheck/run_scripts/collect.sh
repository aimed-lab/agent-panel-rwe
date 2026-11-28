#!/bin/bash
# usage: collect.sh     Copies the per-run records of plan section 10 from the cluster into runs/<run name>/ (read-only on the cluster).
# Copies only named record files; nothing named like label, key, gold or private. Prints file names only, never contents.
D="[home]/PANEL/additional runs/matched_worker"; R="$D/runs"; T=[run root]
while IFS=$'\t' read -r k g r job rest; do
  mkdir -p "$R/$r"
  rsync -a -m --prune-empty-dirs \
    --include='/work/' --include='/work/engine.log' --include='/work/selection.json' \
    --include='/work/panel/' --include='/work/panel/versions/' --include='/work/panel/versions/v*/' --include='/work/panel/versions/v*/flagged_rows.csv' \
    --include='/work.observe/' --include='/work.observe/cost.json' --include='/work.observe/sessions.jsonl' --include='/work.observe/adopted.json' \
    --include='/work.observe/gate_seal.json' --include='/work.observe/lineage.json' --include='/work.observe/sealed/' --include='/work.observe/sealed/v*.json' \
    --exclude='*' "cluster:$T/runs/$r/" "$R/$r/" || { echo "ssh/rsync failed at $r"; exit 1; }
  rsync -a "cluster:$T/runs/$r.out" "$R/$r/run.out" && rsync -a "cluster:$T/logs/run-$job.log" "$R/$r/job-$job.log" || { echo "ssh/rsync failed at $r"; exit 1; }
  echo "$r: $(cd "$R/$r" && find . -type f | wc -l | tr -d ' ') files"
done < "$R/jobs.tsv"
