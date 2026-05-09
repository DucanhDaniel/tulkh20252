import numpy as np
from ortools.linear_solver import pywraplp

def solve_mtdp_from_file(filename, p, tau):
    # --- 1. Đọc và Parse dữ liệu từ file .dat ---
    with open(filename, 'r') as f:
        lines = f.readlines()
    
    # Đọc số lượng điểm (N)
    n_points = int(lines[0].strip())
    
    # Đọc danh sách điểm: ID X Y W1 W2 W3
    nodes = {}
    for i in range(1, n_points + 1):
        parts = list(map(float, lines[i].split()))
        node_id = int(parts[0])
        nodes[node_id] = {
            'coords': np.array(parts[1:3]), 
            'w': parts[3:5] # Lấy W1, W2
        }
    
    # Đọc số lượng cạnh (M) - Nằm ngay sau danh sách điểm
    m_edges_line_idx = n_points + 1
    m_edges = int(lines[m_edges_line_idx].strip())
    
    # Đọc danh sách cạnh
    adj = {i: [] for i in range(n_points)}
    edges = []
    for i in range(m_edges_line_idx + 1, m_edges_line_idx + 1 + m_edges):
        u, v = map(int, lines[i].split())
        adj[u].append(v)
        adj[v].append(u)
        edges.append((u, v))

    # --- 2. Tính toán tiền xử lý ---
    # Ma trận khoảng cách Euclidean d(i,j)
    dist_matrix = np.zeros((n_points, n_points))
    for i in range(n_points):
        for j in range(n_points):
            dist_matrix[i, j] = np.linalg.norm(nodes[i]['coords'] - nodes[j]['coords'])

    # Tính mu (mức trung bình lý tưởng) cho các hoạt động
    mu = [sum(nodes[i]['w'][a] for i in range(n_points)) / p for a in range(2)]

    # --- 3. Khởi tạo Solver ---
    solver = pywraplp.Solver.CreateSolver('SCIP')
    if not solver:
        print("Không tìm thấy bộ giải SCIP.")
        return

    # --- 4. Biến quyết định ---
    # x[i, j] = 1 nếu j được gán cho tâm i
    x = {}
    for i in range(n_points):
        for j in range(n_points):
            x[i, j] = solver.BoolVar(f'x_{i}_{j}')

    # Biến luồng (Flow) để đảm bảo tính liên thông
    f = {}
    for i in range(n_points):
        for u, v in edges:
            f[i, u, v] = solver.NumVar(0, n_points, f'f_{i}_{u}_{v}')
            f[i, v, u] = solver.NumVar(0, n_points, f'f_{i}_{v}_{u}')

    # --- 5. Hàm mục tiêu (1): Tối thiểu tổng khoảng cách ---
    objective = solver.Objective()
    for i in range(n_points):
        for j in range(n_points):
            objective.SetCoefficient(x[i, j], dist_matrix[i, j])
    objective.SetMinimization()

    # --- 6. Các ràng buộc ---
    # (2) Chọn đúng p tâm
    solver.Add(sum(x[i, i] for i in range(n_points)) == p)

    # (3) Mỗi điểm j phải thuộc đúng 1 tâm i
    for j in range(n_points):
        solver.Add(sum(x[i, j] for i in range(n_points)) == 1)
        for i in range(n_points):
            # j chỉ thuộc i nếu i là tâm
            solver.Add(x[i, j] <= x[i, i])

    # (4 & 5) Cân bằng tải cho W1 và W2
    for i in range(n_points):
        for a in range(2):
            actual_load = sum(nodes[j]['w'][a] * x[i, j] for j in range(n_points))
            solver.Add(actual_load >= (1 - tau) * mu[a] * x[i, i])
            solver.Add(actual_load <= (1 + tau) * mu[a] * x[i, i])

    # Ràng buộc liên thông (Flow-based)
    for i in range(n_points):
        for j in range(n_points):
            if i == j: continue
            # Bảo toàn luồng: luồng vào - luồng ra = nhu cầu (x[i, j])
            incoming = sum(f[i, u, j] for u in adj[j])
            outgoing = sum(f[i, j, v] for v in adj[j])
            solver.Add(incoming - outgoing == x[i, j])
            
            # Luồng chỉ chạy qua các nút cùng thuộc khu vực i
            for u in adj[j]:
                solver.Add(f[i, u, j] <= (n_points - 1) * x[i, j])
                solver.Add(f[i, u, j] <= (n_points - 1) * x[i, u])

    # --- 7. Giải và in kết quả ---
    print(f"Đang giải file {filename}...")
    status = solver.Solve()

    if status == pywraplp.Solver.OPTIMAL or status == pywraplp.Solver.FEASIBLE:
        print(f"\nThành công! Giá trị mục tiêu tối ưu: {solver.Objective().Value():.4f}")
        for i in range(n_points):
            if x[i, i].solution_value() > 0.5:
                members = [j for j in range(n_points) if x[i, j].solution_value() > 0.5]
                print(f"Khu vực tâm {i} (n={len(members)}): {members}")
    else:
        print("Không tìm thấy lời giải khả thi.")

# Cấu hình: 60 điểm, chia 5 quận, sai số cho phép 10%
solve_mtdp_from_file('2DU60-05-1.dat', p=5, tau=0.1)