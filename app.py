# -*- coding: utf-8 -*-

import _collections_abc
import time
import threading
import atexit
import signal
import sys
from collections import deque
from datetime import datetime

try:
    import psutil
except ImportError:
    psutil = None

from flask import (
    Flask,
    Response,
    jsonify,
    render_template,
    request
)

import RPi.GPIO as GPIO

import config

from hardware import (
    Camera,
    LEDs,
    UART,
    Speaker,
    LCD,
    MFRC522,
    Lock
)

from storage_manager import StorageManager
from mission_manager import MissionManager


# ============================================================
# Flask
# ============================================================

app = Flask(__name__)


# ============================================================
# GPIO
# ============================================================

GPIO.setmode(GPIO.BCM)


# ============================================================
# Hardware
# ============================================================

front_camera = Camera(
    config.FRONT_CAMERA,
    config.CAMERA_WIDTH,
    config.CAMERA_HEIGHT,
    config.CAMERA_FPS,
    config.JPEG_QUALITY
)


rear_camera = Camera(
    config.REAR_CAMERA,
    config.CAMERA_WIDTH,
    config.CAMERA_HEIGHT,
    config.CAMERA_FPS,
    config.JPEG_QUALITY
)


leds = LEDs(
    config.GREEN_LED_PIN,
    config.RED_LED_PIN
)


uart = UART(
    config.UART_DEVICE,
    config.UART_BAUDRATE
)


speaker = Speaker()


lcd = LCD(
    config.LCD_I2C_ADDRESS
)


rfid = MFRC522(
    config.RFID_SPI_BUS,
    config.RFID_SPI_DEVICE,
    config.RFID_RST_PIN
)

lock = Lock(
    config.LOCK_PIN
)

storage_manager = StorageManager()
mission_manager = MissionManager(storage_manager, uart, speaker, config)

# ============================================================
# Robot State
# ============================================================

state = {

    "system": "Online",

    "rfid_status": "Waiting",
    "rfid_uid": "--",

    "serial_rx": "--",
    "serial_tx": "--",

    "speaker": "Ready",

    "destination": "Home",
    "tray_status": "Empty",
    "running_status": "Stopped",
    "lock_status": "Locked",
    "obstacle_status": "Clear",
    "battery": 85,  # Mocked
    "wifi_signal": -45 # Mocked
}

# ============================================================
# Logs & History
# ============================================================

MAX_LOGS = 100
system_logs = deque(maxlen=MAX_LOGS)
delivery_history = deque(maxlen=MAX_LOGS)

def add_log(level, module, message):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    system_logs.appendleft({
        "timestamp": timestamp,
        "level": level,
        "module": module,
        "message": message
    })
    print(f"[{level}] [{module}] {message}")

def add_history(event, destination, status):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    delivery_history.appendleft({
        "timestamp": timestamp,
        "event": event,
        "destination": destination,
        "status": status
    })

add_log("INFO", "System", "Server started.")

def format_uid(uid_list):
    if not uid_list:
        return ""
    if isinstance(uid_list, str):
        return uid_list.replace(":", "").upper()
    
    # If it's a list of strings (like individual characters)
    if all(isinstance(x, str) for x in uid_list):
        return "".join(uid_list).upper()
        
    # If it's a list of integers (standard MFRC522)
    try:
        return "".join("{:02X}".format(int(x)) for x in uid_list)
    except Exception:
        return "".join(str(x) for x in uid_list).upper()

MASTER_UID = format_uid(config.RFID_UID_MASTER)
ROOM1_UID = format_uid(config.RFID_UID_ROOM1)
ROOM2_UID = format_uid(config.RFID_UID_ROOM2)
ROOM3_UID = format_uid(config.RFID_UID_ROOM3)
HOME_UID = format_uid(config.RFID_UID_HOME)

def lock_timer_callback():
    lock.lock()
    state["lock_status"] = "Locked"
    print("Lock engaged.")

# ============================================================
# LCD
# ============================================================

def update_lcd():
    """
    Rotates between two LCD screens every 3 seconds:
      Screen A (Status):          Screen B (Sensors):
        Line1: Dest: <dest>         Line1: Tray: <tray_status>
        Line2: Status: <run>        Line2: Obst: <obstacle>
        Line3: Lock: <lock>         Line3: RFID: <rfid_status>
        Line4: MedBot v1.0         Line4: UID: <rfid_uid>
    """
    screen = 0

    while True:

        try:

            if screen == 0:
                dest = state["destination"][:14]
                run  = state["running_status"][:12]
                lk   = state["lock_status"][:13]

                lcd.write(
                    "Dest: " + dest,
                    "Status: " + run,
                    "Lock:  " + lk,
                    "MedBot v1.0"
                )

            else:
                tray = state["tray_status"][:13]
                obs  = state["obstacle_status"][:13]
                rfid = state["rfid_status"][:13]
                
                try:
                    import os
                    ip = os.popen('hostname -I').read().strip().split()[0]
                except:
                    ip = "No IP"

                lcd.write(
                    "Tray: " + tray,
                    "Obst: " + obs,
                    "RFID: " + rfid,
                    "IP: " + ip[:16]
                )

            screen = 1 - screen   # toggle 0 -> 1 -> 0

        except Exception as lcd_err:
            print("LCD error: {}".format(lcd_err))

        time.sleep(3)



