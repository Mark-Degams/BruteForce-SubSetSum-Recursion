PSEUDOCODE = """\
FUNCTION DFS(index, currentSum, target, set, subset, results)

    IF index == length(set) THEN
        IF currentSum == target THEN
            ADD copy(subset) TO results
        ENDIF
        RETURN
    ENDIF

    ADD set[index] TO subset
    DFS(index + 1, currentSum + set[index], target, set, subset, results)

    REMOVE last element FROM subset
    DFS(index + 1, currentSum, target, set, subset, results)

END FUNCTION


FUNCTION SubsetSum(set, target)

    index      ← 0
    currentSum ← 0
    results    ← EMPTY LIST
    subset     ← EMPTY LIST

    DFS(index, currentSum, target, set, subset, results)

    RETURN results

END FUNCTION"""


IMPLEMENTATIONS = {
    "Python": """\
def dfs(index, current_sum, target, nums, subset, results):
    if index == len(nums):
        if current_sum == target:
            results.append(subset.copy())
        return

    subset.append(nums[index])
    dfs(index + 1, current_sum + nums[index], target, nums, subset, results)

    subset.pop()
    dfs(index + 1, current_sum, target, nums, subset, results)


def subset_sum(nums, target):
    index       = 0
    current_sum = 0
    results     = []
    subset      = []
    dfs(index, current_sum, target, nums, subset, results)
    return results


nums   = [3, 4, 2]
target = 5

solutions = subset_sum(nums, target)
print("Subsets that sum to", target, ":")
for s in solutions:
    print(s)""",

    "C": """\
#include <stdio.h>
#include <string.h>

#define MAX_RESULTS 100
#define MAX_SIZE    50

int results[MAX_RESULTS][MAX_SIZE];
int result_sizes[MAX_RESULTS];
int result_count = 0;

void dfs(int index, int current_sum, int target,
         int *nums, int n,
         int *subset, int subset_size) {

    if (index == n) {
        if (current_sum == target) {
            memcpy(results[result_count], subset,
                   subset_size * sizeof(int));
            result_sizes[result_count] = subset_size;
            result_count++;
        }
        return;
    }

    subset[subset_size] = nums[index];
    dfs(index + 1, current_sum + nums[index],
        target, nums, n, subset, subset_size + 1);

    dfs(index + 1, current_sum,
        target, nums, n, subset, subset_size);
}

int main() {
    int nums[]  = {3, 4, 2};
    int n       = 3;
    int target  = 5;
    int subset[MAX_SIZE];

    dfs(0, 0, target, nums, n, subset, 0);

    printf("Subsets that sum to %d:\\n", target);
    for (int i = 0; i < result_count; i++) {
        printf("[");
        for (int j = 0; j < result_sizes[i]; j++) {
            printf("%d", results[i][j]);
            if (j < result_sizes[i] - 1) printf(", ");
        }
        printf("]\\n");
    }
    return 0;
}""",

    "C++": """\
#include <iostream>
#include <vector>
using namespace std;

void dfs(int index, int current_sum, int target,
         const vector<int>& nums,
         vector<int>& subset,
         vector<vector<int>>& results) {

    if (index == (int)nums.size()) {
        if (current_sum == target)
            results.push_back(subset);
        return;
    }

    subset.push_back(nums[index]);
    dfs(index + 1, current_sum + nums[index],
        target, nums, subset, results);

    subset.pop_back();
    dfs(index + 1, current_sum,
        target, nums, subset, results);
}

vector<vector<int>> subset_sum(const vector<int>& nums, int target) {
    vector<vector<int>> results;
    vector<int>         subset;
    dfs(0, 0, target, nums, subset, results);
    return results;
}

int main() {
    vector<int> nums   = {3, 4, 2};
    int         target = 5;

    auto solutions = subset_sum(nums, target);

    cout << "Subsets that sum to " << target << ":" << endl;
    for (auto& s : solutions) {
        cout << "[";
        for (int i = 0; i < (int)s.size(); i++) {
            cout << s[i];
            if (i < (int)s.size() - 1) cout << ", ";
        }
        cout << "]" << endl;
    }
    return 0;
}""",

    "Java": """\
import java.util.ArrayList;
import java.util.List;

public class SubsetSum {

    static void dfs(int index, int currentSum, int target,
                    int[] nums,
                    List<Integer> subset,
                    List<List<Integer>> results) {

        if (index == nums.length) {
            if (currentSum == target)
                results.add(new ArrayList<>(subset));
            return;
        }

        subset.add(nums[index]);
        dfs(index + 1, currentSum + nums[index],
            target, nums, subset, results);

        subset.remove(subset.size() - 1);
        dfs(index + 1, currentSum,
            target, nums, subset, results);
    }

    static List<List<Integer>> subsetSum(int[] nums, int target) {
        List<List<Integer>> results = new ArrayList<>();
        List<Integer>       subset  = new ArrayList<>();
        dfs(0, 0, target, nums, subset, results);
        return results;
    }

    public static void main(String[] args) {
        int[] nums   = {3, 4, 2};
        int   target = 5;

        List<List<Integer>> solutions = subsetSum(nums, target);

        System.out.println("Subsets that sum to " + target + ":");
        for (List<Integer> s : solutions)
            System.out.println(s);
    }
}""",
}
