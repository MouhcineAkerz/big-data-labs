#!/usr/bin/env bash
# Simule un job Hadoop Streaming en local : map | sort | reduce
# Usage : ./run_local.sh [mapper.py] [reducer.py]
set -euo pipefail
cd "$(dirname "$0")"
MAPPER=${1:-mapper.py}
REDUCER=${2:-reducer.py}
python3 "mapreduce/$MAPPER" < data/purchases.txt | sort | python3 "mapreduce/$REDUCER"
