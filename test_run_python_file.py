import os
from functions.run_python_file import run_python_file

print("Print calculator's usage instructions:")
print(run_python_file("calculator", "main.py"))

print("\nPrint calculator's result for adding 3 and 5:")
print(run_python_file("calculator", "main.py", ["3 + 5"]))

print("\nPrint calculator's result for running tests.py:")
print(run_python_file("calculator", "tests.py"))

print("\nAttempt to run a file not in the working directory:")
print(run_python_file("calculator", "../main.py"))

print("\nAttempt to run a non-existing file:")
print(run_python_file("calculator", "nonexistent.py"))

print("\nAttempt to run a non-Python file:")
print(run_python_file("calculator", "lorem.txt"))