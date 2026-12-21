# RouteWise: delivery route optimisation

Solves a capacitated vehicle routing problem (CVRP) and compares a nearest-neighbour heuristic with Google OR-Tools (guided local search) in a Streamlit dashboard.

## Run
    pip install -r requirements.txt
    streamlit run app.py
    python benchmark.py   # writes results.csv
    python -m pytest

## Results
20 synthetic scenarios, 30 customers, capacity 40, 3 s time limit:

| Method | Mean distance (km) |
|---|---|
| Nearest neighbour | 489.2 |
| OR-Tools | 355.9 |

Mean saving per scenario 26.9% (range 17.4% to 37.5%); Wilcoxon signed-rank p < 0.001.
Time-limited search can vary slightly between machines.

## Method
OR-Tools starts from the nearest-neighbour routes and may use no more vans than the baseline.

## Limitations
Synthetic data; straight-line rather than road distances; one depot; no time windows, inventory levels or driver hours.
