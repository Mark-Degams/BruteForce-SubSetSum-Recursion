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

    index = 0
    current_sum = 0
    results = []
    subset = []

    dfs(index, current_sum, target, nums, subset, results)

    return results

nums = [3,4,2]
target = 5

solutions = subset_sum(nums, target)

print("Subsets that sum to", target, ":")
for s in solutions:
    print(s)