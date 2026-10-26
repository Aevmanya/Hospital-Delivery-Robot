# Hospital Delivery Robot

## Overview
A student-built hospital delivery robot prototype combining embedded electronics, sensor-based navigation, motor control, and a web dashboard for delivery tracking.

## System Architecture
- **Raspberry Pi:** Runs the Flask web application and coordinates hardware interactions, delivery missions, camera feeds, and delivery logs.
- **ESP32:** Handles motor control, sensor readings, and navigation-related functions.
- **Web dashboard:** Provides robot status, manual controls, camera feeds, and delivery history.

## Hardware
The prototype uses a Raspberry Pi, ESP32, motor driver, DC motors, infrared sensors, ultrasonic sensors, an RFID reader, cameras, and supporting electronics.

## Software
- Python and Flask
- HTML, CSS, and JavaScript
- Arduino-compatible ESP32 firmware

## My Contribution
I developed the robot's software and integrated its hardware and control systems. I designed the external body in Blender and commissioned RapidDirect to manufacture it. I occasionally sought guidance from my physics teacher during development.

## Repository Structure
- `rpi_code/` — Raspberry Pi application, hardware interface, dashboard, and delivery management.
- `esp32_code/` — ESP32 firmware and sensor and motor-control routines.

## Limitations and Safety
This is a student-built prototype, not a certified medical device. Some functions require the original hardware and configuration. It should not be deployed in a real clinical environment without appropriate safety testing and validation.

## Demonstration
A demonstration video will be added here.