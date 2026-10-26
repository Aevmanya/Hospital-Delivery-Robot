# -*- coding: utf-8 -*-

import os
import time
import threading

import cv2
import serial
import spidev
import pygame
import smbus2

import RPi.GPIO as GPIO


# ============================================================
# Camera
# ============================================================

class Camera:

    def __init__(
        self,
        device,
        width=640,
        height=480,
        fps=15,
        jpeg_quality=70
    ):

        self.device = device
        self.jpeg_quality = jpeg_quality

        self.lock = threading.Lock()

        self.cap = cv2.VideoCapture(
            device,
            cv2.CAP_V4L2
        )

        if not self.cap.isOpened():

            raise RuntimeError(
                "Could not open camera: "
                + device
            )

        self.cap.set(
            cv2.CAP_PROP_FOURCC,
            cv2.VideoWriter_fourcc(*"MJPG")
        )

        self.cap.set(
            cv2.CAP_PROP_FRAME_WIDTH,
            width
        )

        self.cap.set(
            cv2.CAP_PROP_FRAME_HEIGHT,
            height
        )

        self.cap.set(
            cv2.CAP_PROP_FPS,
            fps
        )

        time.sleep(1)

        print(
            "Camera ready: {}".format(
                device
            )
        )


    def get_frame(self):

        with self.lock:

            success, frame = self.cap.read()

            if not success:

                return None

            return frame


    def get_jpeg(self):

        frame = self.get_frame()

        if frame is None:

            return None

        success, buffer = cv2.imencode(
            ".jpg",
            frame,
            [
                cv2.IMWRITE_JPEG_QUALITY,
                self.jpeg_quality
            ]
        )

        if not success:

            return None

        return buffer.tobytes()


    def release(self):

        with self.lock:

            self.cap.release()


# ============================================================
# LED Controller
# ============================================================

class LEDs:

    def __init__(
        self,
        green_pin,
        red_pin
    ):

        self.green_pin = green_pin
        self.red_pin = red_pin

        GPIO.setup(
            green_pin,
            GPIO.OUT,
            initial=GPIO.LOW
        )

        GPIO.setup(
            red_pin,
            GPIO.OUT,
            initial=GPIO.LOW
        )


    def green(self, state):

        GPIO.output(
            self.green_pin,
            GPIO.HIGH if state else GPIO.LOW
        )


    def red(self, state):

        GPIO.output(
            self.red_pin,
            GPIO.HIGH if state else GPIO.LOW
        )


    def all_off(self):

        self.green(False)
        self.red(False)


# ============================================================
# UART
# ============================================================

