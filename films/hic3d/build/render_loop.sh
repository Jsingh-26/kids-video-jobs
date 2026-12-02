#!/bin/bash
# keep relaunching render.py in short batches until every frame of the shard exists
OUT=$1; SHARD=$2; RES=${3:-540}; SPP=${4:-6}; STEP=${5:-2}
cd "$(dirname "$0")"
K=${SHARD%/*}; N=${SHARD#*/}
missing() { python3 -c "
import os; fr=[f for f in range(0,3240,$STEP)][$K::$N]; print(sum(not os.path.exists(os.path.join('$OUT', f'f{f:05d}.png')) for f in fr))"; }
while [ "$(missing)" != "0" ]; do
  python3 render.py "$OUT" 0 3240 $STEP $RES $SPP $SHARD --max 120 2>&1 | grep -E "frames,|done|Error|EXC" | tail -2
done
echo "SHARD $SHARD COMPLETE"
