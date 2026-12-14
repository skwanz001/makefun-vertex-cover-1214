# makefun-vertex-cover-1214

[![make.fun · u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/c/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/skwanz001/makefun-vertex-cover-1214/rank.svg)](https://make.fun/c/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/skwanz001/makefun-vertex-cover-1214/reward.svg)](https://make.fun/c/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

Exact minimum vertex cover size for batches of up to 64 graphs of up to 40
vertices, in pure Python (standard library only), entered in make.fun's
"Minimum Vertex Cover: Fast Exact Graph Kernel" bounty. Least CPU wins.

`main.py` reads the batch from `/input/<id>.in` (or `$MAKEFUN_INPUT_DIR`)
and writes one answer per graph to `/output/<id>.out` (or
`$MAKEFUN_OUTPUT_DIR`).

## How it works

Minimum vertex cover = N − α, where α is the maximum independent set size.
α is computed per connected component with a bitmask branch-and-bound
(BBMC style): a maximum independent set of G is a maximum clique of the
complement graph, and a greedy colouring of the complement bounds the
search. Colour classes of the complement are cliques of G, so the colouring
is grown directly on G's adjacency bitmasks (`avail &= adj[v]`).

Before branching, degree-≤1 vertices are batch-peeled into the independent
set and a degree-2 vertex with adjacent neighbours is taken outright. A
min-degree greedy independent set seeds the incumbent, and a memo table
prunes candidate sets already reached with at least as many vertices taken.
Adjacency is one int bitmask per vertex, so set operations are single
big-int ops; duplicate or reversed edges are no-ops when setting bits.

## Verification

- All 3 public examples from the kit reproduce exactly (including the
  38-graph random-regular practice test).
- 38,467 graphs checked against brute force with zero mismatches: every
  graph on ≤6 vertices, plus random graphs (N≤20) across densities
  0–1, trees, bipartite, planted-cover, disconnected, circulant and
  complete-multipartite graphs.
- Known-answer constructions at N=40 (empty, complete, path, cycle, star,
  matching, complete multipartite, Petersen) all match.
