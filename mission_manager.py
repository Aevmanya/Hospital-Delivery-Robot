import time
from datetime import datetime

class MissionManager:
    def __init__(self, storage_manager, uart_handler, speaker_handler, config_module):
        self.storage = storage_manager
        self.uart = uart_handler
        self.speaker = speaker_handler
        self.config = config_module
        self.reset_mission()
        
    def reset_mission(self):
        self.mission = {
            "timestamp": "",
            "selected_room": "",
            "dispatch_time": "",
            "arrival_time": "",
            "obstacle_detected": "No",
            "obstacle_count": 0,
            "rfid_attempt_status": "",
            "rfid_attempts": 0,
            "tray_unlocked": "No",
            "package_removed": "No",
            "package_removal_time": "",
            "timeout_return": "No",
            "return_initiated_time": "",
            "return_completed_time": "",
            "delivery_duration": "",
            "return_duration": "",
            "total_duration": "",
            "battery_before": "",
            "battery_after": "",
            "failure_event": "No",
            "error_description": ""
        }
        self.active = False
        self.state = "IDLE"
        self.dispatch_ts = 0
        self.arrival_ts = 0
        self.return_ts = 0
        self.room_wait_start = 0
        
    def dispatch(self, destination_name, battery_pct):
        self.reset_mission()
        self.active = True
        self.state = "NAVIGATING_TO_DEST"
        self.dispatch_ts = time.time()
        
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.mission["timestamp"] = now_str
        self.mission["dispatch_time"] = now_str
        self.mission["selected_room"] = destination_name
        self.mission["battery_before"] = battery_pct
        
    def on_obstacle_detected(self):
        if self.active:
            self.mission["obstacle_detected"] = "Yes"
            self.mission["obstacle_count"] += 1
            
    def on_arrival(self):
        if self.active and self.state == "NAVIGATING_TO_DEST":
            self.state = "WAITING_FOR_RFID"
            self.arrival_ts = time.time()
            self.mission["arrival_time"] = datetime.now().strftime("%H:%M:%S")
            self.mission["delivery_duration"] = str(round(self.arrival_ts - self.dispatch_ts, 1)) + "s"
            
    def on_rfid_attempt(self, is_valid):
        if self.active and self.state == "WAITING_FOR_RFID":
            self.mission["rfid_attempts"] += 1
            if is_valid:
                self.mission["rfid_attempt_status"] = "Valid"
                self.mission["tray_unlocked"] = "Yes"
                self.state = "WAITING_FOR_REMOVAL"
                self.room_wait_start = time.time()
            else:
                self.mission["rfid_attempt_status"] = "Invalid"
                
    def on_tray_update(self, tray_has_medicine, lock_callback):
        if self.active and self.state == "WAITING_FOR_REMOVAL":
            print(f"[MissionManager] on_tray_update called. tray_has_medicine={tray_has_medicine}")
            # If medicine was removed
            if not tray_has_medicine:
                print(f"[MissionManager] Package removed detected. Waiting 20s before returning home.")
                self.mission["package_removed"] = "Yes"
                self.mission["package_removal_time"] = datetime.now().strftime("%H:%M:%S")
                self.state = "WAITING_TO_RETURN"
                self.removal_time = time.time()
                self.lock_callback_ref = lock_callback

    def tick(self, lock_callback):
        if self.active and self.state == "WAITING_FOR_REMOVAL":
            elapsed = time.time() - self.room_wait_start
            if int(elapsed) % 10 == 0:  # Print every 10s to avoid spam
                print(f"[MissionManager] tick: Waiting for removal... elapsed={elapsed:.1f}s")
                
            # Check timeout (60 seconds to remove package after unlock)
            if elapsed > 60:
                print(f"[MissionManager] 60-second timeout reached! Dispatching home.")
                self.mission["timeout_return"] = "Yes"
                self.mission["error_description"] = "Package not removed in 60s"
                lock_callback()
                self._dispatch_home()

        elif self.active and self.state == "WAITING_TO_RETURN":
            elapsed = time.time() - self.removal_time
            if elapsed > 20:
                print(f"[MissionManager] 20-second delay finished. Locking and dispatching home.")
                self.lock_callback_ref()
                self._dispatch_home()
                    
    def _dispatch_home(self):
        self.state = "NAVIGATING_HOME"
        self.return_ts = time.time()
        self.mission["return_initiated_time"] = datetime.now().strftime("%H:%M:%S")
        self.uart.write("H\n")
        self.speaker.play(self.config.HEADING_HOME_SOUND)
        
    def on_return_home(self, battery_pct):
        if self.active and self.state == "NAVIGATING_HOME":
            end_ts = time.time()
            self.mission["return_completed_time"] = datetime.now().strftime("%H:%M:%S")
            self.mission["return_duration"] = str(round(end_ts - self.return_ts, 1)) + "s"
            self.mission["total_duration"] = str(round(end_ts - self.dispatch_ts, 1)) + "s"
            self.mission["battery_after"] = battery_pct
            
            # Save log
            self.storage.append_delivery_log(self.mission)
            self.active = False
            self.state = "IDLE"
            
    def abort_mission(self, reason):
        if self.active:
            self.mission["failure_event"] = "Yes"
            self.mission["error_description"] = reason
            self.storage.append_delivery_log(self.mission)
            self.active = False
            self.state = "IDLE"
