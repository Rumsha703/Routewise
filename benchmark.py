"""Compare both methods on 20 seeded scenarios."""
import pandas as pd
from scipy.stats import wilcoxon

from routing import make_problem, nearest_neighbour, ortools_routes, total_km

rows = []
for seed in range(20):
    p = make_problem(seed=seed)
    base = total_km(p, nearest_neighbour(p))
    best = total_km(p, ortools_routes(p, seconds=3))
    rows.append((seed, base, best, 100 * (base - best) / base))

df = pd.DataFrame(rows, columns=["seed", "baseline_km", "ortools_km", "saving_pct"])
df.to_csv("results.csv", index=False)
print(df.describe().round(2))
print("Wilcoxon signed-rank p =", wilcoxon(df.baseline_km, df.ortools_km).pvalue)
