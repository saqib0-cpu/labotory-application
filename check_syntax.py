import os
import py_compile
import sys

def check_syntax():
    py_files = [f for f in os.listdir('.') if f.endswith('.py')]
    for file in py_files:
        if file == 'check_syntax.py':
            continue
        try:
            py_compile.compile(file, doraise=True)
            print(f"[OK] {file}")
        except py_compile.PyCompileError as e:
            print(f"[ERROR] {file}: Syntax Error")
            print(e)
        except Exception as e:
            print(f"[?] {file}: Error {e}")

if __name__ == "__main__":
    check_syntax()
