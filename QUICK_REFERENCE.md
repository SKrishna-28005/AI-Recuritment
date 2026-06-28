# AI Recruiter - Quick Reference Guide

## 🚀 Quick Start (5 minutes)

### Step 1: Start Backend
```powershell
cd backend
.\venv\Scripts\activate
python main.py
# Wait for: "Uvicorn running on http://0.0.0.0:8000"
```

### Step 2: Start Frontend (new terminal)
```bash
cd frontend
npm start
# Opens http://localhost:3000 automatically
```

### Step 3: Load Sample Data
1. Go to "Jobs" → Click "Upload CSV" → Select `data/sample_jobs.json`
2. Go to "Candidates" → Click "Upload CSV" → Select `data/sample_candidates.json`

### Step 4: Run First Ranking
1. Navigate to Jobs page
2. Click "view" (eye icon) on any job
3. See AI-ranked candidates!

---

## 📊 UI Navigation

### Dashboard (Home)
- Overview stats
- System status
- Quick links to create jobs/candidates

### Jobs Page
- **Create**: Click "New Job"
- **Upload**: Click "Upload CSV"
- **Rank**: Click eye icon to see ranked candidates
- **Delete**: Click trash icon

### Candidates Page
- **Create**: Click "New Candidate"
- **Upload**: Click "Upload CSV" (CSV/JSON/Excel)
- **Delete**: Click trash icon

### Ranking Results Page
- Candidates sorted by match score
- Individual score breakdowns
- Key matches highlighted
- Gaps identified
- Recommendations provided

---

## 🎯 Key Features Explained

### Semantic Matching (40%)
- Understands context, not just keywords
- Uses AI embeddings to find true fit
- Example: "Cloud infrastructure" matches with "AWS" or "Azure"

### Skills Alignment (25%)
- Direct skill matching (exact keywords)
- Semantic matching (similar skills)
- Example: "Python" matches "Data Science"

### Experience Match (20%)
- Years of experience evaluation
- Bonus for exceeding requirements
- Penalty for falling short

### Behavioral Signals (15%)
- GitHub activity score
- Project portfolio count
- Continuous learning (certifications)
- Open source contributions

---

## 📝 File Formats

### CSV Example (Jobs)
```csv
title,description,department,experience_years,location,required_skills
"Software Engineer","Build web apps...","Engineering",3,"Remote","Python,React,AWS"
```

### JSON Example (Candidates)
```json
[
  {
    "name": "John Doe",
    "email": "john@example.com",
    "skills": ["Python", "AWS"],
    "total_experience_years": 5
  }
]
```

---

## 🔍 API Quick Reference

### Health Check
```bash
curl http://localhost:8000/health
```

### List Jobs
```bash
curl http://localhost:8000/api/jobs
```

### List Candidates
```bash
curl http://localhost:8000/api/candidates
```

### Rank Candidates
```bash
curl -X POST http://localhost:8000/api/ranking/rank \
  -H "Content-Type: application/json" \
  -d '{
    "job_id": 1,
    "limit": 10
  }'
```

### Get Matching Jobs for Candidate
```bash
curl http://localhost:8000/api/ranking/candidate/1
```

---

## ⚙️ Configuration

### Change Ranking Weights
Edit: `backend/app/config.py`
```python
SEMANTIC_WEIGHT = 0.40      # Change these
SKILLS_WEIGHT = 0.25
EXPERIENCE_WEIGHT = 0.20
BEHAVIORAL_WEIGHT = 0.15
```

### Change Backend Port
Edit: `backend/main.py` (last line)
```python
uvicorn.run(app, host="0.0.0.0", port=8001)  # 8001 instead of 8000
```

### Change Frontend Port
Create: `frontend/.env.local`
```
PORT=3001
```

---

## 🐛 Troubleshooting Checklist

- [ ] Python 3.9+ installed? `python --version`
- [ ] Node 16+ installed? `node --version`
- [ ] Backend running? Visit `http://localhost:8000`
- [ ] Frontend running? Visit `http://localhost:3000`
- [ ] Virtual env activated? Check terminal (should show `(venv)`)
- [ ] Dependencies installed? `pip list` should show `fastapi`, `sentence-transformers`
- [ ] Sample data loaded? Check Jobs and Candidates pages
- [ ] Browser cache cleared? Ctrl+Shift+Delete

---

## 📊 Understanding the Scores

### Match Percentage Interpretation
- **85-100%** 🌟: Excellent fit - Interview candidate
- **75-84%**: Good fit - Strong consideration
- **60-74%**: Promising fit - May need training
- **45-59%**: Marginal fit - Substantial learning required
- **0-44%**: Poor fit - Not recommended

### Score Breakdown
- **Semantic**: How well does candidate profile match job description overall?
- **Skills**: Do they have the right technical skills?
- **Experience**: Do they have enough relevant experience?
- **Behavioral**: Are they actively learning and growing?

---

## 🎓 Learning Resources

### Included Documentation
- `README.md` - Full system overview
- `SETUP_GUIDE.md` - Detailed setup instructions
- `TECHNICAL_DOCS.md` - Architecture and implementation
- `QUICK_REFERENCE.md` - This file!

### Key Technologies
- **FastAPI**: `https://fastapi.tiangolo.com/`
- **React**: `https://react.dev/`
- **Sentence Transformers**: `https://www.sbert.net/`
- **Tailwind CSS**: `https://tailwindcss.com/`

---

## 💡 Pro Tips

1. **Bulk Import**: Upload CSV/JSON files with many candidates at once
2. **Custom Scores**: Adjust weights in config based on your priorities
3. **API First**: Use API for automation and integration
4. **Batch Processing**: Rank candidates in groups of 100-500 for speed
5. **Export Results**: Use browser's "Save As" to export rankings

---

## ✅ Success Checklist

After setup, you should be able to:
- [ ] Access dashboard at localhost:3000
- [ ] Create a job posting
- [ ] Add candidate profiles
- [ ] View system stats
- [ ] Run candidate rankings
- [ ] See detailed score breakdowns
- [ ] Identify key matches and gaps
- [ ] Get AI recommendations

---

## 🆘 Need Help?

### Check These First
1. Backend console output for errors
2. Browser console (F12) for frontend errors
3. Verify ports 8000 and 3000 are available
4. Ensure virtual environment is activated

### Common Errors
- **Connection refused**: Backend not running
- **Module not found**: Dependencies not installed
- **CORS error**: Check API URL in frontend .env
- **Out of memory**: Reduce candidate batch size

---

**Happy recruiting! 🎉 For detailed info, see README.md or TECHNICAL_DOCS.md**
