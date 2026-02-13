# Dynamic Pricing Prediction - Flask Deployment

A production-ready Flask web application for deploying a machine learning regression model that predicts dynamic prices based on demand, market conditions, and seasonality.

## 📋 Project Structure

```
ml-pricing-predictor/
├── app.py                          # Flask backend application
├── index.html                      # Professional HTML UI
├── pricing_model_sgd.npz          # Trained model (binary format)
├── requirements.txt                # Python dependencies
├── README.md                       # This file
└── part1_pricing_gradient_descent_dirty.csv  # Training data (reference)
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Flask Application

```bash
python app.py
```

The app will start at `http://127.0.0.1:5000`

### 3. Open in Browser

Navigate to:
```
http://localhost:5000
```

## 📊 Features & Input Variables

### Numeric Features (with valid ranges)

| Feature | Type | Range | Example |
|---------|------|-------|---------|
| `demand_index` | Float | 0–100 | 50 |
| `time_slot` | Integer | 0–23 (hourly) | 14 |
| `day_of_week` | Integer | 0–6 (0=Sun, 6=Sat) | 3 |
| `competition_pressure` | Float | 0–2 | 1.0 |
| `operational_cost` | Float | 0–300 | 150 |
| `seasonality_index` | Float | 0–2 | 0.85 |
| `marketing_intensity` | Float | 0–1 | 0.50 |

## 🔧 API Endpoint

### POST `/predict`

**Request Example (Numeric Values):**
```json
{
    "demand_index": 65,
    "time_slot": 16,
    "day_of_week": 5,
    "competition_pressure": 1.2,
    "operational_cost": 120.50,
    "seasonality_index": 0.85,
    "marketing_intensity": 0.8
}
```

**Success Response (200 OK):**
```json
{
    "predicted_price": 285.42,
    "input_summary": "Demand: 65, Hour: 16, Day: 5, Competition: 1.2, Cost: 120.5, Seasonality: 0.85, Marketing: 0.8"
}
```

**Error Response (400 Bad Request):**
```json
{
    "error": "competition_pressure must be between 0 and 2"
}
```

## 🤖 Model Architecture

The model uses **Stochastic Gradient Descent (SGD)** for linear regression:

- **Total Features**: 7 (all numeric)
- **Model Type**: Linear regression with bias term
- **Training Algorithm**: SGD
- **Preprocessing**: 
  - Feature scaling (StandardScaler normalization)
  - Mean subtraction and standard deviation scaling

### Feature Processing Pipeline

```
Raw Input (Numeric Values)
    ↓
Feature Vector Construction
    ↓
StandardScaler Normalization: (x - mean) / std
    ↓
Add Intercept/Bias Term
    ↓
Linear Prediction: y = X · θ
    ↓
Predicted Price
```

## � Feature Value Ranges

All features accept numeric values directly (no categorical encoding needed):

| Feature | Min | Max | Unit | Notes |
|---------|-----|-----|------|-------|
| `demand_index` | 0 | 100 | dimensionless | Proxy for customer demand |
| `time_slot` | 0 | 23 | hour of day | 0=midnight, 23=11 PM |
| `day_of_week` | 0 | 6 | day code | 0=Sunday, 6=Saturday |
| `competition_pressure` | 0 | 2 | dimensionless | Market competitiveness |
| `operational_cost` | 0 | 300 | currency units | Cost to operate |
| `seasonality_index` | 0 | 2 | dimensionless | Seasonal demand factor |
| `marketing_intensity` | 0 | 1 | dimensionless | Marketing spend level |

## 📝 Code Overview

### app.py

**Key Components:**

1. **CATEGORICAL_ENCODINGS**: Define mappings for categorical variables
2. **load_model()**: Load `.npz` model file with theta, mean, std
3. **validate_input()**: Validate input data types and ranges
4. **preprocess_input()**: Encode categoricals and build feature vector
5. **predict()**: Main prediction function with preprocessing
6. **API Routes**:
   - `GET /`: Serve HTML interface
   - `POST /predict`: Make predictions
   - `GET /health`: Health check endpoint
7. **Error Handlers**: Comprehensive error handling with logging

### index.html

**Features:**

