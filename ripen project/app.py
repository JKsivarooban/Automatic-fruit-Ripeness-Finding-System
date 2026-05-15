import cv2
import numpy as np
from flask import Flask, render_template, request, jsonify
import base64
from io import BytesIO
from PIL import Image

app = Flask(__name__)

def analyze_fruit_ripeness(image):
    """
    Analyze fruit ripeness based on color detection
    Returns ripeness stage and percentage
    """
    # Convert to HSV color space for better color detection
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    
    # Define color ranges for different ripeness stages
    # Green (Unripe)
    lower_green = np.array([35, 40, 40])
    upper_green = np.array([85, 255, 255])
    
    # Yellow (Ripe)
    lower_yellow = np.array([20, 100, 100])
    upper_yellow = np.array([35, 255, 255])
    
    # Orange/Brown (Overripe)
    lower_orange = np.array([10, 100, 100])
    upper_orange = np.array([20, 255, 255])
    
    lower_brown = np.array([0, 40, 40])
    upper_brown = np.array([10, 255, 200])
    
    # Create masks for each color
    mask_green = cv2.inRange(hsv, lower_green, upper_green)
    mask_yellow = cv2.inRange(hsv, lower_yellow, upper_yellow)
    mask_orange = cv2.inRange(hsv, lower_orange, upper_orange)
    mask_brown = cv2.inRange(hsv, lower_brown, upper_brown)
    
    # Calculate percentages
    total_pixels = image.shape[0] * image.shape[1]
    green_percent = (cv2.countNonZero(mask_green) / total_pixels) * 100
    yellow_percent = (cv2.countNonZero(mask_yellow) / total_pixels) * 100
    orange_percent = (cv2.countNonZero(mask_orange) / total_pixels) * 100
    brown_percent = (cv2.countNonZero(mask_brown) / total_pixels) * 100
    
    # Determine ripeness stage
    if green_percent > 40:
        stage = "Unripe"
        ripeness = green_percent
        color = "green"
        message = "🟢 Fruit is UNRIPE - Needs more time to ripen"
    elif yellow_percent > 30:
        stage = "Ripe"
        ripeness = yellow_percent
        color = "yellow"
        message = "🟡 Fruit is RIPE - Perfect for harvest!"
    elif orange_percent > 20 or brown_percent > 20:
        stage = "Overripe"
        ripeness = orange_percent + brown_percent
        color = "orange"
        message = "🟠 Fruit is OVERRIPE - Harvest immediately!"
    else:
        # Mixed or intermediate stage
        if yellow_percent > green_percent:
            stage = "Nearly Ripe"
            ripeness = yellow_percent
            color = "yellow-green"
            message = "🟡 Fruit is NEARLY RIPE - 1-2 days to harvest"
        else:
            stage = "Early Stage"
            ripeness = green_percent
            color = "light-green"
            message = "🟢 Fruit is in EARLY STAGE - Needs more time"
    
    result = {
        'stage': stage,
        'message': message,
        'ripeness_percent': round(ripeness, 2),
        'color_distribution': {
            'green': round(green_percent, 2),
            'yellow': round(yellow_percent, 2),
            'orange': round(orange_percent, 2),
            'brown': round(brown_percent, 2)
        },
        'color': color
    }
    
    return result

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        # Get the uploaded image
        if 'image' not in request.files:
            return jsonify({'error': 'No image uploaded'}), 400
        
        file = request.files['image']
        
        # Read image
        image_bytes = file.read()
        nparr = np.frombuffer(image_bytes, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if image is None:
            return jsonify({'error': 'Invalid image format'}), 400
        
        # Analyze ripeness
        result = analyze_fruit_ripeness(image)
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    # Create templates folder if it doesn't exist
    import os
    if not os.path.exists('templates'):
        os.makedirs('templates')
    
    print("🍎 Fruit Ripeness Detection System Started!")
    print("📱 Open http://localhost:5000 in your browser")
    app.run(debug=True, host='0.0.0.0', port=5000)