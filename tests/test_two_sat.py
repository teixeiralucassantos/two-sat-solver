import itertools
import random

from two_sat_solver import TwoSatSolver


def _literal_value(literal, assignment):
    if literal >= 0:
        return assignment[literal]
    return not assignment[~literal]


def _check_assignment(clauses, assignment):
    return all(_literal_value(a, assignment) or _literal_value(b, assignment) for a, b in clauses)


def _brute_force_satisfiable(n, clauses):
    for bits in itertools.product([False, True], repeat=n):
        if all(_literal_value(a, bits) or _literal_value(b, bits) for a, b in clauses):
            return list(bits)
    return None


class TestTwoSatSolver:
    def test_a_forced_true_variable_is_solved_correctly(self):
        solver = TwoSatSolver(2)
        solver.add_clause(0, 1)
        solver.add_clause(~0, 1)
        result = solver.solve()
        assert result is not None
        assert _check_assignment([(0, 1), (~0, 1)], result)
        assert result[1] is True

    def test_a_direct_contradiction_is_unsatisfiable(self):
        solver = TwoSatSolver(1)
        solver.add_clause(0, 0)
        solver.add_clause(~0, ~0)
        assert solver.solve() is None

    def test_a_single_clause_is_trivially_satisfiable(self):
        solver = TwoSatSolver(2)
        solver.add_clause(0, 1)
        result = solver.solve()
        assert result is not None
        assert _check_assignment([(0, 1)], result)

    def test_no_clauses_is_satisfiable_with_any_assignment(self):
        solver = TwoSatSolver(3)
        assert solver.solve() is not None

    def test_an_implication_chain_forcing_a_contradiction(self):
        """x implies y, y implies z, z implies NOT x, and x is
        asserted - this chain of two-literal clauses forces x
        true and then, through the chain, forces x false too."""
        solver = TwoSatSolver(3)
        solver.add_clause(~0, 1)
        solver.add_clause(~1, 2)
        solver.add_clause(~2, ~0)
        solver.add_clause(0, 0)
        assert solver.solve() is None

    def test_matches_brute_force_on_a_small_satisfiable_instance(self):
        clauses = [(0, 1), (~0, 2), (~1, ~2)]
        solver = TwoSatSolver(3)
        for a, b in clauses:
            solver.add_clause(a, b)
        result = solver.solve()
        expected = _brute_force_satisfiable(3, clauses)
        assert (result is None) == (expected is None)
        if result is not None:
            assert _check_assignment(clauses, result)


class TestRandomStressAgainstBruteForce:
    def test_many_random_instances_match_brute_force_satisfiability(self):
        """The core correctness property: satisfiability must
        match a brute-force check over every possible assignment,
        and any assignment returned must actually satisfy every
        clause - across many random small 2-SAT instances, which
        is exactly what would catch a bug in the implication-graph
        construction or the component-ordering assignment rule."""
        rng = random.Random(1)
        for _ in range(200):
            n = rng.randint(1, 6)
            clause_count = rng.randint(0, 10)
            clauses = []
            for _ in range(clause_count):
                var_a = rng.randint(0, n - 1)
                var_b = rng.randint(0, n - 1)
                lit_a = var_a if rng.random() < 0.5 else ~var_a
                lit_b = var_b if rng.random() < 0.5 else ~var_b
                clauses.append((lit_a, lit_b))

            solver = TwoSatSolver(n)
            for a, b in clauses:
                solver.add_clause(a, b)
            result = solver.solve()
            expected_satisfiable = _brute_force_satisfiable(n, clauses) is not None

            assert (result is not None) == expected_satisfiable
            if result is not None:
                assert _check_assignment(clauses, result)
