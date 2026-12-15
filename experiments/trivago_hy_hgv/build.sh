#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
gcc -O3 -std=gnu11 -DNDEBUG src/IPC-Hybrid.c -lm -o IPC-Hybrid
gcc -O3 -std=gnu11 -DNDEBUG src/IPC-Gadget.c -lm -o IPC-Gadget-Approx
gcc -O3 -std=gnu11 -DNDEBUG src/IPC-Hybrid-P6-Approx.c -lm -o IPC-Hybrid-P6-Approx
g++ -O3 -std=c++17 -DNDEBUG src/INC-Compare.cpp -o INC-Compare
mkdir -p logs
