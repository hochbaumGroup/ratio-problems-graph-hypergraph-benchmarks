#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
mkdir -p Incremental-parametric-hpf-for-densest-subgraph-main/bin
gcc -O4 -g -DFAST_IO -o Incremental-parametric-hpf-for-densest-subgraph-main/bin/IPC-DSP Incremental-parametric-hpf-for-densest-subgraph-main/src/1.0/IPC-DSP.c
g++ -O3 -DNDEBUG -std=c++17 -o inc_no_nest_compact_problem7 src/inc_no_nest_compact_problem7.cpp
printf 'Built IPC and INC-NO-NEST-COMPACT binaries.\n'
