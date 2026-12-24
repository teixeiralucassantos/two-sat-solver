# two-sat-solver

A 2-SAT solver - built entirely from scratch - deciding
satisfiability of a boolean formula where every clause has
exactly two literals, in O(n + m), via the strongly connected
components of its implication graph.

## Decisions worth knowing

- **Each clause `(a OR b)` becomes two implication edges**:
  `(NOT a) IMPLIES b` and `(NOT b) IMPLIES a` - if `a` is false,
  `b` must be true to satisfy the clause, and symmetrically. This
  turns the whole formula into a reachability question over one
  node per literal.
- **A variable is unsatisfiable exactly when its two literals
  share a strongly connected component** - that means the graph
  contains a path from "true" to "false" and back, a direct
  contradiction. A classical theorem says the formula as a whole
  is satisfiable exactly when no variable's two literals ever
  share an SCC.
- **When satisfiable, each variable is set to whichever literal's
  SCC comes later in the implication graph's topological order** -
  an SCC never implies something in an earlier SCC, so that choice
  can never be contradicted by anything that comes after.
- **Tarjan's algorithm is reimplemented self-contained inside this
  project** rather than imported from this corpus's own
  `tarjan-scc`, per this corpus's independence rule (no cross-repo
  imports) - every project here must stand alone.
- A real bug: the assignment rule's comparison direction was
  initially backwards (`component[true_node] > component[false_node]`),
  which assigned every variable the *wrong* truth value even on a
  trivially satisfiable instance. Caught immediately by the first
  manual test case; fixed by flipping the comparison to `<`.

## Usage

```python
from two_sat_solver import TwoSatSolver

solver = TwoSatSolver(2)
solver.add_clause(0, 1)     # (x0 OR x1)
solver.add_clause(~0, 1)    # (NOT x0 OR x1)

solver.solve()   # [False, True] or an equivalent satisfying assignment, or None
```

## Tests

`pytest` (7 tests) plus an end-to-end demo: a two-room event-
scheduling scenario expressed as 2-SAT clauses, a direct-
contradiction unsatisfiability case, an implication-chain case,
and 200 random small instances matched against brute-force
enumeration of every possible assignment.

- `test_many_random_instances_match_brute_force_satisfiability`
  is the strongest available correctness check - confirming both
  satisfiability itself and any assignment's actual validity
  against every random instance's brute-force answer, which is
  exactly what caught the assignment-direction bug above.

## Known limitations

- Only 2-SAT (exactly two literals per clause) is supported; a
  general SAT solver for clauses of arbitrary size is a
  fundamentally different (NP-complete) problem.
- No support for incremental solving (adding clauses and re-
  solving without rebuilding the whole implication graph).
