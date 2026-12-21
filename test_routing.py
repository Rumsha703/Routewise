import pytest

from routing import make_problem, nearest_neighbour, ortools_routes, total_km


@pytest.mark.parametrize("solve", [nearest_neighbour, lambda p: ortools_routes(p, 1)])
def test_every_customer_once_within_capacity(solve):
    p = make_problem(25, 30, seed=3)
    routes = solve(p)
    assert sorted(i for r in routes for i in r) == list(range(1, 26))
    assert all(sum(p.demands[i] for i in r) <= p.capacity for r in routes)


def test_ortools_not_worse_than_baseline():
    p = make_problem(seed=1)
    assert total_km(p, ortools_routes(p, 1)) <= total_km(p, nearest_neighbour(p))


def test_rejects_too_small_capacity():
    with pytest.raises(ValueError):
        make_problem(capacity=5)
