#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p bin
gcc -O3 -std=gnu11 -DNDEBUG src/IPC-Hypergraph.c -lm -o bin/IPC-Hypergraph
gcc -O3 -std=gnu11 -DNDEBUG src/IPC-Hypergraph-wideLCM.c -lm -o bin/IPC-Hypergraph-wideLCM
g++ -O3 -std=c++17 -DNDEBUG src/INC-JULIA-GADGET.cpp -o bin/INC-JULIA-GADGET
g++ -O3 -std=c++17 -DNDEBUG src/INC-JULIA-GADGET-TABLE2.cpp -o bin/INC-JULIA-GADGET-TABLE2
g++ -O3 -std=c++17 -DNDEBUG src/INC-DIRECT-CLOSURE-FLOAT.cpp -o bin/INC-DIRECT-CLOSURE-FLOAT
printf 'Built 5 reproducibility solvers.\n'
