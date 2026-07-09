import sys

def solve():

    input_data = sys.stdin.read().split()
    if not input_data:
        return
    ptr = 0

    n = int(input_data[ptr])
    ptr += 1
    max_deadline = 0

    best_choices = [0] * int(1e5 + 2) 
    for i in range(1, n + 1):
        deadline = int(input_data[ptr])
        best_choices[deadline] = max(
            best_choices[deadline],
            int(input_data[ptr + 1])
        )
        max_deadline = max(
            max_deadline,
            deadline
        )
        ptr += 2
    
    total_points = 0
    for i in range(1, max_deadline + 1):
       total_points += best_choices[i] 
    print(total_points)

if __name__ == "__main__":
    solve()
