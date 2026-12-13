#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p bin
# Respect the UC Regents license shipped beside the IPC source.
gcc -O4 -DFAST_IO -o bin/IPC-DSP src/original_ipc/IPC-DSP.c
g++ -O3 -DNDEBUG -std=c++17 -o bin/inc_no_nest_compact_problem7 src/reconstructed_inc/inc_no_nest_compact_problem7.cpp
printf 'Compiled both solvers.\n'
