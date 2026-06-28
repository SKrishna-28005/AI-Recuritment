# Getting Started Guide - AI Recruiter

## System Requirements

- **Python**: 3.9 or higher
- **Node.js**: 16.0 or higher
- **RAM**: 4GB minimum (8GB recommended)
- **Storage**: 2GB for dependencies

## Step-by-Step Setup

### 1. Backend Setup (Python/FastAPI)

#### On Windows:
```powershell
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Download NLP models (one-time)
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"

# Run backend server
python main.py
```

#### On macOS/Linux:
```bash
# Navigate to backend
cd backend

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Download NLP models
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"

# Run backend server
python main.py
```

**Expected Output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

### 2. Frontend Setup (React)

#### In a new terminal window:
```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

**Expected Output:**
```
Compiled successfully!
You can now view ai-recruiter-frontend in the browser.
  Local:            http://localhost:3000
```

### 3. Access the Application

Open your browser and navigate to:
```
http://localhost:3000
```

## Loading Sample Data

### Via UI:

1. **Load Sample Jobs:**
   - Go to "Jobs" page
   - Click "Upload CSV"
   - Select: `data/sample_jobs.json`
   - Wait for confirmation

2. **Load Sample Candidates:**
   - Go to "Candidates" page
   - Click "Upload CSV"
   - Select: `data/sample_candidates.json`
   - Wait for confirmation

### Via API (curl):

```bash
# Upload jobs
curl -X POST "http://localhost:8000/api/jobs/bulk/upload" \
  -F "file=@data/sample_jobs.json"

# Upload candidates
curl -X POST "http://localhost:8000/api/candidates/bulk/upload" \
  -F "file=@data/sample_candidates.json"
```

## Running Your First Ranking

1. Load the sample data (steps above)
2. Go to "Jobs" page
3. Click the "view" (eye icon) on a job
4. See candidates ranked by AI
5. Explore the detailed rankings and recommendations

## Testing the System

### Quick API Test:

```bash
# Check API health
curl http://localhost:8000/health

# Get system stats
curl http://localhost:8000/api/ranking/stats

# List all jobs
curl http://localhost:8000/api/jobs

# List all candidates
curl http://localhost:8000/api/candidates
```

### Expected responses:
- Health: `{"status":"healthy"}`
- Stats: `{"total_jobs":3,"total_candidates":4,...}`

## Port Configuration

By default:
- **Backend API**: `http://localhost:8000`
- **Frontend**: `http://localhost:3000`

To change ports:

**Backend**: Edit `backend/main.py` last line
```python
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)  # Change 8001
```

**Frontend**: Create `.env.local` in frontend folder
```
PORT=3001
```

## Stopping the Services

**Backend**: Press `Ctrl+C` in the terminal running the backend

**Frontend**: Press `Ctrl+C` in the terminal running npm

## Common Issues & Solutions

### Issue: "ModuleNotFoundError: No module named 'fastapi'"
**Solution**: Make sure virtual environment is activated and run:
```bash
pip install -r requirements.txt
```

### Issue: "Cannot connect to API"
**Solution**: 
1. Verify backend is running: `http://localhost:8000`
2. Check no firewall is blocking port 8000
3. Restart backend and frontend

### Issue: "NLP models downloading takes too long"
**Solution**: This is normal on first run (100MB model download). Check your internet speed.

### Issue: Frontend shows blank page
**Solution**:
1. Clear browser cache (Ctrl+Shift+Delete)
2. Restart frontend server
3. Check browser console for errors (F12)

### Issue: Out of memory during ranking
**Solution**: 
1. Reduce number of candidates in a single ranking
2. Close other applications
3. Use the `limit` parameter in API calls

## Performance Tips

1. **First-time setup**: The embedding model downloads (~100MB) on first use
2. **Large datasets**: Process in batches of 100-500 candidates
3. **Browser performance**: Use Chrome or Firefox for best results
4. **Backend performance**: Run on machine with 8GB+ RAM for optimal speed

## Next Steps

1. ✅ Complete setup (both backend and frontend running)
2. ✅ Load sample data
3. ✅ Run your first ranking
4. Create your own jobs and candidates
5. Export rankings for your hiring team
6. Integrate with your ATS/HR system

## Getting Help

### Check Logs:
- **Backend**: Look at terminal output for errors
- **Frontend**: Open browser DevTools (F12) → Console tab

### API Documentation:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Backend Health Check:
```bash
curl -i http://localhost:8000/health
```

---

**Congratulations! Your AI Recruiter system is ready! 🎉**
