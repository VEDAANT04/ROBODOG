# RoboDog – AI-Powered Robotic Dog

## Project Overview

RoboDog is an AI-powered quadruped robotic system built using Raspberry Pi 5 and the SunFounder PiRONMAN 5 platform. It integrates Artificial Intelligence, Computer Vision, Voice Recognition, and Robotics to create an interactive robotic companion capable of understanding and responding to human commands.

The system combines multiple AI modules with a camera-based monitoring interface, enabling users to interact with RoboDog through voice commands, hand gestures, visual recognition, and a browser-based live camera viewer.

## Key Features

- **Voice Recognition:** Offline speech recognition using Vosk.
- **Face Recognition:** Identifies registered faces.
- **Object Detection:** Detects objects using YOLO11n.
- **Hand Gesture Recognition:** Recognizes gestures using MediaPipe.
- **Colour Detection:** Identifies colours using OpenCV.
- **Camera Streaming:** Provides a browser-based camera viewer accessible over local Wi-Fi.
- **Voice Feedback:** Responds to user commands through speech synthesis.
- **Robotics Integration:** Raspberry Pi-based control and hardware integration.

## Hardware

- Raspberry Pi 5
- SunFounder PiRONMAN 5
- Logitech C920 Webcam

## Software and Technologies

- Python
- OpenCV
- Vosk
- YOLO11n
- MediaPipe
- ROS 2
- URDF / Xacro
- RViz
- Gazebo Classic 11
- Flask / Camera Web Interface (confirm framework against the actual camera code)

## Project Status

The RoboDog prototype integrates multiple AI modules and camera functionalities on the Raspberry Pi. Motor operation has been tested, while complete autonomous walking and advanced locomotion remain areas for further development.

## Future Scope

- Improved quadruped locomotion.
- Autonomous navigation.
- Enhanced voice command recognition.
- Real-time environmental awareness.
- Integration of additional sensors.
