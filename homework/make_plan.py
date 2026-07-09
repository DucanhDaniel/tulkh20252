import sys
from collections import deque

def solve():
    input_data = sys.stdin.read().split()
    if not input_data:
        return
    
    ptr = 0
    n = int(input_data[ptr])
    ptr += 1
    m = int(input_data[ptr])
    ptr += 1

    durations = [0] * (n + 1)

    for i in range(1, n + 1):
        durations[i] = int(input_data[ptr])
        ptr += 1

    adj = [[] for _ in range(n + 1)]
    in_degree = [0] * (n + 1)

    for _ in range(m):
        u = int(input_data[ptr])
        ptr += 1
        v = int(input_data[ptr])
        ptr += 1
        adj[u].append(v)
        in_degree[v] += 1
    
    ef = [0] * (n + 1)
    queue = deque()

    for i in range(1, n + 1):
        if in_degree[i] == 0:
            queue.append(i)
            ef[i] = durations[i]

    while queue:
        u = queue.popleft()

        for v in adj[u]:
            ef[v] = max(ef[v], ef[u] + durations[v])
            in_degree[v] -= 1
            if in_degree[v] == 0:
                queue.append(v)

    print(max(ef))
    
    


if __name__ == "__main__":
    solve()