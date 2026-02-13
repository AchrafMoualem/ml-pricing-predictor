# 🚀 QUICK START GUIDE

## Dynamic Pricing Predictor - Flask Deployment

A production-ready ML deployment for dynamic price prediction using Flask.

---

## ⚡ 5-Minute Setup

### 1. **Install Dependencies** (1 minute)

```bash
pip install -r requirements.txt
```

Verify installation:
```bash
pip list | grep Flask
```

### 2. **Start Flask Server** (30 seconds)

```bash
python app.py
```

✓ You should see:
```
 * Serving Flask app 'app'
 * Running on http://127.0.0.1:5000
```

### 3. **Open Web Interface** (30 seconds)

Open your browser and navigate to:
```
http://localhost:5000
```

💻 You'll see the Dynamic Pricing Predictor UI with:
- Numeric sliders for all 7 features
- Professional gradient design
- Real-time predictions

### 4. **Make Your First Prediction** (1 minute)

**Example Input (Numeric Values):**
- Demand Index: 75
- Time Slot: 18 (6 PM)
- Day of Week: 5 (Friday)
- Competition Pressure: 1.2
- Operational Cost: 150
- Seasonality Index: 0.85
- Marketing Intensity: 0.7

Click **"🔮 Predict Price"** → Get prediction!

---

## 📊 Input Guide

**All 7 Features Use Numeric Sliders (0-1 scale or as indicated):**

| Feature | Range | Type | Example |
|---------|-------|------|---------|
| **Demand Index** | 0–100 | Float | 75 |
| **Time Slot** | 0–23 (hours) | Integer | 18 (6 PM) |
| **Day of Week** | 0–6 (days) | Integer | 5 (Friday) |
| **Competition Pressure** | 0–2 | Float | 1.2 |
| **Operational Cost** | 0–300 | Float | 150 |
| **Seasonality Index** | 0–2 | Float | 0.85 |
| **Marketing Intensity** | 0–1 | Float | 0.7 |

---

## 🧪 Testing the API

### Option A: Using the Web Interface
1. Simply fill the form and click "Predict Price"
2. See result instantly below the form

### Option B: Using Command Line (Advanced)

**Installation:**
```bash
pip install requests
```

**Run tests:**
```bash
python test_api.py
```

This will:
- ✓ Check server health
- ✓ Test 5 prediction scenarios
- ✓ Test error handling
- ✓ Show summary report

**Example output:**
```
✓ Server is running and healthy
✓ Model Loaded: True

✓ Baseline case validation: PASS
✓ Prediction successful: $125.43
```

### Option C: Direct API Call (cURL)

```bash
curl -X POST http://127.0.0.1:5000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "demand_index": 65,
    "time_slot": "Evening",
    "day_of_week": "Friday",
    "competition_pressure": 4.5,
    "operational_cost": 150,
    "seasonality_index": 0.85,
    "marketing_intensity": 7
  }'
```

**Response:**
```json
{
  "prediction": 145.67
}
```

---

## 📁 Files Overview

```
ml-pricing-predictor/
│
├── 📄 app.py                          ← Flask application (MAIN)
├── 📄 index.html                      ← Web interface (MAIN)
├── 📄 config.py                       ← Configuration & test cases
├── 📄 test_api.py                     ← API testing script
├── 📄 README.md                       ← Full documentation
├── 📄 QUICKSTART.md                   ← This file
├── 📊 pricing_model_sgd.npz          ← Trained model
├── 📋 requirements.txt                ← Python dependencies
└── 📊 part1_pricing_gradient_descent_dirty.csv  ← Training data (reference)
```

---

## 🔑 Key Features

### ✅ Production-Ready
- Comprehensive error handling
- Input validation
- Logging system
- Health check endpoint

### ✅ Professional UI
- Responsive design (mobile & desktop)
- Interactive sliders for better UX
- Dropdown menus for categories
- Real-time feedback and animations
- Success/error result display

### ✅ Backend Robustness
- Categorical encoding (Morning→0, Afternoon→1, etc.)
- Feature scaling/normalization
- Model versioning via .npz format
- CORS support for cross-domain requests

### ✅ Well-Documented
- Inline code comments
- Configuration constants
- Test cases with examples
- API documentation
- This quick-start guide

---

## 🔧 Common Tasks

### Change Port Number

Edit `app.py`, last line:
```python
app.run(debug=False, host="127.0.0.1", port=8000)  # Changed from 5000
```

Then restart and access: `http://localhost:8000`

### Enable Debug Mode (Development Only)

Edit `app.py`:
```python
app.run(debug=True, host="127.0.0.1", port=5000)
```

Features:
- Auto-restart on code changes
- Detailed error pages
- Interactive debugger

⚠️ **Never enable in production!**

### Update the Model

1. Retrain your model in Jupyter notebook
2. Save as:
   ```python
   np.savez("pricing_model_sgd.npz",
            theta=theta,
            X_mean=X_mean,
            X_std=X_std,
            features=np.array(features))
   ```
3. Restart Flask: `python app.py`

### Monitor API Health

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

---

## 🐛 Troubleshooting

### Problem: "ModuleNotFoundError: No module named 'flask'"
**Solution:**
```bash
pip install -r requirements.txt
# Or individually:
pip install Flask Flask-CORS numpy
```

### Problem: "Port 5000 already in use"
**Solution (Windows):**
```bash
# Find process using port 5000
netstat -ano | findstr :5000

# Kill it (replace 1234 with actual PID)
taskkill /PID 1234 /F

# Or change port in app.py
```

### Problem: "Model file not found"
**Solution:**
```bash
# Verify pricing_model_sgd.npz exists in same directory as app.py
ls -la pricing_model_sgd.npz
# If not found, retrain and save model
```

### Problem: Predictions seem unrealistic
**Solution:**
1. Check input ranges (see Input Guide above)
2. Verify categorical values match exactly: "Morning" not "morning"
3. Ensure model was trained on similar data

### Problem: Browser shows CORS error
**Solution:**
- CORS is already enabled in `app.py`
- Clear browser cache (Ctrl+Shift+Del)
- Try different browser
- Ensure using `http://` not `https://`

---

## 🚀 Deployment to Production

### Using Gunicorn (Recommended)

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Using Waitress (Windows-Friendly)

```bash
pip install waitress
waitress-serve --port=5000 app:app
```

### Docker Deployment

Create `Dockerfile`:
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:5000", "app:app"]
```

Build and run:
```bash
docker build -t pricing-predictor .
docker run -p 5000:5000 pricing-predictor
```

---

## 📈 Next Steps

1. ✅ **Try predictions** using the web interface
2. ✅ **Run tests** with `python test_api.py`
3. ✅ **Read README.md** for full documentation
4. ✅ **Review config.py** for feature validation
5. ✅ **Deploy** to production using Gunicorn

---

## 📞 Support

**Check these files for help:**
- `README.md` - Complete documentation
- `config.py` - Feature ranges and test cases
- `app.py` - Comments on each function
- `test_api.py` - Usage examples

---

## ✨ You're All Set!

1. **Server running?** ✓
2. **Web UI loaded?** ✓
3. **Making predictions?** ✓

🎉 Your dynamic pricing predictor is ready to use!

---

**Created:** February 2026  
**Framework:** Flask + NumPy  
**Model:** Stochastic Gradient Descent (SGD)
