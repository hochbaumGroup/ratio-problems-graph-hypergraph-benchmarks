# THIRD_PARTY_SOFTWARE.md
# Third-party software attribution

## IPC and HPF

The IPC implementations used in these experiments are based on Version 1.0 of the publicly available Berkeley IPC software, including adaptations for hypergraphs.

Official software distribution:
https://riot.ieor.berkeley.edu/Applications/Densest_subgraph/densest-subgraph.html

The original 2024 UC Regents copyright and license notices are retained. These implementations are not relicensed under the MIT license adopted for original 2026 contributions.

## Huang–Gleich–Veldt reference software

The Julia reference files in `experiments/real/src/REFERENCE_*.jl` originate from the software accompanying:

Yufan Huang, David F. Gleich, and Nate Veldt. *Densest Subhypergraph: Negative Supermodular Functions and Strongly Localized Methods*. WWW 2024.

Upstream repository:
https://github.com/luotuoqingshan/local-DSHG

Copyright (c) 2023 Yufan Huang.

The accompanying MIT license is retained in `experiments/real/src/JULIA_LICENSE.txt`. The exact upstream commit corresponding to the archived reference files was not recorded.

The C++ comparison implementations were reconstructed for the present experimental study with reference to the published algorithms and associated graph constructions. The reported benchmark timings are not measurements of the original HGV Julia executable. Existing copyright and license notices are retained.

## Boost Graph Library

The C++ iterative and local min-cut implementations use the Boost Graph Library push–relabel maximum-flow implementation as an external dependency.

https://www.boost.org/

Boost is distributed under the Boost Software License, Version 1.0:

https://www.boost.org/LICENSE_1_0.txt

## License scope

This repository contains components governed by different licenses. No repository-wide license supersedes the original third-party copyright and license notices. See `COMPONENT_LICENSES.md` for the applicable component-specific terms.