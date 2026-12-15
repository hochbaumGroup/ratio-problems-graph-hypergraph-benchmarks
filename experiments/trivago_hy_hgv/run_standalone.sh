#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
gcc -O3 -std=gnu11 -DNDEBUG src/IPC-Hybrid.c -lm -o IPC-Hybrid
gcc -O3 -std=gnu11 -DNDEBUG src/IPC-Gadget.c -lm -o IPC-Gadget-Approx
g++ -O3 -std=c++17 -DNDEBUG src/INC-Compare.cpp -o INC-Compare
F=instances/mode5_eps1_4_seed200.txt
./IPC-Hybrid --accuracy 6 < "$F" | tail -3
./IPC-Gadget-Approx --accuracy 2 < "$F" | tail -3
./INC-Compare --network hybrid < "$F"
./INC-Compare --network gadget < "$F"
