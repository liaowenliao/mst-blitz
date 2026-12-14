import sys


def main():
    it = iter(map(int, sys.stdin.buffer.read().split()))
    try:
        n = next(it)
    except StopIteration:
        return
    m = next(it)

    # 边存为 (w, u, v)，直接用内置 sort 按权重排序
    edges = [(w, u, v) for u, v, w in zip(it, it, it)]
    edges.sort()

    parent = list(range(n))
    size = [1] * n
    total = 0
    used = 0

    for w, u, v in edges:
        # 迭代查找根，路径减半压缩
        while parent[u] != u:
            parent[u] = parent[parent[u]]
            u = parent[u]
        while parent[v] != v:
            parent[v] = parent[parent[v]]
            v = parent[v]
        if u != v:
            # 按大小合并
            if size[u] < size[v]:
                u, v = v, u
            parent[v] = u
            size[u] += size[v]
            total += w
            used += 1
            if used == n - 1:
                break

    if used == n - 1:
        sys.stdout.write(str(total) + "\n")
    else:
        sys.stdout.write("-1\n")


if __name__ == "__main__":
    main()
