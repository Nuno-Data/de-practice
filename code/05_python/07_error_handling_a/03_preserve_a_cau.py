# Error Handling and Logging: Preserve a cause

class LoadError(Exception):
    pass

try:
    try:
        int("bad")
    except ValueError as error:
        raise LoadError("could not load row") from error
except LoadError as error:
    print(error, type(error.__cause__).__name__)

# Output: could not load row ValueError