# ============================================================
# RFID
# ============================================================

def rfid_loop():

    last_uid = None

    while True:

        try:

            uid = rfid.read_uid()

            if uid:

                if uid != last_uid:

                    scanned_uid = format_uid(uid)

                    print("\n==========================================")
                    print(f"RAW RFID TAG DETECTED: {scanned_uid}")
                    print("==========================================\n")

                    state["rfid_uid"] = scanned_uid

                    state[
                        "rfid_status"
                    ] = "Detected"

                    last_uid = uid

                    dest = state.get("destination", "Home")
                    is_running = state.get("running_status", "Stopped")
                    
                    authorized = False
                    if scanned_uid == MASTER_UID:
                        authorized = True
                    elif is_running in ("Stopped", "Waiting"):
                        if dest == "Room 1" and scanned_uid == ROOM1_UID: authorized = True
                        elif dest == "Room 2" and scanned_uid == ROOM2_UID: authorized = True
                        elif dest == "Room 3" and scanned_uid == ROOM3_UID: authorized = True
                        elif dest == "Home" and scanned_uid == HOME_UID: authorized = True
                        
                    if authorized:
                        leds.green(True)
                        leds.red(False)
                        print("Access Granted. Unlocking.")
                        add_log("INFO", "RFID", f"Access Granted for UID {format_uid(uid)}")
                        speaker.play(config.ACCESS_GRANTED_SOUND)
                        state["lock_status"] = "Unlocked"
                        lock.unlock()
                        mission_manager.on_rfid_attempt(True)
                        # Remove timer lock, mission manager will lock it when removed or timeout
                        # threading.Timer(config.UNLOCK_DURATION, lock_timer_callback).start()
                    else:
                        leds.green(False)
                        leds.red(True)
                        print("Access Denied.")
                        add_log("WARNING", "RFID", f"Access Denied for UID {format_uid(uid)}")
                        speaker.play(config.INVALID_CARD_SOUND)
                        mission_manager.on_rfid_attempt(False)

            else:

                last_uid = None

                state[
                    "rfid_status"
                ] = "Waiting"

        except Exception as error:

            print(
                "RFID error: {}".format(
                    error
                )
            )

            state[
                "rfid_status"
            ] = "Error"

        time.sleep(0.1)


# ============================================================
# Serial Parsing
# ============================================================

def parse_serial_loop():
    last_processed = ""
    while True:
        current_rx = uart.last_rx
        if current_rx and current_rx != last_processed:
            last_processed = current_rx
            parts = current_rx.split(',')
            if len(parts) >= 4:
                try:
                    tray = int(parts[0])
                    dest_id = int(parts[1])
                    run_stat = int(parts[2])
                    obs_stat = int(parts[3])
                    
                    if len(parts) >= 5:
                        state["battery"] = int(parts[4])
                    
                    tray_has_meds = (tray == 1)
                    state["tray_status"] = "Medicine Present" if tray_has_meds else "Empty"
                    
                    # Mission Manager updates
                    mission_manager.on_tray_update(tray_has_meds, lambda: lock.lock() or state.update({"lock_status": "Locked"}))
                    
                    if run_stat == 1:
                        state["running_status"] = "Moving"
                    elif run_stat == 2:
                        if state["running_status"] != "Waiting":
                            speaker.play(config.DELIVERY_COMPLETE_SOUND)
                            mission_manager.on_arrival()
                        state["running_status"] = "Waiting"
                    elif run_stat == 3:
                        state["running_status"] = "Manual Control"
                        leds.red(True)
                        leds.green(True)
                    else:
                        if state["running_status"] != "Stopped" and dest_id == 4:
                            mission_manager.on_return_home(state["battery"])
                        state["running_status"] = "Stopped"
                    
                    new_obs = "Detected" if obs_stat == 1 else "Clear"
                    if new_obs == "Detected" and state["obstacle_status"] == "Clear":
                        speaker.play(config.OBSTACLE_SOUND)
                        add_log("WARNING", "Sensors", "Obstacle Detected!")
                        mission_manager.on_obstacle_detected()
                    elif new_obs == "Clear" and state["obstacle_status"] == "Detected":
                        add_log("INFO", "Sensors", "Obstacle Cleared.")
                    state["obstacle_status"] = new_obs
                    
                    if dest_id == 1:
                        state["destination"] = "Room 1"
                    elif dest_id == 2:
                        state["destination"] = "Room 2"
                    elif dest_id == 3:
                        state["destination"] = "Room 3"
                    elif dest_id == 4:
                        state["destination"] = "Home"
                except Exception as e:
                    pass
        
        # Evaluate timeouts independently of serial updates
        mission_manager.tick(lambda: lock.lock() or state.update({"lock_status": "Locked"}))
        
        time.sleep(0.1)


