# So sánh OR-Tools: CP-SAT (`cp_model`) vs GLOP (`pywraplp`)

Bảng so sánh chi tiết cú pháp giữa bộ giải Constraint Programming (CP-SAT) và bộ giải Linear Programming (GLOP/pywraplp).

## 1. Import và Khởi tạo

| Bước | CP-SAT (Số nguyên / Ràng buộc logic) | GLOP (Số thực / Tối ưu tuyến tính) |
| :--- | :--- | :--- |
| **Import** | `from ortools.sat.python import cp_model` | `from ortools.linear_solver import pywraplp` |
| **Khởi tạo** | `model = cp_model.CpModel()`<br>`solver = cp_model.CpSolver()` | `solver = pywraplp.Solver.CreateSolver('GLOP')` |

## 2. Khai báo biến (Variables)

| Cú pháp | CP-SAT (`cp_model`) | GLOP (`pywraplp`) |
| :--- | :--- | :--- |
| **Biến số nguyên** | `x = model.NewIntVar(0, 10, 'x')` | `x = solver.IntVar(0, 10, 'x')` *(GLOP giải kiểu số thực, dùng IntVar cần solver MIP)* |
| **Biến Bool (0/1)** | `y = model.NewBoolVar('y')` | `y = solver.BoolVar('y')` |
| **Biến số thập phân** | ❌ **Không hỗ trợ** (Báo lỗi nếu ép kiểu float) | `z = solver.NumVar(0.0, 10.5, 'z')` |

## 3. Thêm ràng buộc cơ bản (Linear Constraints)

| Cú pháp | CP-SAT (`cp_model`) | GLOP (`pywraplp`) |
| :--- | :--- | :--- |
| **Dùng toán tử trực tiếp** | `model.Add(3 * x + 2 * y <= 15)` | `solver.Add(3 * x + 2 * y <= 15)` |
| **Cộng mảng (Sum)** | `model.Add(sum(X) == 10)` | `solver.Add(solver.Sum(X) == 10)` (hoặc dùng `sum(X)`) |
| **Khai báo qua cấu trúc**<br>*(Cho vòng lặp / ma trận)* | *Không phổ biến, thường viết bằng Generator expression* | `ct = solver.Constraint(-solver.infinity(), 15)`<br>`ct.SetCoefficient(x, 3)`<br>`ct.SetCoefficient(y, 2)` |

## 4. Thiết lập Hàm mục tiêu (Objective)

| Cú pháp | CP-SAT (`cp_model`) | GLOP (`pywraplp`) |
| :--- | :--- | :--- |
| **Cực đại (Maximize)** | `model.Maximize(5 * x + y)` | `solver.Maximize(5 * x + y)` |
| **Cực tiểu (Minimize)** | `model.Minimize(x - y)` | `solver.Minimize(x - y)` |
| **Thiết lập thủ công** | *Không cần thiết* | `obj = solver.Objective()`<br>`obj.SetCoefficient(x, 5)`<br>`obj.SetMaximization()` |

## 5. Lệnh Giải và Lấy kết quả

| Bước | CP-SAT (`cp_model`) | GLOP (`pywraplp`) |
| :--- | :--- | :--- |
| **Chạy giải** | `status = solver.Solve(model)` | `status = solver.Solve()` |
| **Kiểm tra trạng thái** | `status == cp_model.OPTIMAL`<br>`status == cp_model.FEASIBLE` | `status == pywraplp.Solver.OPTIMAL`<br>`status == pywraplp.Solver.FEASIBLE` |
| **Giá trị hàm mục tiêu** | `solver.ObjectiveValue()` | `solver.Objective().Value()` |
| **Giá trị của biến $x$** | `solver.Value(x)` | `x.solution_value()` |

---

## 6. CÁC RÀNG BUỘC LOGIC VÀ TOÀN CỤC (GLOBAL CONSTRAINTS)

Đây là điểm khác biệt lớn nhất giữa 2 thư viện. **CP-SAT hỗ trợ sẵn** các ràng buộc phức tạp dưới dạng hàm (Syntax Sugar). Trong khi đó, **GLOP / pywraplp (Quy hoạch tuyến tính) KHÔNG HỖ TRỢ** các hàm này. 

Nếu bạn giải bài toán bằng `pywraplp`, bạn phải tự dùng toán học (phương pháp Big-M, thêm biến giả, MTZ formulation) để mô hình hóa lại những logic này (Rất phức tạp và chỉ giải được nếu đổi GLOP sang bộ giải MIP (Mixed Integer Programming) như SCIP/CBC).

| Loại Ràng buộc | Cú pháp CP-SAT (Có sẵn cực kỳ tiện) | LP / GLOP (`pywraplp`) |
| :--- | :--- | :--- |
| **Mọi phần tử khác nhau**<br>*(All Different)* | `model.AddAllDifferent([x, y, z])` | ❌ **Không có sẵn.** Phải mô hình bằng $O(N^2)$ biến boolean và ràng buộc phụ. |
| **Kéo theo (If ... Then ...)**<br>*(Logical Implication)* | `model.Add(x == 1).OnlyEnforceIf(b)`<br>`model.Add(x == 0).OnlyEnforceIf(b.Not())`<br>*(Nếu b=1 thì x=1)* | ❌ **Không có sẵn.** Phải dùng hằng số vô cùng lớn (Big-M). VD:<br>`solver.Add(x - 1 <= M * (1 - b))` |
| **Chu trình (Hamiltonian)**<br>*(Circuit / TSP)* | `model.AddCircuit([(u, v, lit), ...])` | ❌ **Không có sẵn.** Phải tự code Sub-tour elimination (Miller-Tucker-Zemlin). |
| **Max / Min của mảng** | `model.AddMaxEquality(z, [x, y])` | ❌ **Không có sẵn.** Phải tự ép: `z >= x`, `z >= y` + Biến bool chỉ thị. |
| **Giá trị tuyệt đối** | `model.AddAbsEquality(z, x)` | ❌ **Không có sẵn.** Phải tách thành 2 phương trình tuyến tính. |
| **Ràng buộc mảng (Element)** | `model.AddElement(index_var, array, target_var)` | ❌ **Không có sẵn.** |

> 💡 **Kết luận chung:** 
> - Nếu bài toán của bạn dính đến logic (Nếu A thì B), phép toán mảng (AllDifferent), đường đi đồ thị (Circuit) 👉 **Bắt buộc dùng CP-SAT**. 
> - Nếu bài toán của bạn có các tham số số thập phân, tiền tệ lẻ, phân số, và thuần túy là hệ phương trình bậc 1 👉 **Bắt buộc dùng GLOP (`pywraplp`)**.
