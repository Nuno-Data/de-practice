# Python Coding Questions: Strong answer: One pass with a dictionary of seen values gives O(n) instead of the O(n squared) double loop.

def two_sum(nums, target):
    seen = {}
    for i, n in enumerate(nums):
        if target - n in seen:
            return seen[target - n], i
        seen[n] = i
    return None

print(two_sum([3, 8, 11, 4], 12), two_sum([1, 2], 9))

# Output: (1, 3) None