# ============================================================
# Camera Streaming
# ============================================================

def camera_stream(camera):

    while True:

        frame = camera.get_jpeg()

        if frame is None:

            continue

        yield (
            b"--frame\r\n"
            b"Content-Type: image/jpeg\r\n"
            b"Content-Length: "
            + str(len(frame)).encode()
            + b"\r\n\r\n"
            + frame
            + b"\r\n"
        )


# ============================================================
# Web Page
# ============================================================

@app.route("/")
def index():

    return render_template(
        "index.html"
    )


# ============================================================
# Cameras
# ============================================================

@app.route("/camera/front")
def front_camera_stream():

    return Response(
        camera_stream(
            front_camera
        ),
        mimetype=(
            "multipart/x-mixed-replace;"
            " boundary=frame"
        )
    )


@app.route("/camera/rear")
def rear_camera_stream():

    return Response(
        camera_stream(
            rear_camera
        ),
        mimetype=(
            "multipart/x-mixed-replace;"
            " boundary=frame"
        )
    )


# ============================================================
# Status
# ============================================================

@app.route("/api/status")
def status():

    state["serial_rx"] = (
        uart.last_rx
    )

    state["serial_tx"] = (
        uart.last_tx
    )

    state["speaker"] = (
        speaker.status
    )

    # Add system stats
    state["system_stats"] = {
        "cpu_percent": psutil.cpu_percent() if psutil else 0,
        "ram_percent": psutil.virtual_memory().percent if psutil else 0,
        "disk_percent": psutil.disk_usage('/').percent if psutil else 0,
    }
    
    try:
        # Raspberry Pi specific temp
        with open("/sys/class/thermal/thermal_zone0/temp", "r") as f:
            temp = int(f.read()) / 1000.0
            state["system_stats"]["temperature"] = round(temp, 1)
    except:
        state["system_stats"]["temperature"] = 0

    return jsonify(state)


# ============================================================
# Logs & History Endpoints
# ============================================================

@app.route("/api/logs")
def get_logs():
    return jsonify(list(system_logs))

@app.route("/api/history")
def get_history():
    return jsonify(list(delivery_history))

import os
from flask import send_file

@app.route("/api/logs/download")
def download_logs():
    path = storage_manager.get_log_file_path()
    if os.path.exists(path):
        return send_file(path, as_attachment=True, download_name="delivery_logs.csv")
    return "Log file not found", 404

# ============================================================
# Dispatch
# ============================================================

@app.route("/api/go/<room_id>")
def go_to_room(room_id):
    # Check battery first
    if state["battery"] < 10 and room_id != "home" and room_id != "stop":
        add_log("ERROR", "Navigation", "Battery critically low. Dispatch prevented.")
        return jsonify({"success": False, "error": "Battery too low"}), 400

    cmd = ""
    room_name = ""
    if room_id == "room1":
        cmd = "1\n"
        room_name = "Room 1"
        lock.lock()
        leds.red(True)
        speaker.play(config.HEADING_DEST_SOUND)
    elif room_id == "room2":
        cmd = "2\n"
        room_name = "Room 2"
        lock.lock()
        leds.red(True)
        speaker.play(config.HEADING_DEST_SOUND)
    elif room_id == "room3":
        cmd = "3\n"
        room_name = "Room 3"
        lock.lock()
        leds.red(True)
        speaker.play(config.HEADING_DEST_SOUND)
    elif room_id == "home":
        cmd = "H\n"
        room_name = "Home"
        lock.lock()
        leds.red(True)
        speaker.play(config.HEADING_HOME_SOUND)
    elif room_id == "stop":
        cmd = "S\n"
        add_log("WARNING", "Navigation", "Emergency Stop Triggered.")
        add_history("Stopped", state["destination"], "Cancelled")
        mission_manager.abort_mission("Emergency Stop")
        
    if cmd:
        if room_id != "stop":
            add_log("INFO", "Navigation", f"Dispatching to {room_id}")
            add_history("Dispatch", room_id.capitalize(), "In Progress")
            mission_manager.dispatch(room_name, state["battery"])
        uart.write(cmd)
        return jsonify({"success": True, "command": cmd.strip()})
    return jsonify({"success": False}), 400


# ============================================================
# Manual Control
# ============================================================

