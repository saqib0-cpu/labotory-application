import sys
import os
import subprocess

def check_package(package_name):
    try:
        import importlib
        importlib.import_module(package_name)
        print(f"[OK] {package_name} is importable.")
        return True
    except ImportError as e:
        print(f"[ERROR] Could not import {package_name}: {e}")
        return False

def diagnostic():
    print(f"Python version: {sys.version}")
    print(f"Python executable: {sys.executable}")
    print("\n--- sys.path ---")
    for p in sys.path:
        print(p)
    
    print("\n--- Checking Imports ---")
    pyqt5_ok = check_package("PyQt5.QtWidgets")
    pandas_ok = check_package("pandas")
    sklearn_ok = check_package("sklearn")
    
    if not pyqt5_ok:
        print("\n--- Attempting to find PyQt5 in AppData ---")
        appdata_path = os.path.join(os.environ['APPDATA'], 'Python', 'Python314', 'site-packages')
        if os.path.exists(appdata_path):
            print(f"Found PyQt5 path: {appdata_path}")
            if appdata_path not in sys.path:
                print("Adding to sys.path...")
                sys.path.append(appdata_path)
                if check_package("PyQt5.QtWidgets"):
                    print("[FIX] Adding the AppData path fixed the import!")
        else:
            print(f"AppData path {appdata_path} does not exist.")

if __name__ == "__main__":
    diagnostic()
