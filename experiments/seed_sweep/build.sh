#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p bin
gcc -O3 -std=gnu11 src/IPC-Hypergraph.c -lm -o bin/IPC-Hypergraph
g++ -O3 -std=c++17 -DNDEBUG src/INC-NO-NEST-Hypergraph.cpp -o bin/INC-NO-NEST-Hypergraph
g++ -O3 -std=c++17 -DNDEBUG src/INC-LOCAL-Hypergraph.cpp -o bin/INC-LOCAL-Hypergraph
printf "Compiled all three hypergraph solvers.\n"
