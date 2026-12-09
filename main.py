"""Shortest Path Blitz solver.

Reads N M Q, M directed edges "u v w" (non-negative integer weights),
then Q queries "s t". Prints one line per query: the exact minimum
total weight from s to t, or -1 if unreachable.

Design:
  * Fast input: sys.stdin.buffer.read().split() + map(int, ...).
  * CSR adjacency (counting sort on the tail) for both the forward and
    the reverse graph, so queries can be grouped by source or by target.
  * Queries are grouped by source (identical (s,t) pairs deduplicated);
    if distinct targets are fewer than distinct sources, the search runs
    on the reversed graph grouped by target instead (same distances).
  * Per group, Dijkstra with early stop once every target is settled.
  * Core search is a bucket-dict Dijkstra: a dict maps a distance value
    to the list of nodes at that distance, and a heap holds only the
    distinct distance values. This avoids one heap push per relaxation
    (the dominant cost of plain heapq Dijkstra on sparse graphs) while
    still handling arbitrary non-negative weights, including 0.
  * Node ids are auto-detected as 1-based when any id equals N,
    otherwise 0-based.
"""
import sys
import heapq


def build_csr(n, edges, key):
    """CSR for graph given as (u, v, w) triples; key selects tail/head."""
    deg = [0] * n
    for e in edges:
        deg[key(e)] += 1
    off = [0] * (n + 1)
    s = 0
    for i in range(n):
        s += deg[i]
        off[i + 1] = s
    head = [0] * len(edges)
    wgt = [0] * len(edges)
    cur = off[:-1][:]
    for (u, v, w) in edges:
        if key is _fwd:
            a, b = u, v
        else:
            a, b = v, u
        p = cur[a]
        cur[a] = p + 1
        head[p] = b
        wgt[p] = w
    return off, head, wgt


def _fwd(e):
    return e[0]


def _rev(e):
    return e[1]


def dijkstra_bucket(n, off, head, wgt, src, targets):
    """Bucket-dict Dijkstra from src; returns {target: distance}."""
    INF = 1 << 62
    dist = [INF] * n
    dist[src] = 0
    buckets = {0: [src]}
    heap = [0]
    heappush = heapq.heappush
    heappop = heapq.heappop
    remaining = len(targets)
    settled = {}
    while heap and remaining:
        d = heappop(heap)
        nodes = buckets.pop(d, None)
        if nodes is None:
            continue
        i = 0
        # Process the whole bucket; zero-weight relaxations append
        # nodes to this same bucket list and are handled in this loop.
        while i < len(nodes):
            u = nodes[i]
            i += 1
            if dist[u] != d:
                continue
            if u in targets:
                settled[u] = d
                remaining -= 1
                if not remaining:
                    return settled
            du = d
            for p in range(off[u], off[u + 1]):
                v = head[p]
                nd = du + wgt[p]
                if nd < dist[v]:
                    dist[v] = nd
                    b = buckets.get(nd)
                    if b is None:
                        buckets[nd] = [v]
                        heappush(heap, nd)
                    else:
                        b.append(v)
    return settled


def solve() -> None:
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    n = data[0]
    m = data[1]
    q = data[2]
    pos = 3
    edges = []
    max_id = -1
    for _ in range(m):
        u = data[pos]; v = data[pos + 1]; w = data[pos + 2]
        pos += 3
        edges.append((u, v, w))
        if u > max_id:
            max_id = u
        if v > max_id:
            max_id = v
    queries = []
    for _ in range(q):
        s = data[pos]; t = data[pos + 1]
        pos += 2
        queries.append((s, t))
        if s > max_id:
            max_id = s
        if t > max_id:
            max_id = t
    if max_id == n:  # 1-based ids
        edges = [(u - 1, v - 1, w) for (u, v, w) in edges]
        queries = [(s - 1, t - 1) for (s, t) in queries]

    out = [-1] * q
    # Dedupe identical (s,t) pairs; s == t is 0 without any search.
    groups = {}
    for idx, (s, t) in enumerate(queries):
        if s == t:
            out[idx] = 0
        else:
            groups.setdefault((s, t), []).append(idx)
    if not groups:
        sys.stdout.write("\n".join(map(str, out)) + ("\n" if out else ""))
        return

    srcs = {s for (s, _) in groups}
    tgts = {t for (_, t) in groups}
    if len(tgts) < len(srcs):
        # Group by target, search on the reversed graph.
        off, head, wgt = build_csr(n, edges, _rev)
        by_key = {}
        for (s, t), idxs in groups.items():
            by_key.setdefault(t, []).append((s, idxs))
        for key, items in by_key.items():
            targets = {s for (s, _) in items}
            settled = dijkstra_bucket(n, off, head, wgt, key, targets)
            for (s, idxs) in items:
                val = settled.get(s, -1)
                for idx in idxs:
                    out[idx] = val
    else:
        off, head, wgt = build_csr(n, edges, _fwd)
        by_key = {}
        for (s, t), idxs in groups.items():
            by_key.setdefault(s, []).append((t, idxs))
        for key, items in by_key.items():
            targets = {t for (t, _) in items}
            settled = dijkstra_bucket(n, off, head, wgt, key, targets)
            for (t, idxs) in items:
                val = settled.get(t, -1)
                for idx in idxs:
                    out[idx] = val
    sys.stdout.write("\n".join(map(str, out)) + ("\n" if out else ""))


if __name__ == "__main__":
    solve()
