#!/usr/bin/env python3
"""Register allocator using graph coloring (Chaitin's algorithm)."""
import sys
from collections import defaultdict

class InterferenceGraph:
    def __init__(self):
        self.nodes, self.edges = set(), defaultdict(set)
    def add_var(self, v): self.nodes.add(v)
    def add_edge(self, u, v):
        if u != v: self.edges[u].add(v); self.edges[v].add(u)
        self.nodes.add(u); self.nodes.add(v)
    def degree(self, v): return len(self.edges.get(v, set()))
    def remove(self, v):
        for u in self.edges.get(v, set()): self.edges[u].discard(v)
        del self.edges[v]; self.nodes.discard(v)

def color_graph(graph, num_regs):
    """Chaitin-style graph coloring register allocation."""
    stack, spilled = [], set()
    nodes = set(graph.nodes); edges = {v: set(graph.edges[v]) for v in nodes}
    # Simplify
    changed = True
    while changed:
        changed = False
        for v in list(nodes):
            if len(edges.get(v, set()) & nodes) < num_regs:
                stack.append(v); nodes.remove(v); changed = True
    # Spill remaining
    while nodes:
        v = max(nodes, key=lambda x: len(edges.get(x, set()) & nodes))
        spilled.add(v); nodes.remove(v)
    # Color
    coloring = {}
    for v in reversed(stack):
        used = {coloring[u] for u in edges.get(v, set()) if u in coloring}
        for c in range(num_regs):
            if c not in used: coloring[v] = c; break
    return coloring, spilled

def build_interference(live_sets):
    """Build interference graph from live variable sets."""
    g = InterferenceGraph()
    for live in live_sets:
        for v in live: g.add_var(v)
        vlist = list(live)
        for i in range(len(vlist)):
            for j in range(i+1, len(vlist)):
                g.add_edge(vlist[i], vlist[j])
    return g

def main():
    if len(sys.argv) < 2: print("Usage: reg_alloc.py <demo|test>"); return
    if sys.argv[1] == "test":
        g = InterferenceGraph()
        for v in "abcd": g.add_var(v)
        g.add_edge("a", "b"); g.add_edge("a", "c"); g.add_edge("b", "c"); g.add_edge("c", "d")
        colors, spills = color_graph(g, 3)
        assert len(spills) == 0
        for u in "abcd":
            for v in ["a","b","c","d"]:
                if v in g.edges.get(u, set()) and u in colors and v in colors:
                    assert colors[u] != colors[v]
        # Force spill with 2 regs on K4
        g2 = InterferenceGraph()
        for v in "abcd": g2.add_var(v)
        for i, u in enumerate("abcd"):
            for v in "abcd"[i+1:]: g2.add_edge(u, v)
        _, spills2 = color_graph(g2, 2)
        assert len(spills2) > 0  # Can't 2-color K4
        # Build from live sets
        g3 = build_interference([{"a","b"}, {"b","c"}, {"c","d"}])
        assert "a" in g3.edges["b"]
        print("All tests passed!")
    else:
        live = [{"a","b","c"}, {"b","c","d"}, {"c","d","e"}]
        g = build_interference(live)
        colors, spills = color_graph(g, 3)
        print(f"Coloring: {colors}"); print(f"Spilled: {spills}")

if __name__ == "__main__": main()
