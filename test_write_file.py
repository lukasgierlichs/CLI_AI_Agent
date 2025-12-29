import os
from functions.write_file import write_file

print("Result for writing test1:")
print(write_file("calculator", "lorem.txt", "wait, this isn't lorem ipsum"))

print("\nResult for writing test2:")
print(write_file("calculator", "pkg/morelorem.txt", "lorem ipsum dolor sit amet"))

print("\nResult for writing test3:")
print(write_file("calculator", "/tmp/temp.txt", "this should not be allowed"))