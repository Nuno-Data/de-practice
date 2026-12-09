# Testing and Linting in CI: Python: a tiny linter rule

import ast

code = "def f(x):\n    try:\n        return 1 / x\n    except:\n        pass\n"
bare = [n.lineno for n in ast.walk(ast.parse(code)) if isinstance(n, ast.ExceptHandler) and n.type is None]
print(bare)

# Output: [4]. A bare except hides every error, which linters report.
