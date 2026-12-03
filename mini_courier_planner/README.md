# Mini-Courier Planner
**Capstone – Design & Analysis of Algorithms (ETCCDA302), K.R. Mangalam University**

Given a list of parcels and a road network, the planner (1) sorts parcels by urgency,
(2) packs each van trip optimally with 0/1 Knapsack DP, (3) finds shortest road paths with
Dijkstra, (4) orders the stops with Nearest-Neighbour TSP, and (5) benchmarks every step.

## Project structure
```
main.py              CLI demo (full pipeline + printed trace)
benchmark.py         Phase 4: runtimes -> results/*.csv and results/*.png
courier/
  models.py          Parcel dataclass, CSV loaders, random data generators
  sorting.py         Merge sort (main), Quick sort, Insertion sort (comparison)
  knapsack.py        0/1 Knapsack DP, greedy, brute force (test oracle), multi-trip planner
  graph.py           Dijkstra, Nearest-Neighbour TSP, brute-force TSP, path expansion
  planner.py         Integrates all steps and times each one
data/                sample_* (15 parcels, 12 nodes) and large_* (200 parcels, 60 nodes)
tests/test_all.py    13 unit tests
results/             benchmark CSVs, 4 runtime charts, saved program outputs
docs/REPORT.md       Full report (also REPORT.docx)
docs/screenshots/    Terminal screenshots
```

## How to run (Python 3.8+; only `matplotlib` needed, and only for benchmark.py)
```bash
pip install matplotlib
python main.py                                   # sample dataset, capacity 50 kg
python main.py --show-dp                         # also print the DP table
python main.py --dataset large --capacity 100    # larger dataset
python main.py --parcels my_parcels.csv --graph my_graph.csv --capacity 60
python -m unittest discover -s tests -v          # run tests
python benchmark.py                              # regenerate charts and CSVs
```

### Input formats
`parcels.csv`: `pid,dest,weight,priority,deadline` (weight kg, priority 1-10, deadline hours)
`graph.csv`: `u,v,distance` (undirected edge list, node 0 = depot)
