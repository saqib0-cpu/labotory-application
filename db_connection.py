import os, json, pyodbc

SETTINGS_PATH = os.path.join(os.path.expanduser("~"), "LaboratoryReceipts", "settings.json")

def load_settings():
    if os.path.exists(SETTINGS_PATH):
        with open(SETTINGS_PATH, "r") as f:
            return json.load(f)
    return {
        "mode": "local",
        "server": "DESKTOP-G8104LP\\SQLEXPRESS",
        "port": "1433",
        "db_name": "Laboratory"
    }

def save_settings(config):
    os.makedirs(os.path.dirname(SETTINGS_PATH), exist_ok=True)
    with open(SETTINGS_PATH, "w") as f:
        json.dump(config, f, indent=4)

def get_connection():
    config = load_settings()
    mode = config.get("mode", "local")

    if mode == "local":
        server = config.get('server', r"DESKTOP-G8104LP\SQLEXPRESS")
        port = config.get('port', '1433')
        database = config.get('db_name', 'Laboratory')

        conn_str = (
            f"Driver={{ODBC Driver 17 for SQL Server}};"
            f"Server={server},{port};"
            f"Database={database};"
            "Trusted_Connection=yes;"
        )
        return pyodbc.connect(conn_str), "local"

    elif mode == "remote":
        server = config.get('server', '127.0.0.1')
        port = config.get('port', '1433')
        database = config.get('db_name', 'Laboratory')
        uid = config.get('db_user', 'sa')
        pwd = config.get('db_pass', '')

        conn_str = (
            f"Driver={{ODBC Driver 17 for SQL Server}};"
            f"Server={server},{port};"
            f"Database={database};"
            f"UID={uid};PWD={pwd};"
        )
        return pyodbc.connect(conn_str), "remote"

    else:
        raise ValueError("Unknown mode in settings.json")
