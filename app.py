"""
Dynamic Pricing Prediction Flask Application
Production-ready deployment of ML regression model for dynamic pricing
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import numpy as np
import os
import logging
from typing import Dict, List, Any

# Configure logging for production
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# ==================== FEATURE ENCODING INFORMATION ====================
# Features are already numerically encoded in training data:
# - time_slot: 0-23 (hourly time slots)
# - day_of_week: 0-6 (days of week: 0=Sunday to 6=Saturday)
# No categorical encoding needed - values are numeric

# ==================== MODEL LOADING ====================

def load_model() -> Dict[str, Any]:
    """
    Load the trained model from .npz file
    Returns: Dictionary containing model parameters
    """
    try:
        model_path = "pricing_model_sgd.npz"
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model file '{model_path}' not found")
        
        data = np.load(model_path, allow_pickle=True)
        
        model = {
            "theta": data["theta"],
            "X_mean": data["X_mean"],
            "X_std": data["X_std"],
            "features": data["features"].tolist()
        }
        
        logger.info(f"Model loaded successfully with features: {model['features']}")
        return model
        
    except Exception as e:
        logger.error(f"Error loading model: {str(e)}")
        raise RuntimeError(f"Failed to load model: {str(e)}")

# Load model on app startup
try:
    MODEL = load_model()
except RuntimeError as e:
    logger.error(str(e))
    MODEL = None

# ==================== DATA VALIDATION & PREPROCESSING ====================

# Encoding mappings
DAY_OF_WEEK_ENCODING = {
    "Sunday": 0,
    "Monday": 1,
    "Tuesday": 2,
    "Wednesday": 3,
    "Thursday": 4,
    "Friday": 5,
    "Saturday": 6
}

def validate_input(data: Dict[str, Any]) -> tuple[bool, str]:
    """
    Validate input data format and ranges
    
    Returns:
        tuple: (is_valid: bool, error_message: str)
    """
    required_fields = ["demand_index", "time_slot", "day_of_week", 
                       "competition_pressure", "operational_cost", 
                       "seasonality_index", "marketing_intensity"]
    
    # Check all required fields are present
    missing_fields = [f for f in required_fields if f not in data]
    if missing_fields:
        return False, f"Missing required fields: {', '.join(missing_fields)}"
    
    # Validate time_slot is numeric (0-23)
    try:
        time_slot_val = float(data["time_slot"])
        if not (0 <= time_slot_val <= 23):
            return False, "time_slot must be between 0 and 23"
    except (ValueError, TypeError):
        return False, "time_slot must be a valid number (0-23)"
    
    # Validate day_of_week is one of the valid options
    if data["day_of_week"] not in DAY_OF_WEEK_ENCODING:
        return False, f"day_of_week must be one of: {', '.join(DAY_OF_WEEK_ENCODING.keys())}"
    
    # Validate all numeric fields with their ranges
    numeric_fields = {
        "demand_index": (0, 100),
        "competition_pressure": (0, 2),
        "operational_cost": (0, 300),
        "seasonality_index": (0, 2),
        "marketing_intensity": (0, 1)
    }
    
    for field, (min_val, max_val) in numeric_fields.items():
        try:
            value = float(data[field])
            if not (min_val <= value <= max_val):
                return False, f"{field} must be between {min_val} and {max_val}"
        except (ValueError, TypeError):
            return False, f"{field} must be a valid number"
    
    return True, ""

def preprocess_input(raw_data: Dict[str, Any]) -> np.ndarray:
    """
    Preprocess raw input data:
    1. Encode categorical variables (day_of_week only)
    2. Convert all to numeric values
    3. Prepare feature array in correct order
    
    Returns:
        np.ndarray: Feature array ready for prediction
    """
    # Create a copy and encode categorical variables
    processed_data = raw_data.copy()
    
    # time_slot is already numeric, no encoding needed
    processed_data["time_slot"] = float(raw_data["time_slot"])
    
    # Encode day_of_week from string to numeric day value
    processed_data["day_of_week"] = float(DAY_OF_WEEK_ENCODING[raw_data["day_of_week"]])
    
    # Convert all other values to floats
    for key in processed_data:
        if key not in ["time_slot", "day_of_week"]:
            processed_data[key] = float(processed_data[key])
    
    # Build feature array in the order expected by the model
    feature_values = [processed_data[feat] for feat in MODEL["features"]]
    
    # Return as column vector
    return np.array(feature_values).reshape(1, -1)

def predict(input_data: Dict[str, Any]) -> float:
    """
    Make a price prediction using the trained model
    
    Process:
    1. Validate input data
    2. Preprocess features (encode categoricals, scale)
    3. Apply model (linear regression with intercept)
    4. Return predicted price
    
    Args:
        input_data: Dictionary with all required features
        
    Returns:
        float: Predicted dynamic price
    """
    if MODEL is None:
        raise RuntimeError("Model not loaded")
    
    # Step 1: Validate input
    is_valid, error_msg = validate_input(input_data)
    if not is_valid:
        raise ValueError(error_msg)
    
    # Step 2: Preprocess features
    x = preprocess_input(input_data)
    
    # Step 3: Apply scaling (same as training)
    x_scaled = (x - MODEL["X_mean"]) / MODEL["X_std"]
    
    # Step 4: Add intercept term (bias)
    x_scaled = np.hstack([np.ones((1, 1)), x_scaled])
    
    # Step 5: Make prediction (linear model: y = X * theta)
    y_pred = x_scaled.dot(MODEL["theta"])
    
    # Return scalar value and ensure it's positive (pricing context)
    prediction = float(y_pred[0, 0])
    
    # Optionally clamp to reasonable range (adjust based on your use case)
    # prediction = max(0, prediction)
    
    return prediction

# ==================== API ROUTES ====================

@app.route("/", methods=["GET"])
def home():
    """Serve the main HTML interface"""
    try:
        return send_from_directory(os.getcwd(), "index.html")
    except Exception as e:
        logger.error(f"Error serving index.html: {str(e)}")
        return jsonify({"error": "Failed to load interface"}), 500

@app.route("/predict", methods=["POST"])
def predict_route():
    """
    API endpoint for price prediction
    
    Request body (JSON):
        {
            "demand_index": float (0-100),
            "time_slot": integer (0-23, hourly time slot),
            "day_of_week": string (Sunday, Monday, Tuesday, Wednesday, Thursday, Friday, Saturday),
            "competition_pressure": float (0-2),
            "operational_cost": float (0-300),
            "seasonality_index": float (0-2),
            "marketing_intensity": float (0-1)
        }
    
    Response:
        {
            "prediction": float (predicted dynamic price)
        }
    """
    try:
        # Parse request data
        if not request.is_json:
            return jsonify({"error": "Request must be JSON"}), 400
        
        input_data = request.json
        
        # Make prediction
        prediction = predict(input_data)
        
        logger.info(f"Prediction successful: {prediction:.2f}")
        return jsonify({"prediction": prediction}), 200
        
    except ValueError as e:
        # Invalid input data
        logger.warning(f"Validation error: {str(e)}")
        return jsonify({"error": str(e)}), 400
        
    except RuntimeError as e:
        # Model loading or processing error
        logger.error(f"Runtime error: {str(e)}")
        return jsonify({"error": str(e)}), 500
        
    except Exception as e:
        # Unexpected error
        logger.error(f"Unexpected error: {str(e)}")
        return jsonify({"error": "An unexpected error occurred"}), 500

@app.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint for monitoring"""
    status = {
        "status": "healthy" if MODEL is not None else "unhealthy",
        "model_loaded": MODEL is not None,
        "features": MODEL["features"] if MODEL else []
    }
    return jsonify(status), 200 if MODEL else 503

# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({"error": "Method not allowed"}), 405

@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Internal server error: {str(error)}")
    return jsonify({"error": "Internal server error"}), 500

# ==================== RUN APPLICATION ====================

if __name__ == "__main__":
    # Production: Use a production WSGI server (gunicorn, waitress)
    # Development only:
    app.run(debug=False, host="127.0.0.1", port=5000)
