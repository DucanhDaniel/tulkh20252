#include <bits/stdc++.h>
#define MAX 1007
using namespace std;

int n, cost[MAX][MAX];

int sol[MAX];
int next_sol[15][MAX];

void copy_sol(int ckp = 1, int id = 0) {
	for (int i = 1; i <= n; i++) {
		if (ckp == 1)
			next_sol[id][i] = sol[i];
		else 
			sol[i] = next_sol[id][i];
	}
}

void print_sol(int solution[]) {
	for (int i = 1; i <= n; i++) {
		cout << solution[i] << " ";
	}
	cout << endl;
}

void swap_sol(int id) {
	int i = rand() % n + 1;
	int j = rand() % n + 1;

	copy_sol(1, id);
	int tmp = next_sol[id][i];
	next_sol[id][i] = next_sol[id][j];
	next_sol[id][j] = tmp;
}

void reverse_sol(int id) {
	int i = rand() % n + 1;
	int j = rand() % n + 1;

	copy_sol(1, id);
	reverse(next_sol[id] + i, next_sol[id] + j + 1);
}

int cal_cost(int solution[]) {
	int total_cost = 0;
	for (int i = 0; i < n; i++) {
		total_cost += cost[solution[i]][solution[i + 1]];
	}
	return total_cost + cost[solution[n]][solution[1]];
}
int main() {
	freopen("test.in", "r", stdin);
	cin >> n;
	for (int i = 1; i <= n; i++) 
		for (int j = 1; j <= n; j++) {
			cin >> cost[i][j];
		}

	for (int i = 1; i <= n; i++) {
		sol[i] = i;
	}

	int best_cost = cal_cost(sol);

	int total_iterations = 0;
	while (total_iterations <= 200000) {
		total_iterations++;

		for (int i = 0; i < 15; i++) {
			int qd = i % 2;
			if (qd) swap_sol(i);
			else reverse_sol(i);

			int current_cost = cal_cost(next_sol[i]);

			if (current_cost <= best_cost) { 
				copy_sol(0, i);
				best_cost = current_cost;
			}

		}
	}

	cout << n << endl;
	// cout << best_cost << endl;
	print_sol(sol);

	return 0;
}