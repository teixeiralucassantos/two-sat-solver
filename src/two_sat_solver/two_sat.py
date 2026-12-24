"""A 2-SAT solver - built from scratch - deciding satisfiability
of a boolean formula in conjunctive normal form where every clause
has exactly two literals, in O(n + m) via the strongly connected
components of its **implication graph**.

## The implication graph

Each clause `(a OR b)` is logically equivalent to both
`(NOT a) IMPLIES b` and `(NOT b) IMPLIES a` - if `a` is false, `b`
must be true to satisfy the clause, and symmetrically. Building a
directed graph with exactly those two implication edges per
clause, over one node per literal (`2n` nodes for `n` variables:
one for the literal "variable is true", one for "variable is
false"), turns the whole formula into a single reachability
question.

## Why SCCs decide satisfiability

If a variable's "true" literal and its "false" literal end up in
the **same** strongly connected component, that means the graph
contains a path `true -> ... -> false` and also `false -> ... ->
true` - i.e., assuming the variable is true eventually forces it
false, and vice versa. That is a direct contradiction, so the
formula is unsatisfiable. Conversely, a classical theorem says the
formula is satisfiable exactly when **no** variable's two literals
share an SCC.

## Reading off a satisfying assignment

When satisfiable, each variable is set to whichever of its two
literals belongs to the SCC that comes **later** in the
implication graph's topological order (an SCC never implies
something in an earlier SCC, so this choice can never be
contradicted later). Tarjan's algorithm conveniently produces
SCCs already in reverse topological order as they finish, which
this project's own (self-contained) implementation relies on
directly.
"""

from __future__ import annotations

__all__ = ["TwoSatSolver"]


class TwoSatSolver:
    """A 2-SAT instance over `n` boolean variables (0-indexed),
    built up by adding two-literal clauses and solved via the
    implication graph's strongly connected components.

    A literal is `variable` for "variable is true" or `~variable`
    (i.e. `-variable - 1`, so variable 0's negation is representable
    without colliding with 0 itself) for "variable is false" - pass
    literals to `add_clause` using Python's own `~` operator on a
    variable index, e.g. `add_clause(x, ~y)` for `(x OR NOT y)`.
    """

    def __init__(self, n: int) -> None:
        self._n = n
        self._adjacency: list[list[int]] = [[] for _ in range(2 * n)]

    def _node(self, literal: int) -> int:
        if literal >= 0:
            return 2 * literal
        return 2 * (~literal) + 1

    def add_clause(self, literal_a: int, literal_b: int) -> None:
        """Adds the clause `(literal_a OR literal_b)`."""
        a, b = self._node(literal_a), self._node(literal_b)
        not_a, not_b = a ^ 1, b ^ 1
        self._adjacency[not_a].append(b)
        self._adjacency[not_b].append(a)

    def solve(self) -> "list[bool] | None":
        """Returns a satisfying assignment (one bool per
        variable) if one exists, else None."""
        component = self._strongly_connected_components()

        assignment = [False] * self._n
        for variable in range(self._n):
            true_node = 2 * variable
            false_node = 2 * variable + 1
            if component[true_node] == component[false_node]:
                return None
            assignment[variable] = component[true_node] < component[false_node]

        return assignment

    def _strongly_connected_components(self) -> list[int]:
        """Tarjan's algorithm, self-contained (no cross-project
        import, by this corpus's independence rule), returning
        each node's component id in the order its SCC finished -
        reverse topological order of the condensation DAG."""
        size = len(self._adjacency)
        discovery = [-1] * size
        low_link = [0] * size
        on_stack = [False] * size
        node_stack: list[int] = []
        component = [-1] * size
        next_index = 0
        next_component = 0

        for start in range(size):
            if discovery[start] != -1:
                continue

            call_stack: list[tuple[int, int]] = [(start, 0)]
            while call_stack:
                node, neighbor_index = call_stack[-1]

                if neighbor_index == 0:
                    discovery[node] = next_index
                    low_link[node] = next_index
                    next_index += 1
                    node_stack.append(node)
                    on_stack[node] = True

                recursed = False
                neighbors = self._adjacency[node]
                while neighbor_index < len(neighbors):
                    neighbor = neighbors[neighbor_index]
                    neighbor_index += 1
                    if discovery[neighbor] == -1:
                        call_stack[-1] = (node, neighbor_index)
                        call_stack.append((neighbor, 0))
                        recursed = True
                        break
                    elif on_stack[neighbor]:
                        low_link[node] = min(low_link[node], discovery[neighbor])

                if recursed:
                    continue

                call_stack.pop()
                if call_stack:
                    parent, _ = call_stack[-1]
                    low_link[parent] = min(low_link[parent], low_link[node])

                if low_link[node] == discovery[node]:
                    while True:
                        popped = node_stack.pop()
                        on_stack[popped] = False
                        component[popped] = next_component
                        if popped == node:
                            break
                    next_component += 1

        return component
