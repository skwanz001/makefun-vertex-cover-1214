"""Exact minimum vertex cover size for a batch of graphs (N <= 40, T <= 64).

Strategy
--------
For each graph, min vertex cover = N - alpha, where alpha is the size of a
maximum independent set.  alpha is found per connected component with a
bitmask branch-and-bound (BBMC style): a maximum independent set of G is a
maximum clique of the complement graph H, and a greedy colouring of H bounds
any clique inside the candidate set.  Colour classes of H are cliques of G,
so the colouring is grown directly on G's adjacency bitmasks
(avail &= adj[v] keeps exactly the vertices that can share v's class).

Reductions before branching: vertices of degree <= 1 are always taken into
some maximum independent set (batch-peeled), and a degree-2 vertex whose
neighbours are adjacent is taken as well.  A min-degree greedy independent
set seeds the incumbent so the colouring bound prunes from the start, and a
memo table prunes candidate sets already reached with at least as many
vertices taken.

Everything is Python standard library only; adjacency is one int bitmask
per vertex, so set operations are single big-int ops.
"""

import os

BIT = tuple(1 << i for i in range(40))
_bc = int.bit_count


def _greedy_alpha(adj, P):
    """Min-degree greedy independent set size (incumbent lower bound)."""
    cnt = 0
    while P:
        best = -1
        bestd = 99
        m = P
        while m:
            lsb = m & -m
            v = lsb.bit_length() - 1
            m ^= lsb
            d = _bc(adj[v] & P)
            if d < bestd:
                bestd = d
                best = v
                if d <= 1:
                    break
        cnt += 1
        P &= ~BIT[best] & ~adj[best]
    return cnt


def _alpha_component(adj, P, full):
    """Exact independence number of the induced subgraph on mask P."""
    add = 0
    # Kernel reductions: peel degree <= 1 in batches; take a degree-2
    # vertex whose two neighbours are adjacent (some optimum contains it).
    while P:
        lows = 0
        tri = -1
        m = P
        while m:
            lsb = m & -m
            v = lsb.bit_length() - 1
            m ^= lsb
            nb = adj[v] & P
            d = _bc(nb)
            if d <= 1:
                lows |= lsb
            elif d == 2 and tri < 0:
                a = (nb & -nb).bit_length() - 1
                b = (nb ^ (nb & -nb)).bit_length() - 1
                if adj[a] >> b & 1:
                    tri = v
        if lows:
            m = lows
            while m:
                lsb = m & -m
                v = lsb.bit_length() - 1
                m ^= lsb
                if P & lsb:
                    add += 1
                    P &= ~lsb & ~adj[v]
            continue
        if tri >= 0:
            add += 1
            P &= ~BIT[tri] & ~(adj[tri] & P)
            continue
        break
    if not P:
        return add

    # Complement adjacency (within the whole vertex set; candidate masks
    # restrict it during search).
    adj_h = [full ^ BIT[v] ^ adj[v] for v in range(full.bit_length())]
    best = [_greedy_alpha(adj, P)]
    seen = {}

    def expand(size, cand):
        prev = seen.get(cand, -1)
        if prev >= size:
            return
        seen[cand] = size
        # Greedy colouring of the complement = partition into cliques of G.
        # verts/colors end up in nondecreasing colour order; branching from
        # the highest colour down, size + color bounds any clique through
        # that vertex within the vertices not yet branched on.
        verts = [0] * 40
        colors = [0] * 40
        k = 0
        color = 0
        uncolored = cand
        while uncolored:
            color += 1
            avail = uncolored
            while avail:
                lsb = avail & -avail
                v = lsb.bit_length() - 1
                verts[k] = v
                colors[k] = color
                k += 1
                uncolored ^= lsb
                avail &= adj[v]
        for i in range(k - 1, -1, -1):
            if size + colors[i] <= best[0]:
                return
            v = verts[i]
            new_cand = cand & adj_h[v]
            if new_cand:
                expand(size + 1, new_cand)
            elif size + 1 > best[0]:
                best[0] = size + 1
            cand ^= BIT[v]

    expand(0, P)
    return add + best[0]


def _cover_size(adj, n):
    """Minimum vertex cover size: n - alpha, summed over components."""
    full = (1 << n) - 1
    rest = full
    alpha = 0
    while rest:
        seed = rest & -rest
        if not adj[seed.bit_length() - 1]:
            alpha += 1  # isolated vertex: in the independent set, never cover
            rest ^= seed
            continue
        comp = seed
        frontier = seed
        while frontier:
            nb = 0
            m = frontier
            while m:
                lsb = m & -m
                nb |= adj[lsb.bit_length() - 1]
                m ^= lsb
            frontier = nb & rest & ~comp
            comp |= frontier
        alpha += _alpha_component(adj, comp, full)
        rest &= ~comp
    return n - alpha


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = sorted(os.listdir(in_dir))
    name = next((x for x in names if x.endswith(".in")), names[0])
    with open(os.path.join(in_dir, name), "rb") as fh:
        nums = list(map(int, fh.read().split()))

    answers = []
    i = 1
    for _ in range(nums[0]):
        n = nums[i]
        m = nums[i + 1]
        i += 2
        adj = [0] * n
        # Duplicate / reversed edges are fine: setting a bit twice is a no-op.
        seg = nums[i:i + 2 * m]
        i += 2 * m
        it = iter(seg)
        for u, v in zip(it, it):
            adj[u] |= BIT[v]
            adj[v] |= BIT[u]
        answers.append(str(_cover_size(adj, n)))

    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as fh:
        fh.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