class UART:

    def __init__(
        self,
        port,
        baudrate=115200
    ):

        self.port = port
        self.baudrate = baudrate
        self.last_rx = ""
        self.last_tx = ""
        self.serial = None
        self._running = False

        self._kill_old_serial_users()
        self._open_port()


    def _kill_old_serial_users(self):
        """Kill any leftover processes holding the serial port."""
        import subprocess
        try:
            result = subprocess.run(
                ["fuser", self.port],
                capture_output=True, text=True,
                timeout=3
            )
            pids = result.stdout.strip().split()
            my_pid = str(os.getpid())
            for pid in pids:
                pid = pid.strip()
                if pid and pid != my_pid:
                    print(
                        "Killing old process {} on {}".format(
                            pid, self.port
                        )
                    )
                    try:
                        os.kill(int(pid), 9)
                        time.sleep(0.2)
                    except Exception:
                        pass
        except Exception:
            pass


    def _open_port(self):
        """Open (or re-open) the serial port."""
        # Close if already open
        if self.serial is not None:
            try:
                self.serial.close()
            except Exception:
                pass
            self.serial = None

        try:
            self.serial = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                timeout=1
            )

            # Flush any stale data
            self.serial.reset_input_buffer()
            self.serial.reset_output_buffer()
            time.sleep(0.1)

            print(
                "UART ready: {}".format(
                    self.port
                )
            )

        except Exception as error:
            print(
                "UART error: {}".format(
                    error
                )
            )
            self.serial = None


    def write(self, data):

        if self.serial is None:
            return False

        try:
            if isinstance(data, str):
                data = data.encode("utf-8")

            self.serial.write(data)

            self.last_tx = data.decode(
                "utf-8",
                errors="replace"
            ).strip()

            return True

        except Exception as error:
            print(
                "UART write error: {}".format(
                    error
                )
            )
            return False


    def read_loop(self):

        self._running = True
        consecutive_errors = 0

        while self._running:

            if self.serial is None or not self.serial.is_open:
                print("UART: Port closed. Reconnecting in 2s...")
                time.sleep(2)
                self._kill_old_serial_users()
                self._open_port()
                consecutive_errors = 0
                continue

            try:
                data = self.serial.readline()
                
                # Flush older lines if backed up in buffer
                while self.serial.in_waiting > 0:
                    data = self.serial.readline()

                if data:
                    decoded = data.decode(
                        "utf-8",
                        errors="replace"
                    ).strip()

                    if decoded:
                        self.last_rx = decoded
                        print(
                            "UART RX: {}".format(
                                self.last_rx
                            )
                        )
                        consecutive_errors = 0

            except (OSError, serial.SerialException) as error:
                consecutive_errors += 1
                print(
                    "UART read error ({}): {}".format(
                        consecutive_errors, error
                    )
                )
                if consecutive_errors >= 3:
                    print("UART: Too many errors. Reconnecting...")
                    self._open_port()
                    consecutive_errors = 0

            except Exception as error:
                err_str = str(error)
                if "Bad file descriptor" not in err_str and \
                   "NoneType" not in err_str:
                    print(
                        "UART read error: {}".format(
                            error
                        )
                    )
                time.sleep(0.1)


    def start(self):

        thread = threading.Thread(
            target=self.read_loop,
            daemon=True
        )
        thread.start()


    def close(self):

        self._running = False

        if getattr(self, "serial", None) is not None:
            try:
                self.serial.close()
            except Exception:
                pass
            self.serial = None


# ============================================================
# Speaker
# ============================================================

class Speaker:

    def __init__(self):
        self.status = "Initializing"
        
        # Systemd/autostart often lacks this env var required by modern Pi audio (PulseAudio/PipeWire)
        if "XDG_RUNTIME_DIR" not in os.environ:
            os.environ["XDG_RUNTIME_DIR"] = "/run/user/1000"

        # Try different SDL audio drivers (often needed for headless systemd)
        drivers = [None, "alsa", "pulseaudio", "dsp", "dummy"]
        
        for driver in drivers:
            if driver:
                os.environ["SDL_AUDIODRIVER"] = driver
            try:
                pygame.mixer.init()
                self.status = "Ready"
                print(f"Speaker ready (Driver: {driver or 'default'})")
                return
            except Exception as error:
                print(f"Speaker init failed with driver {driver or 'default'}: {error}")
                time.sleep(1)

        self.status = "Error"
        print("Speaker error: Failed to initialize mixer with any driver.")


    def play(self, filename):

        if not os.path.exists(filename):

            print(
                "Sound file not found: {}".format(
                    filename
                )
            )

            return False

        try:

            pygame.mixer.music.load(
                filename
            )

            pygame.mixer.music.play()

            self.status = (
                "Playing "
                + os.path.basename(filename)
            )

            return True

        except Exception as error:

            print(
                "Audio error: {}".format(
                    error
                )
            )

            return False


    def stop(self):

        pygame.mixer.music.stop()

        self.status = "Stopped"


    def close(self):

        try:

            pygame.mixer.quit()

        except Exception:

            pass


# ============================================================
# 20x4 I2C LCD
# ============================================================

