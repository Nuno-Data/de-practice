# Data Quality Dimensions: Python: dimension scores against thresholds

scores = {"completeness": 99.2, "uniqueness": 100.0, "validity": 97.5}
limits = {"completeness": 99.0, "uniqueness": 100.0, "validity": 98.0}
print([d for d in scores if scores[d] < limits[d]])

# Output: ['validity']
