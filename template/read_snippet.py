import sys

sys.stdin = open('data/BACP.txt', 'r')

def read_input():
    data = sys.stdin.read().split()
    if not data:
        return None

    it = iter(data)

    def next_int():
        return int(next(it))

    N = next_int()

    P = next_int()

    alpha = next_int()
    beta = next_int()
    lamda = next_int()
    gamma = next_int()
    
    credits = [-1]
    for _ in range(N):
        credits.append(next_int())
    
    K = next_int()
    
    pre = [(-1, -1)]
    for _ in range(K):
        u = next_int()
        v = next_int()

        pre.append((u, v))
        
    
    return N, P, alpha, beta, lamda, gamma, credits, pre

N, P, alpha, beta, lamda, gamma, credits, prerequisites = read_input()
print(N, P, alpha, beta, lamda, gamma, credits, prerequisites)