@app.route("/api/manual_control", methods=["POST"])
def manual_control():
    data = request.get_json(silent=True)
    if not data or "action" not in data:
        return jsonify({"success": False}), 400

    action = data["action"].upper()
    cmd = ""

    # Map actions to single char commands
    # Modes
    if action == "MODE_MANUAL": cmd = "M\n"
    elif action == "MODE_AUTO": cmd = "A\n"
    
    # Movement
    elif action == "FORWARD": cmd = "F\n"
    elif action == "BACKWARD": cmd = "K\n"
    elif action == "LEFT": cmd = "L\n"
    elif action == "RIGHT": cmd = "R\n"
    elif action == "FL": cmd = "I\n"
    elif action == "FR": cmd = "O\n"
    elif action == "BL": cmd = "J\n"
    elif action == "BR": cmd = "N\n"
    elif action == "STOP": cmd = "S\n"
    
    # Lock Control (direct RPI control)
    elif action == "LOCK":
        lock.lock()
        state["lock_status"] = "Locked"
        state["last_manual_cmd"] = "LOCK"
        add_log("INFO", "Manual", "Tray locked manually.")
        return jsonify({"success": True, "command": "LOCK"})
    elif action == "UNLOCK":
        lock.unlock()
        state["lock_status"] = "Unlocked"
        state["last_manual_cmd"] = "UNLOCK"
        add_log("INFO", "Manual", "Tray unlocked manually.")
        return jsonify({"success": True, "command": "UNLOCK"})

    if cmd:
        uart.write(cmd)
        state["last_manual_cmd"] = action
        return jsonify({"success": True, "command": cmd.strip()})
    
    return jsonify({"success": False}), 400


# ============================================================
# LEDs
# ============================================================

@app.route(
    "/api/led/<color>/<action>"
)
def led_control(
    color,
    action
):

    if color == "green":

        leds.green(
            action == "on"
        )


    elif color == "red":

        leds.red(
            action == "on"
        )


    elif color == "all":

        leds.all_off()


    return jsonify({
        "success": True
    })


# ============================================================
# Speaker
# ============================================================

@app.route(
    "/api/sound/<name>"
)
def sound(name):

    sounds = {
        "welcome": config.WELCOME_SOUND,
        "delivery_complete": config.DELIVERY_COMPLETE_SOUND,
        "heading_home": config.HEADING_HOME_SOUND,
        "heading_dest": config.HEADING_DEST_SOUND,
        "invalid_card": config.INVALID_CARD_SOUND,
        "obstacle": config.OBSTACLE_SOUND
    }


    if name not in sounds:

        return jsonify({
            "success": False
        }), 404


    success = speaker.play(
        sounds[name]
    )


    return jsonify({
        "success": success
    })


# ============================================================
# UART
# ============================================================

@app.route(
    "/api/serial/write",
    methods=["POST"]
)
def serial_write():

    data = request.get_json(
        silent=True
    )

    if not data:

        return jsonify({
            "success": False
        }), 400


    message = data.get(
        "data",
        ""
    )


    success = uart.write(
        message + "\n"
    )


    return jsonify({
        "success": success
    })


# ============================================================
# Cleanup
# ============================================================

_cleaned_up = False

def cleanup():
    global _cleaned_up
    if _cleaned_up:
        return
    _cleaned_up = True

    print("Cleaning up...")

    try:
        front_camera.release()
    except Exception:
        pass

    try:
        rear_camera.release()
    except Exception:
        pass

    try:
        uart.close()
    except Exception:
        pass

    try:
        speaker.close()
    except Exception:
        pass

    try:
        leds.all_off()
    except Exception:
        pass

    try:
        lcd.close()
    except Exception:
        pass

    try:
        rfid.close()
    except Exception:
        pass

    try:
        GPIO.cleanup()
    except Exception:
        pass

    print("Cleanup complete.")


# ============================================================
# Main
# ============================================================

def handle_exit(signum, frame):
    cleanup()
    # Raise KeyboardInterrupt so Flask's serve_forever exits cleanly
    # instead of sys.exit() which causes SystemExit cascades.
    raise KeyboardInterrupt

signal.signal(signal.SIGINT, handle_exit)
signal.signal(signal.SIGTERM, handle_exit)
atexit.register(cleanup)

if __name__ == "__main__":

    uart.start()

    threading.Thread(
        target=rfid_loop,
        daemon=True
    ).start()

    threading.Thread(
        target=update_lcd,
        daemon=True
    ).start()
    
    threading.Thread(
        target=parse_serial_loop,
        daemon=True
    ).start()

    speaker.play(config.WELCOME_SOUND)

    try:
        app.run(
            host=config.SERVER_HOST,
            port=config.SERVER_PORT,
            threaded=True
        )
    except (KeyboardInterrupt, SystemExit):
        pass
    finally:
        cleanup()