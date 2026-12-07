# Hospital Delivery Robot

A student-built autonomous hospital-delivery robot prototype combining embedded control, sensor-based navigation, RFID access, and a browser-based monitoring dashboard.

## Project overview

The prototype was designed to transport medicines between a nurse station and designated rooms. A Raspberry Pi runs the high-level application and dashboard, while an ESP32 handles low-level motor and sensor control. The system also includes a secure medicine tray and mission logging.

This was a built and tested prototype; it was not deployed in a hospital or validated as a medical device.

## System architecture

- **Raspberry Pi 3B+:** Runs the Python/Flask application, coordinates delivery missions, manages the dashboard, and interfaces with peripherals.
- **ESP32:** Runs the embedded control firmware and communicates with the Raspberry Pi over UART.
- **Sensors and access:** Infrared line sensors, ultrasonic and Sharp IR distance sensors, and RFID-based access control.
- **Actuation and feedback:** DC drive motors, motor driver, solenoid tray lock, LEDs, speaker, and LCD.
- **Monitoring:** A web dashboard displays robot status, camera streams, system logs, delivery history, and manual-control functions.

## Hardware

The prototype integrates a Raspberry Pi 3B+, ESP32, motor driver, DC motors, infrared sensor arrays, ultrasonic and Sharp IR sensors, RFID reader, cameras, LCD, LEDs, and a solenoid lock. The physical build also uses custom 3D-printed sensor mounts.

## Software

- Python and Flask for the Raspberry Pi application and dashboard API.
- Arduino-compatible C++ firmware for the ESP32.
- HTML, CSS, and JavaScript for the dashboard.
- UART for communication between the Raspberry Pi and ESP32.

## Repository guide

| File | Purpose |
| --- | --- |
| `app.py` | Flask application, dashboard routes, mission coordination and hardware orchestration |
| `hardware.py` | Raspberry Pi peripheral interfaces |
| `mission_manager.py` | Delivery mission state and event logging |
| `storage_manager.py` | Delivery-log storage |
| `config.py` | GPIO, camera, UART, RFID and peripheral configuration |
| `app.js`, `index.html`, `style.css` | Browser dashboard |
| `esp32_code.ino`, `drive_motors.ino` | ESP32 motor and navigation firmware |
| `read_*.ino` | Individual sensor/command routines |
| `sketch.yaml` | Arduino sketch configuration |

## Development notes

The code depends on Raspberry Pi-specific GPIO, camera, SPI, I2C and serial hardware. It is therefore not expected to run unchanged on a standard desktop computer. Hardware pin assignments and RFID tag identifiers in `config.py` must match the physical build.

## Safety and limitations

This is an educational prototype, not a certified medical device. The dashboard includes manual movement and actuator controls and should only be used on a trusted, isolated network. Do not expose it directly to the public internet. Any real clinical use would require substantial engineering, cybersecurity, reliability and safety validation.