class LCD:

    # PCF8574 LCD bit definitions

    LCD_BACKLIGHT = 0x08
    ENABLE = 0b00000100

    LCD_CMD = 0
    LCD_DATA = 1

    LINE_1 = 0x80
    LINE_2 = 0xC0
    LINE_3 = 0x94
    LINE_4 = 0xD4


    def __init__(
        self,
        address=0x20,
        bus_number=1
    ):

        self.address = address

        self.bus = smbus2.SMBus(
            bus_number
        )

        self._initialize()

        print(
            "LCD ready at 0x{:02X}".format(
                address
            )
        )


    def _write_byte(self, data):

        self.bus.write_byte(
            self.address,
            data
        )


    def _toggle_enable(self, data):

        time.sleep(0.0005)

        self._write_byte(
            data | self.ENABLE
        )

        time.sleep(0.0005)

        self._write_byte(
            data & ~self.ENABLE
        )

        time.sleep(0.0005)


    def _send(self, data, mode):

        high = mode | (data & 0xF0) | self.LCD_BACKLIGHT

        low = mode | (
            (data << 4) & 0xF0
        ) | self.LCD_BACKLIGHT

        self._write_byte(high)

        self._toggle_enable(high)

        self._write_byte(low)

        self._toggle_enable(low)


    def command(self, command):

        self._send(
            command,
            self.LCD_CMD
        )


    def write_char(self, char):

        self._send(
            ord(char),
            self.LCD_DATA
        )


    def _initialize(self):

        time.sleep(0.05)

        self.command(0x33)
        self.command(0x32)
        self.command(0x28)
        self.command(0x0C)
        self.command(0x06)
        self.command(0x01)

        time.sleep(0.005)


    def clear(self):

        self.command(0x01)

        time.sleep(0.02)


    def write_line(
        self,
        text,
        line
    ):

        addresses = {
            1: self.LINE_1,
            2: self.LINE_2,
            3: self.LINE_3,
            4: self.LINE_4
        }

        if line not in addresses:

            return

        self.command(
            addresses[line]
        )

        text = str(text)

        text = text.ljust(20)

        text = text[:20]

        for char in text:

            self.write_char(char)


    def write(
        self,
        line1="",
        line2="",
        line3="",
        line4=""
    ):
        self._initialize()

        self.write_line(
            line1,
            1
        )

        self.write_line(
            line2,
            2
        )

        self.write_line(
            line3,
            3
        )

        self.write_line(
            line4,
            4
        )


    def close(self):
        if getattr(self, "bus", None) is not None:
            try:
                self.clear()
                self.bus.close()
            except Exception:
                pass
            self.bus = None
        
        
# ============================================================
# MFRC522 RFID Reader
# ============================================================

from mfrc522 import SimpleMFRC522

class MFRC522:

    def __init__(self, bus=0, device=0, rst=25):
        try:
            self.reader = SimpleMFRC522()
            print("MFRC522 RFID reader initialized via mfrc522 library")
        except Exception as e:
            print(f"Error initializing RFID reader: {e}")
            self.reader = None

    def read_uid(self):
        if self.reader is None:
            return None
            
        try:
            # Try to read without blocking
            tag_id = self.reader.read_id_no_block()
            
            if tag_id:
                # Convert the tag_id to the list of string digits just like the user's test script
                return list(str(tag_id))
                
            return None
        except Exception as e:
            print(f"Error reading RFID tag: {e}")
            return None

    def close(self):
        pass

# ============================================================
# Lock Controller
# ============================================================

class Lock:

    def __init__(self, pin):

        self.pin = pin

        GPIO.setup(
            self.pin,
            GPIO.OUT,
            initial=GPIO.HIGH
        )
        self.is_unlocked = False

    def unlock(self):
        GPIO.output(self.pin, GPIO.LOW)
        self.is_unlocked = True

    def lock(self):
        GPIO.output(self.pin, GPIO.HIGH)
        self.is_unlocked = False