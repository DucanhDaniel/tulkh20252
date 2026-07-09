# %% [markdown]
# ![image.png](attachment:image.png)

# %%
import sys

# sys.stdin = open('data/BACP.txt', 'r')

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

# %%
from ortools.sat.python import cp_model

# %%
model = cp_model.CpModel()

# %%
x = {}

# Ràng buộc 1 <= x[i] <= P
for i in range(1, N + 1):
    for j in range(1, P + 1):
        x[i, j] = model.NewIntVar(0, 1, f'x[{i}][{j}]')


# %%
for u, v in prerequisites[1:]:
    ky_hoc_u = sum(
        j * x[u, j] for j in range(1, P + 1)
    )

    ky_hoc_v = sum(
        j * x[v, j] for j in range(1, P + 1)
    )

    model.Add(ky_hoc_u < ky_hoc_v)

# %%
for p in range(1, P + 1):
    tong_tin_chi = 0
    for i in range(1, N + 1):
        tong_tin_chi += x[i, p] * credits[i] 
    
    model.Add(tong_tin_chi >= lamda)
    model.Add(tong_tin_chi <= gamma)


# %%
for p in range(1, P + 1):
    tong_so_mon = 0
    for i in range(1, N + 1):
        tong_so_mon += x[i, p]
    
    model.Add(tong_so_mon >= alpha)
    model.Add(tong_so_mon <= beta)

# %%
for i in range(1, N + 1):
    tong = 0
    for j in range(1, P + 1):
        tong += x[i, j]
    model.Add(tong == 1)

# %%
Z = model.NewIntVar(0, sum(credits), 'Z')

for p in range(1, P + 1):
    tong_tin_chi = 0
    for i in range(1, N + 1):
        tong_tin_chi += x[i, p] * credits[i] 
    
    model.Add(tong_tin_chi <= Z)

model.Minimize(Z)

# %%
solver = cp_model.CpSolver()

# %%
status = solver.solve(model)

# %%
status

# %%
hoc_o_ky = {}
ds_mon_trong_ky = [[] for i in range(P + 1)]
print(ds_mon_trong_ky)
for i in range(1, N + 1):
    for j in range(1, P + 1):
        value = solver.Value(x[i, j])
        if (value == 1):
            hoc_o_ky[i] = j
            ds_mon_trong_ky[j].append(i)

print(hoc_o_ky)

# %%
ds_mon_trong_ky[1]

# %%
ds_mon_trong_ky[2]

# %%
ds_mon_trong_ky[3]

# %%
ds_mon_trong_ky[4]


