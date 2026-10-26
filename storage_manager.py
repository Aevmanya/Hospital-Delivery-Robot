import os
import csv
from datetime import datetime

class StorageManager:
    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        self.logs_dir = os.path.join(self.data_dir, "logs")
        
        # Ensure directories exist
        os.makedirs(self.logs_dir, exist_ok=True)
        
        self.log_file = os.path.join(self.logs_dir, "delivery_history.csv")
        self._initialize_csv()

    def _initialize_csv(self):
        # Create CSV with headers if it doesn't exist
        headers = [
            "timestamp", "selected_room", "dispatch_time", "arrival_time",
            "obstacle_detected", "obstacle_count", "rfid_attempt_status",
            "rfid_attempts", "tray_unlocked", "package_removed",
            "package_removal_time", "timeout_return", "return_initiated_time",
            "return_completed_time", "delivery_duration", "return_duration",
            "total_duration", "battery_before", "battery_after",
            "failure_event", "error_description"
        ]
        if not os.path.exists(self.log_file):
            try:
                with open(self.log_file, "w", newline="") as f:
                    writer = csv.writer(f)
                    writer.writerow(headers)
            except Exception as e:
                print(f"Error initializing CSV log: {e}")

    def append_delivery_log(self, mission_data):
        """Append a completed mission dict to the CSV log."""
        try:
            with open(self.log_file, "a", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=mission_data.keys())
                writer.writerow(mission_data)
            return True
        except Exception as e:
            print(f"Error appending to CSV log: {e}")
            return False

    def get_log_file_path(self):
        return self.log_file
