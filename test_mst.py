import heapq
import random
import subprocess
import sys
import time
from pathlib import Path

MAIN = str(Path(__file__).resolve().parent / "main.py")


def prim(n, edges):
    """独立朴素 Prim（heapq），用于对拍。"""
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((w, v))
        adj[v].append((w, u))
    if n == 0:
        return 0
    visited = [False] * n
    heap = [(0, 0)]
    total = 0
    count = 0
    while heap:
        w, u = heapq.heappop(heap)
        if visited[u]:
            continue
        visited[u] = True
        total += w
        count += 1
        for nw, v in adj[u]:
            if not visited[v]:
                heapq.heappush(heap, (nw, v))
    return total if count == n else -1


def make_input(n, edges):
    parts = [f"{n} {len(edges)}"]
    parts.extend(f"{u} {v} {w}" for u, v, w in edges)
    return "\n".join(parts) + "\n"


def run_main(text):
    t0 = time.perf_counter()
    proc = subprocess.run(
        [sys.executable, MAIN],
        input=text.encode(),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    elapsed = time.perf_counter() - t0
    return proc, elapsed


def solve_checked(n, edges):
    proc, elapsed = run_main(make_input(n, edges))
    assert proc.returncode == 0, f"nonzero exit: {proc.stderr.decode()}"
    out = proc.stdout.decode()
    lines = out.splitlines()
    assert len(lines) == 1, f"expected one output line, got {out!r}"
    assert lines[0].lstrip("-").isdigit(), f"expected integer output, got {out!r}"
    return int(lines[0]), elapsed


def test_hand_cases():
    cases = [
        # 单顶点，无边 -> 0
        ("single_vertex", 1, [], 0),
        # 普通三角形，选 1 和 2
        ("triangle", 3, [(0, 1, 1), (1, 2, 2), (0, 2, 3)], 3),
        # 等权重：4 个点完全图，全为 5，MST 需要 3 条边
        (
            "equal_weights",
            4,
            [(i, j, 5) for i in range(4) for j in range(i + 1, 4)],
            15,
        ),
        # 重边：平行边取较小者
        ("parallel_edges", 3, [(0, 1, 10), (0, 1, 2), (1, 2, 4), (0, 1, 7)], 6),
        # 自环：应被忽略
        ("self_loops", 3, [(0, 0, -100), (1, 1, 0), (0, 1, 2), (1, 2, 3)], 5),
        # 断开图 -> -1
        ("disconnected", 4, [(0, 1, 1), (2, 3, 2)], -1),
        # 含孤立点的断开图 -> -1
        ("disconnected_isolated", 3, [(0, 1, 7)], -1),
        # 负权重按整数处理
        ("negative_weights", 4, [(0, 1, -5), (1, 2, -2), (2, 3, 1), (0, 3, -1)], -8),
        # 链式图
        ("path", 5, [(0, 1, 4), (1, 2, 1), (2, 3, 3), (3, 4, 2), (0, 4, 9)], 10),
        # 星形图
        ("star", 5, [(0, i, i) for i in range(1, 5)], 10),
    ]
    passed = 0
    for name, n, edges, expected in cases:
        assert prim(n, edges) == expected, f"prim disagrees on hand case {name}"
        got, _ = solve_checked(n, edges)
        assert got == expected, f"hand case {name}: expected {expected}, got {got}"
        passed += 1
    return passed


def random_case(rng):
    mode = rng.randrange(5)
    n = rng.randint(1, 60)
    if mode == 0:
        # 连通随机图
        edges = []
        for v in range(1, n):
            u = rng.randrange(v)
            edges.append((u, v, rng.randint(-20, 20)))
        for _ in range(rng.randint(0, n * 2)):
            u = rng.randrange(n)
            v = rng.randrange(n)
            edges.append((u, v, rng.randint(-20, 20)))
        return n, edges
    if mode == 1:
        # 随机连通/断开
        edges = []
        for _ in range(rng.randint(0, n * 2 + 1)):
            u = rng.randrange(n)
            v = rng.randrange(n)
            edges.append((u, v, rng.randint(0, 100)))
        return n, edges
    if mode == 2:
        # 等权重密集场景
        weights = [rng.choice((0, 1, 2, 7)) for _ in range(2)]
        edges = []
        if n > 1:
            for v in range(1, n):
                edges.append((rng.randrange(v), v, rng.choice(weights)))
        for _ in range(rng.randint(0, n * n // 2 + 1)):
            u = rng.randrange(n)
            v = rng.randrange(n)
            edges.append((u, v, rng.choice(weights)))
        return n, edges
    if mode == 3:
        # 大量重边和自环
        edges = []
        for _ in range(rng.randint(0, n * 4 + 3)):
            if rng.random() < 0.15:
                u = rng.randrange(n)
                v = u
            else:
                u = rng.randrange(min(n, 8))
                v = rng.randrange(min(n, 8))
            edges.append((u, v, rng.randint(-100, 100)))
        return n, edges
    # 稀疏小图
    edges = []
    for _ in range(rng.randint(0, max(0, n - 1) + 3)):
        if n == 0:
            break
        u = rng.randrange(n)
        v = rng.randrange(n)
        edges.append((u, v, rng.randint(-1000, 1000)))
    return n, edges


def test_random_against_prim(count=320):
    rng = random.Random(20261214)
    for i in range(count):
        n, edges = random_case(rng)
        expected = prim(n, edges)
        got, _ = solve_checked(n, edges)
        assert got == expected, (
            f"random case #{i}: n={n}, edges={edges[:10]}... "
            f"expected {expected}, got {got}"
        )
    return count


def test_large_performance():
    n = 100_000
    m = 1_000_000
    rng = random.Random(987654321)
    edges = []
    # 先保证连通：随机树骨架
    for v in range(1, n):
        u = rng.randrange(v)
        edges.append((u, v, rng.randint(0, 1000)))
    while len(edges) < m:
        u = rng.randrange(n)
        v = rng.randrange(n)
        edges.append((u, v, rng.randint(0, 1000)))
    text = make_input(n, edges)
    del edges
    t0 = time.perf_counter()
    proc = subprocess.run(
        [sys.executable, MAIN],
        input=text.encode(),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    elapsed = time.perf_counter() - t0
    assert proc.returncode == 0, f"big case failed: {proc.stderr.decode()}"
    out = proc.stdout.decode().strip()
    assert out.lstrip("-").isdigit(), f"big case bad output: {out!r}"
    result = int(out)
    assert result >= 0, f"big case should be connected, got {result}"
    print(
        f"large case: V={n}, E={m}, answer={result}, "
        f"wall_time={elapsed:.3f}s (including subprocess startup)"
    )
    return elapsed


def main():
    print("== hand-calculated cases ==")
    hand = test_hand_cases()
    print(f"hand cases passed: {hand}")

    print("== random differential tests vs heapq Prim ==")
    rand = test_random_against_prim(320)
    print(f"random cases passed: {rand}")

    print("== large performance case ==")
    test_large_performance()

    print("ALL TESTS PASSED")
    print(f"total tests passed: {hand + rand + 1}")


if __name__ == "__main__":
    main()