- Professional gradient-based UI design
- Responsive layout (mobile & desktop)
- Interactive sliders for numeric inputs (better UX than text boxes)
- Dropdown menus for categorical selection
- Real-time slider value display
- Loading animation during prediction
- Success/error result display with styling
- Client-side validation
- Emoji icons for better UX

## 🧪 Example Predictions

### Morning Coffee (High Demand)
```json
{
    "demand_index": 85,
    "time_slot": "Morning",
    "day_of_week": "Monday",
    "competition_pressure": 6.0,
    "operational_cost": 150,
    "seasonality_index": 0.9,
    "marketing_intensity": 7.5
}
```

### Weekend Afternoon (Seasonal)
```json
{
    "demand_index": 72,
    "time_slot": "Afternoon",
    "day_of_week": "Saturday",
    "competition_pressure": 3.5,
    "operational_cost": 110,
    "seasonality_index": 1.0,
    "marketing_intensity": 5.0
}
```

## 🛡️ Error Handling

The application handles the following error scenarios:

1. **Missing Fields**: Returns 400 with field list
2. **Invalid Data Types**: Returns 400 with field name
3. **Out-of-Range Values**: Returns 400 with valid range
4. **Invalid Categorical Values**: Returns 400 with valid options
5. **Model Loading Failure**: Returns 503 Service Unavailable
6. **Server Errors**: Returns 500 with generic message (logs actual error)

## 📊 Production Deployment

### Using Gunicorn (Recommended)

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Using Waitress (Windows-friendly)

```bash
pip install waitress
waitress-serve --port=5000 app:app
```

### Environment Settings

For production, modify `app.py`:
```python
# Change debug mode
if __name__ == "__main__":
    app.run(debug=False, host="0.0.0.0", port=5000)
```

## 🔍 Monitoring & Debugging

### Health Check Endpoint

```bash
curl http://127.0.0.1:5000/health
```

Response:
```json
{
    "status": "healthy",
    "model_loaded": true,
    "features": ["demand_index", "time_slot", "day_of_week", ...]
}
```

### Application Logs

Check console output for:
- Model loading status
- Prediction requests
- Validation errors
- System errors

## 🔄 Model Retraining

To update the model:

1. Retrain in your Jupyter notebook (`index.ipynb`)
2. Save with the same format:
   ```python
   np.savez("pricing_model_sgd.npz",
            theta=theta,
            X_mean=X_mean,
            X_std=X_std,
            features=np.array(features))
   ```
3. Restart Flask application

## 📋 Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| Flask | 3.1.2 | Web framework |
| Flask-CORS | 6.0.2 | Cross-Origin Resource Sharing |
| NumPy | 2.2.6 | Numerical computing |
| scikit-learn | 1.7.2 | ML utilities (preprocessing) |
| Pandas | 2.3.3 | Data handling (optional) |
| Joblib | 1.5.3 | Model persistence (optional) |

## ⚠️ Important Notes

1. **CORS Configuration**: Currently allows requests from localhost. For production, configure specific domains:
   ```python
   CORS(app, resources={r"/predict": {"origins": ["https://yourdomain.com"]}})
   ```

2. **Model Format**: Uses `.npz` (numpy compressed) for portability

3. **Feature Order**: Must match training order. Check `MODEL["features"]` in logs

4. **Scaling Consistency**: Model uses same scaling (mean/std) as training data

## 🐛 Troubleshooting

### Issue: Model file not found
- **Solution**: Ensure `pricing_model_sgd.npz` is in the same directory as `app.py`

### Issue: CORS errors in browser
- **Solution**: Check Flask-CORS is installed and app is running on `localhost:5000`

### Issue: Predictions seem wrong
- **Solution**: Verify input ranges and categorical values match expectations

### Issue: Port 5000 already in use
- **Solution**: Change port in `app.py` or kill existing process:
  ```bash
  # Windows
  netstat -ano | findstr :5000
  taskkill /PID <PID> /F
  ```

## 📚 Additional Resources

- [Flask Documentation](https://flask.palletsprojects.com/)
- [NumPy Documentation](https://numpy.org/doc/)
- [Scikit-learn Preprocessing](https://scikit-learn.org/stable/modules/preprocessing.html)

## 📄 License

[Your License Here]

---

**Last Updated**: February 2026  
**Model Training Method**: Stochastic Gradient Descent  
**Framework**: Flask + NumPy
