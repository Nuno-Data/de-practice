# MLflow Basics: Python: detect training-serving differences

training, serving = {"age": "int", "city": "str"}, {"age": "str", "city": "str"}
print([name for name in training if training[name] != serving.get(name)])

# Output: ['age']
