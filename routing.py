"""Capacitated vehicle routing: nearest-neighbour baseline vs OR-Tools."""
from dataclasses import dataclass
from math import asin, cos, radians, sin, sqrt
import random

from ortools.constraint_solver import pywrapcp, routing_enums_pb2

DEPOT = (51.319, -0.559)  # Woking, UK (illustrative)


@dataclass(frozen=True)
class Problem:
    points: list    # (lat, lon); index 0 is the depot
    demands: list   # units per stop; depot is 0
    capacity: int   # units per vehicle


def make_problem(customers=30, capacity=40, seed=0):
    """Random synthetic customers around the depot."""
    if capacity < 10:
        raise ValueError("capacity must be at least 10, the largest demand")
    rng = random.Random(seed)
    points = [DEPOT] + [
        (DEPOT[0] + rng.uniform(-0.25, 0.25), DEPOT[1] + rng.uniform(-0.4, 0.4))
        for _ in range(customers)
    ]
    return Problem(points, [0] + [rng.randint(1, 10) for _ in range(customers)], capacity)


def metres(a, b):
    """Straight-line (haversine) distance, not road distance."""
    la1, lo1, la2, lo2 = map(radians, (*a, *b))
    h = sin((la2 - la1) / 2) ** 2 + cos(la1) * cos(la2) * sin((lo2 - lo1) / 2) ** 2
    return round(2 * 6_371_000 * asin(sqrt(h)))


def distance_matrix(p):
    return [[metres(a, b) for b in p.points] for a in p.points]


def total_km(p, routes):
    d = distance_matrix(p)
    return sum(d[a][b] for r in routes for a, b in zip([0] + r, r + [0])) / 1000


def nearest_neighbour(p):
    """Drive to the closest stop that still fits; start a new van when none does."""
    d = distance_matrix(p)
    left, routes = set(range(1, len(p.points))), []
    while left:
        route, here, load = [], 0, 0
        while fits := [i for i in left if load + p.demands[i] <= p.capacity]:
            here = min(fits, key=lambda i: (d[here][i], i))
            route.append(here)
            load += p.demands[here]
            left.remove(here)
        routes.append(route)
    return routes


def ortools_routes(p, seconds=5):
    """Guided local search, starting from the baseline and using no more vans."""
    d = distance_matrix(p)
    start = nearest_neighbour(p)
    manager = pywrapcp.RoutingIndexManager(len(p.points), len(start), 0)
    model = pywrapcp.RoutingModel(manager)
    transit = model.RegisterTransitCallback(
        lambda i, j: d[manager.IndexToNode(i)][manager.IndexToNode(j)])
    model.SetArcCostEvaluatorOfAllVehicles(transit)
    demand = model.RegisterUnaryTransitCallback(
        lambda i: p.demands[manager.IndexToNode(i)])
    model.AddDimensionWithVehicleCapacity(
        demand, 0, [p.capacity] * len(start), True, "Load")

    params = pywrapcp.DefaultRoutingSearchParameters()
    params.local_search_metaheuristic = (
        routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH)
    params.time_limit.FromSeconds(seconds)
    model.CloseModelWithParameters(params)
    initial = model.ReadAssignmentFromRoutes(start, True)
    solution = model.SolveFromAssignmentWithParameters(initial, params)
    if solution is None:
        return start

    routes = []
    for v in range(len(start)):
        i, route = solution.Value(model.NextVar(model.Start(v))), []
        while not model.IsEnd(i):
            route.append(manager.IndexToNode(i))
            i = solution.Value(model.NextVar(i))
        if route:
            routes.append(route)
    return routes
