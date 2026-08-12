import os
import time
import threading
from datetime import datetime
from db_connection import get_connection, load_settings

class AutoBackupService:
    def __init__(self):
        self._running = False
        self._thread = None

    def start(self):
        if not self._running:
            self._running = True
            self._thread = threading.Thread(target=self._run_loop, daemon=True)
            self._thread.start()
            print("Auto-Backup Service started.")

    def stop(self):
        self._running = False
        if self._thread:
            self._thread.join(timeout=2)

    def _run_loop(self):
        while self._running:
            config = load_settings()
            target_time = config.get('auto_backup_time', None)
            target_folder = config.get('auto_backup_folder', "D:\\LabBackups")
            
            if target_time:
                current_time = datetime.now().strftime("%H:%M")
                if current_time == target_time:
                    # Time to backup! Don't trigger again for this minute
                    self._perform_backup(target_folder)
                    time.sleep(60)
            
            # Check every 20 seconds
            time.sleep(20)

    def _perform_backup(self, dir_path):
        os.makedirs(dir_path, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"auto_backup_{timestamp}.bak"
        full_path = os.path.join(dir_path, filename)
        
        try:
            conn, conn_type = get_connection()
            if not conn:
                return
            
            conn.autocommit = True
            cursor = conn.cursor()
            query = f"BACKUP DATABASE Laboratory TO DISK = '{full_path}'"
            cursor.execute(query)
            conn.close()
            print(f"Auto-backup successful: {full_path}")
        except Exception as e:
            print(f"Auto-backup failed: {e}")

# Global instance
auto_backup_service = AutoBackupService()
