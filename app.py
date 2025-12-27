from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import cv2
import numpy as np
import mediapipe as mp
import json
import os
import base64
from recommendation import bmi, bmi_type, recommend

app = Flask(__name__)
CORS(app)

# MediaPipe setup
mp_pose = mp.solutions.pose
pose = mp_pose.Pose()
mp_draw = mp.solutions.drawing_utils

# Calibration storage file
CALIBRATION_FILE = "calibration.json"

def load_calibration():
    """Load calibration data from file"""
    if os.path.exists(CALIBRATION_FILE):
        with open(CALIBRATION_FILE, 'r') as f:
            return json.load(f)
    return None

def save_calibration(reference_pixel_height, reference_height_cm):
    """Save calibration data to file"""
    data = {
        "reference_pixel_height": reference_pixel_height,
        "reference_height_cm": reference_height_cm
    }
    with open(CALIBRATION_FILE, 'w') as f:
        json.dump(data, f)

def process_frame(frame_data):
    """Process a single frame and return height measurement"""
    # Decode base64 image
    try:
        image_data = base64.b64decode(frame_data.split(',')[1])
        nparr = np.frombuffer(image_data, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if frame is None:
            return {"error": "Failed to decode image"}, None
        
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = pose.process(frame_rgb)
        
        pixel_height = None
        if results.pose_landmarks:
            landmarks = results.pose_landmarks.landmark
            
            head = landmarks[mp_pose.PoseLandmark.NOSE]
            left_ankle = landmarks[mp_pose.PoseLandmark.LEFT_ANKLE]
            right_ankle = landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE]
            
            h, w, _ = frame.shape
            
            head_y = int(head.y * h)
            ankle_y = int((left_ankle.y + right_ankle.y) / 2 * h)
            
            pixel_height = abs(ankle_y - head_y)
        
        return None, pixel_height
    except Exception as e:
        return {"error": str(e)}, None

@app.route('/')
def index():
    return send_from_directory('.', 'base.html')

@app.route('/api/calibration/check', methods=['GET'])
def check_calibration():
    """Check if calibration exists"""
    calibration = load_calibration()
    if calibration:
        return jsonify({
            "calibrated": True,
            "reference_height_cm": calibration["reference_height_cm"]
        })
    return jsonify({"calibrated": False})

@app.route('/api/calibration/set', methods=['POST'])
def set_calibration():
    """Set calibration using reference person"""
    data = request.json
    frame_data = data.get('frame')
    reference_height_cm = float(data.get('height_cm'))
    
    error, pixel_height = process_frame(frame_data)
    if error:
        return jsonify(error), 400
    
    if pixel_height is None:
        return jsonify({"error": "No person detected in frame"}), 400
    
    save_calibration(pixel_height, reference_height_cm)
    
    return jsonify({
        "success": True,
        "message": "Calibration saved successfully"
    })

@app.route('/api/height/detect', methods=['POST'])
def detect_height():
    """Detect height of person in frame"""
    calibration = load_calibration()
    if not calibration:
        return jsonify({"error": "System not calibrated. Please calibrate first."}), 400
    
    data = request.json
    frame_data = data.get('frame')
    
    error, pixel_height = process_frame(frame_data)
    if error:
        return jsonify(error), 400
    
    if pixel_height is None:
        return jsonify({
            "detected": False,
            "message": "No person detected"
        })
    
    # Calculate height using calibration
    reference_pixel_height = calibration["reference_pixel_height"]
    reference_height_cm = calibration["reference_height_cm"]
    estimated_height = (pixel_height / reference_pixel_height) * reference_height_cm
    
    return jsonify({
        "detected": True,
        "height_cm": int(estimated_height),
        "pixel_height": pixel_height
    })

@app.route('/api/recommend', methods=['POST'])
def get_recommendation():
    """Get shoe recommendations based on user data"""
    data = request.json
    
    height = float(data.get('height'))
    weight = float(data.get('weight'))
    activity = data.get('activity')
    surface = data.get('surface')
    comfort = data.get('comfort')
    usage = data.get('usage')
    style = data.get('style')
    budget = data.get('budget')
    
    try:
        result = recommend(height, weight, activity, surface, comfort, usage, style, budget)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 400

if __name__ == '__main__':
    app.run(debug=True, port=5000)

