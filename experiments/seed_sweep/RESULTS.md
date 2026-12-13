# Hypergraph IPC seed-size sweep

Matched Problems 5 and 6 mathematical objectives; authors’ original Julia code NOT executed.

## Setup
Fixed n=6000, m=30000, incidences=103593, cluster n=800, unique hyperedges rank 2..6; nested R sizes 12,24,48,96,192,384,768; epsilon=1 or 3/2; unit hyperedge benefits and vertex weights; three repeats.
IPC uses HPF continuation, global baseline uses Boost push-relabel with no contraction, local reconstruction follows authors’ ADHSG.jl local graph-expansion with Boost push-relabel (global input read completely).
## Results (median full-process ms)
|Mode|epsilon|R|density|IPC ms|Global repeated ms|Local reconstructed ms|Global/IPC|Local/IPC|max local nodes|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|5|1/1|12|0.500000|34.58|185.82|28.43|5.37|0.82|1980|
|5|1/1|24|0.500000|34.87|144.61|35.24|4.15|1.01|3123|
|5|1/1|48|0.800000|37.29|303.61|49.28|8.14|1.32|5267|
|5|1/1|96|1.294118|29.92|251.67|71.79|8.41|2.40|8999|
|5|1/1|192|2.284768|29.96|160.01|101.20|5.34|3.38|15145|
|5|1/1|384|5.653646|28.78|115.01|105.11|4.00|3.65|22480|
|5|1/1|768|20.913125|34.50|219.05|533.26|6.35|15.45|28182|
|5|3/2|12|0.500000|30.48|142.26|30.19|4.67|0.99|1980|
|5|3/2|24|0.500000|28.12|154.36|31.26|5.49|1.11|3116|
|5|3/2|48|0.800000|29.15|286.61|46.97|9.83|1.61|5267|
|5|3/2|96|1.294118|29.56|282.32|67.45|9.55|2.28|8999|
|5|3/2|192|2.284768|29.32|157.34|85.36|5.37|2.91|15145|
|5|3/2|384|5.653646|27.27|113.98|112.77|4.18|4.13|22480|
|5|3/2|768|20.516927|27.30|127.99|117.70|4.69|4.31|27960|
|6|1/1|12|0.500000|39.21|229.14|138.08|5.84|3.52|28395|
|6|1/1|24|0.500000|33.09|420.33|1027.86|12.70|31.07|35993|
|6|1/1|48|0.800000|39.33|397.61|379.77|10.11|9.66|28527|
|6|1/1|96|1.294118|40.82|470.05|526.67|11.51|12.90|28189|
|6|1/1|192|3.877771|30.82|251.94|334.10|8.17|10.84|28182|
|6|1/1|384|9.836063|31.40|218.12|411.36|6.95|13.10|28182|
|6|1/1|768|21.617792|29.19|227.42|496.12|7.79|17.00|28182|
|6|3/2|12|0.500000|34.91|154.79|29.11|4.43|0.83|1980|
|6|3/2|24|0.500000|32.94|151.61|30.43|4.60|0.92|3116|
|6|3/2|48|0.800000|32.61|314.33|47.90|9.64|1.47|5267|
|6|3/2|96|1.294118|39.33|328.36|70.46|8.35|1.79|8999|
|6|3/2|192|2.284768|30.74|178.21|111.68|5.80|3.63|15145|
|6|3/2|384|5.653646|32.53|127.41|112.26|3.92|3.45|22480|
|6|3/2|768|21.134187|35.04|244.48|666.42|6.98|19.02|28182|

## Validation
75 small random hypergraphs for each objective, 150 total, all three algorithms versus exact enumeration: 150/150 agree (precision tolerance). Every 28 large configuration gave same density across the three implementations.

## Huang comparison
Huang et al. WWW 2024 defines ordinary penalty epsilon deg(v)/2 and fractional penalty epsilon Σ(1/|e|), as verified against original ADHSG.jl and utils.jl. The objective is (e[S]-p(S))/|S|, matching our unit-weight experimental class.
Published Table 2 (unanchored, DIFFERENT experiments): Walmart DI 6.4s 9 iters vs BS 18.5s; Trivago DI 10.1s 10 vs 26.3s; Math SX DI 19.5s 8 vs 89.5s; Ask Ubuntu DI 2.6s 10 vs 8.7s; Amazon DI 2239s 10 vs 9333s. These timings do not support direct timing comparison.
Figure 3 uses different real-world hypergraphs and 100 random anchor sets of 200 nodes, varying epsilon, so its numeric runtime curves cannot be directly matched.
## Cautions
Local reconstruction differs from authors’ Julia: Boost push-relabel, different initialization, and full input reading. Local cut uses the full fractional degrees at active vertices from the original graph; using only restricted closure network was found incorrect on small instances and replaced.
For epsilon=1 mode6, local solver can expand almost globally, consistent with lack of proof of same strongly-local bound as Problem 5.
End-to-end process wall times median of three repeats, on a shared-cloud EPYC 9V74 (5 visible logical CPUs).

See summary.csv, trials.csv, validation.csv, charts, code and input instances.
