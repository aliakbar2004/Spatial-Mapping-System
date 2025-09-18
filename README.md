# 3D Spatial Mapping System with TI Microcontroller and Time-of-Flight Sensor

## Project Overview
This project is a basic 3D spatial mapping system built using a Texas Instruments microcontroller, a Time-of-Flight (ToF) distance sensor, and a stepper motor.  
The system captures distance measurements at 256 evenly spaced angular positions and transmits the data to a PC over UART.  
The point cloud is then visualized using Open3D.

---

## Key Features
- Stepper motor rotates the ToF sensor through 256 discrete angles over 360°.
- Distance measurement captured at each angular position.
- Firmware written in C for a TI microcontroller to coordinate sensor reading and UART data transmission.
- Real-time data transmission to a PC using UART.
- 3D point cloud visualization using Open3D in Python.

---

## How It Works
1. The stepper motor rotates the sensor in 256 steps, pausing at each step to capture a distance reading.
2. The microcontroller reads the distance from the ToF sensor and transmits the angle-distance pair over UART.
3. A Python script running on the PC receives the data and uses Open3D to generate a visual point cloud representation.
