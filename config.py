"""
Configuration and Utility Functions for Dynamic Pricing Predictor
This file contains example test cases, configuration constants, 
and utility functions for the Flask application.
"""

# ==================== CONFIGURATION CONSTANTS ====================

# API Configuration
API_BASE_URL = "http://127.0.0.1:5000"
PREDICT_ENDPOINT = f"{API_BASE_URL}/predict"
HEALTH_ENDPOINT = f"{API_BASE_URL}/health"

# Feature validation ranges (based on actual training data)
FEATURE_RANGES = {
    "demand_index": {"min": 0, "max": 100, "type": "float"},
    "time_slot": {"min": 0, "max": 23, "type": "integer", "description": "Hour of day (0-23)"},
    "day_of_week": {"type": "string", "options": ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"], "description": "Day name"},
    "competition_pressure": {"min": 0, "max": 2, "type": "float"},
    "operational_cost": {"min": 0, "max": 300, "type": "float"},
    "seasonality_index": {"min": 0, "max": 2, "type": "float"},
    "marketing_intensity": {"min": 0, "max": 1, "type": "float"},
}

# ==================== EXAMPLE TEST CASES ====================

TEST_CASES = {
    "high_demand_morning": {
        "description": "High demand in morning (hour 9) - premium pricing expected",
        "data": {
            "demand_index": 85,
            "time_slot": 9,
            "day_of_week": "Monday",
            "competition_pressure": 0.9,
            "operational_cost": 150,
            "seasonality_index": 0.9,
            "marketing_intensity": 0.75
        }
    },
    
    "low_demand_night": {
        "description": "Low demand late at night (hour 2) - discount expected",
        "data": {
            "demand_index": 30,
            "time_slot": 2,
            "day_of_week": "Tuesday",
            "competition_pressure": 1.2,
            "operational_cost": 100,
            "seasonality_index": 0.4,
            "marketing_intensity": 0.2
        }
    },
    
    "midday_saturday": {
        "description": "Saturday afternoon (hour 14) with high seasonality",
        "data": {
            "demand_index": 72,
            "time_slot": 14,
            "day_of_week": "Saturday",
            "competition_pressure": 0.35,
            "operational_cost": 110,
            "seasonality_index": 1.0,
            "marketing_intensity": 0.5
        }
    },
    
    "baseline": {
        "description": "Baseline/average scenario (afternoon hour 12, midweek)",
        "data": {
            "demand_index": 50,
            "time_slot": 12,
            "day_of_week": "Wednesday",
            "competition_pressure": 0.5,
            "operational_cost": 100,
            "seasonality_index": 0.5,
            "marketing_intensity": 0.5
        }
    },
    
    "peak_marketing": {
        "description": "High marketing intensity with seasonal peak (hour 18)",
        "data": {
            "demand_index": 95,
            "time_slot": 18,
            "day_of_week": "Thursday",
            "competition_pressure": 0.2,
            "operational_cost": 200,
            "seasonality_index": 0.95,
            "marketing_intensity": 0.95
        }
    }
}

# ==================== UTILITY FUNCTIONS ====================

def get_test_case(case_name):
    """
    Retrieve a specific test case by name
    
    Args:
        case_name (str): Name of the test case
        
    Returns:
        dict: Test case data or None if not found
    """
    if case_name in TEST_CASES:
        return TEST_CASES[case_name]
    else:
        print(f"Available test cases: {list(TEST_CASES.keys())}")
        return None

def validate_feature_value(feature_name, value):
    """
    Validate a single feature value
    
    Args:
        feature_name (str): Name of the feature
        value: Value to validate
        
    Returns:
        tuple: (is_valid: bool, error_message: str)
    """
    if feature_name in FEATURE_RANGES:
        range_info = FEATURE_RANGES[feature_name]
        try:
            float_value = float(value)
            if range_info["min"] <= float_value <= range_info["max"]:
                return True, ""
            else:
                return False, f"{feature_name} must be between {range_info['min']} and {range_info['max']}"
        except (ValueError, TypeError):
            return False, f"{feature_name} must be a valid {range_info['type']}"
    else:
        return False, f"Unknown feature: {feature_name}"

def validate_all_features(data):
    """
    Validate all features in a data dictionary
    
    Args:
        data (dict): Dictionary of features and values
        
    Returns:
        tuple: (is_valid: bool, error_messages: list)
    """
    errors = []
    required_fields = list(FEATURE_RANGES.keys())
    
    # Check for missing fields
    for field in required_fields:
        if field not in data:
            errors.append(f"Missing required field: {field}")
    
    # Validate each field
    for field, value in data.items():
        is_valid, error_msg = validate_feature_value(field, value)
        if not is_valid:
            errors.append(error_msg)
    
    return len(errors) == 0, errors

# ==================== EXAMPLE USAGE SCRIPT ====================

if __name__ == "__main__":
    """
    Example usage of configuration and utilities
    Run this file to test the configuration: python config.py
    """
    
    print("=" * 70)
    print("TESTING CONFIGURATION")
    print("=" * 70)
    
    # 1. Display configuration
    print("\n1. Feature Ranges:")
    for feature, range_info in FEATURE_RANGES.items():
        desc = f" - {range_info['description']}" if 'description' in range_info else ""
        print(f"   {feature}: {range_info['min']} to {range_info['max']} ({range_info['type']}){desc}")
    
    # 2. Display test cases
    print("\n2. Available Test Cases:")
    for case_name, case_info in TEST_CASES.items():
        print(f"   • {case_name}: {case_info['description']}")
    
    # 3. Test validation
    print("\n3. Testing Validation:")
    
    test_case = get_test_case("baseline")
    if test_case:
        is_valid, errors = validate_all_features(test_case["data"])
        print(f"   Baseline case validation: {'✓ PASS' if is_valid else '✗ FAIL'}")
        if errors:
            for error in errors:
                print(f"     - {error}")
    
    # 4. Test invalid data
    print("\n4. Testing Invalid Data Detection:")
    invalid_data = {
        "demand_index": 150,  # Out of range (> 100)
        "time_slot": 25,  # Out of range (> 23)
        "day_of_week": 3,
        "competition_pressure": 0.5,
        "operational_cost": 100,
        "seasonality_index": 0.5,
        "marketing_intensity": 0.5
    }
    is_valid, errors = validate_all_features(invalid_data)
    print(f"   Invalid data validation: {'✓ DETECTED' if not is_valid else '✗ MISSED'}")
    for error in errors:
        print(f"     - {error}")
    
    print("\n" + "=" * 70)
    print("CONFIGURATION TEST COMPLETE")
    print("=" * 70)
    
    # To make API requests, uncomment and install requests:
    # pip install requests
    # 
    # import requests
    # import json
    # 
    # print("\n6. Making API Request:")
    # try:
    #     response = requests.post(
    #         PREDICT_ENDPOINT,
    #         json=TEST_CASES["baseline"]["data"],
    #         timeout=5
    #     )
    #     print(f"   Status: {response.status_code}")
    #     print(f"   Response: {json.dumps(response.json(), indent=2)}")
    # except Exception as e:
    #     print(f"   Error: {e}")
    #     print(f"   (Make sure Flask app is running at {API_BASE_URL})")
