# Shoe Recommendation System

A biometric analysis system that detects user height and provides shoe recommendations.

## Features

- **Height Detection**: Uses MediaPipe Pose estimation to measure height
- **Calibration System**: Stores reference person's height for accurate measurements
- **Real-time Processing**: Live webcam feed with instant height detection

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the Flask server:
```bash
python app.py
```

3. Open your browser and navigate to:
```
http://localhost:5000
```

## Usage

1. **First Time Setup (Calibration)**:
   - When you start the system for the first time, it will ask for calibration
   - Have a person with known height stand in front of the camera
   - Enter the known height in centimeters using the numpad
   - Click "SET" to save the calibration
   - The system will remember this calibration for future use

2. **Height Detection**:
   - After calibration, the system will automatically detect heights
   - Stand in front of the camera and your height will be displayed
   - The system will proceed to collect other biometric data (gender, weight, activity)

## Files

- `app.py` - Flask backend API for height detection
- `base.html` - Frontend interface
- `height.py` - Original height detection model (standalone)
- `face.py` - Face recognition module
- `calibration.json` - Stores calibration data (created automatically)

## API Endpoints

- `GET /api/calibration/check` - Check if system is calibrated
- `POST /api/calibration/set` - Set calibration with reference person
- `POST /api/height/detect` - Detect height from video frame

