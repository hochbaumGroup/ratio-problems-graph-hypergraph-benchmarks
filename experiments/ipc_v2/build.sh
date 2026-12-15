#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
mkdir -p experiments/ipc_v2/work/bin
gcc -O4 -DFAST_IO experiments/qkp/Incremental-parametric-hpf-for-densest-subgraph-main/src/1.0/IPC-DSP.c  -o experiments/ipc_v2/work/bin/graph1
gcc -O4 -DFAST_IO experiments/ipc_v2/src/graph/IPC-DSP.c  -o experiments/ipc_v2/work/bin/graph2
gcc -O3 -std=gnu11 experiments/hypergraphs/src/IPC-Hypergraph.c -lm -o experiments/ipc_v2/work/bin/sel1
gcc -O3 -std=gnu11 -DNDEBUG experiments/real/src/IPC-Hypergraph-wideLCM.c -lm -o experiments/ipc_v2/work/bin/wide1
gcc -O3 -std=gnu11 -Wall -Wextra experiments/ipc_v2/src/hypergraph/IPC-Hypergraph-v2.c -lm -o experiments/ipc_v2/work/bin/hyper2
g++ -O3 -DNDEBUG -std=c++17 experiments/qkp/src/inc_no_nest_compact_problem7.cpp  -o experiments/ipc_v2/work/bin/graphIMC
g++ -O3 -DNDEBUG -std=c++17 experiments/seed_sweep/src/INC-NO-NEST-Hypergraph.cpp  -o experiments/ipc_v2/work/bin/selIMC
g++ -O3 -DNDEBUG -std=c++17 experiments/seed_sweep/src/INC-LOCAL-Hypergraph.cpp  -o experiments/ipc_v2/work/bin/LMC
gcc -O3 -std=gnu11 -DNDEBUG experiments/trivago_hy_hgv/src/IPC-Hybrid.c -lm -o experiments/ipc_v2/work/bin/hy1
gcc -O3 -std=gnu11 -DNDEBUG experiments/trivago_hy_hgv/src/IPC-Gadget.c -lm -o experiments/ipc_v2/work/bin/hgv1
gcc -O3 -std=gnu11 -DNDEBUG experiments/trivago_hy_hgv/src/IPC-Hybrid-P6-Approx.c -lm -o experiments/ipc_v2/work/bin/hy6_1
g++ -O3 -DNDEBUG -std=c++17 experiments/trivago_hy_hgv/src/INC-Compare.cpp  -o experiments/ipc_v2/work/bin/trivIMC
g++ -O3 -DNDEBUG -std=c++17 experiments/real/src/INC-JULIA-GADGET.cpp  -o experiments/ipc_v2/work/bin/realIMC
