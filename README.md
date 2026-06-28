# AI Recruiter - Intelligent Candidate Discovery System

An advanced AI-powered recruiting platform that intelligently ranks candidates using deep job understanding, semantic matching, and multi-signal integration. 🚀

## 🎯 Features

### 🧠 Deep Job Understanding
- Advanced NLP analysis of job descriptions
- Automatic extraction of requirements, skills, and responsibilities
- Complexity scoring and keyword analysis

### 🎯 Semantic Matching
- Sentence Transformers embeddings for contextual understanding
- Beyond keyword matching - finds true semantic fit
- Similarity scoring across job and candidate attributes

### 📊 Multi-Signal Ranking
Candidates are ranked using:
- **Semantic Similarity (40%)** - Overall profile-to-job fit
- **Skills Alignment (25%)** - Direct and semantic skill matching
- **Experience Match (20%)** - Years and type of experience
- **Behavioral Signals (15%)** - GitHub activity, learning, certifications

### 💡 Intelligent Insights
- Detailed score breakdowns for each candidate
- Key matching points highlighted
- Potential skill gaps identified
- Personalized recommendations

### 📁 Multi-Format Data Import
- CSV support for bulk uploads
- JSON/JSONL import
- Excel file support
- Automatic data validation and processing

## 🏗️ System Architecture

```
AI Recruiter/
├── backend/                    # Python FastAPI backend
│   ├── app/
│   │   ├── models/            # Pydantic data models
│   │   ├── services/          # Business logic
│   │   │   ├── embedding_service.py
│   │   │   ├── ranking_service.py
│   │   │   └── nlp_service.py
│   │   ├── routes/            # API endpoints
│   │   │   ├── jobs.py
│   │   │   ├── candidates.py
│   │   │   └── ranking.py
│   │   ├── utils/             # Utilities
│   │   └── config.py
│   ├── main.py                # FastAPI app entry point
│   └── requirements.txt
│
├── frontend/                   # React frontend
│   ├── src/
│   │   ├── components/        # React components
│   │   ├── pages/             # Page components
│   │   ├── services/          # API client
│   │   ├── styles/            # Tailwind CSS
│   │   ├── App.jsx
│   │   └── index.js
│   ├── public/
│   └── package.json
│
└── data/                       # Sample datasets
    ├── sample_jobs.json
    └── sample_candidates.json
```

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Node.js 16+
- npm or yarn

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Create Python virtual environment:
```bash
python -m venv venv
source venv/Scripts/activate  # On Windows
# or
source venv/bin/activate      # On macOS/Linux
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Download required NLP models:
```bash
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"
```

5. Run the backend server:
```bash
python main.py
```

The API will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm start
```

The application will be available at `http://localhost:3000`

## 📖 API Documentation

### Jobs Endpoints

**Create Job**
```http
POST /api/jobs
Content-Type: application/json

{
  "title": "Senior Engineer",
  "description": "...",
  "department": "Engineering",
  "seniority_level": "Senior",
  "experience_years": 5,
  "location": "Remote",
  "required_skills": ["Python", "AWS"],
  "nice_to_have_skills": ["Kubernetes"]
}
```

**List Jobs**
```http
GET /api/jobs
```

**Get Job by ID**
```http
GET /api/jobs/{job_id}
```

**Bulk Upload Jobs**
```http
POST /api/jobs/bulk/upload
Content-Type: multipart/form-data

file: <CSV/JSON file>
```

### Candidates Endpoints

**Create Candidate**
```http
POST /api/candidates
Content-Type: application/json

{
  "name": "John Doe",
  "email": "john@example.com",
  "skills": ["Python", "AWS"],
  "total_experience_years": 5,
  "bio": "..."
}
```

**List Candidates**
```http
GET /api/candidates
```

**Bulk Upload Candidates**
```http
POST /api/candidates/bulk/upload
```

### Ranking Endpoints

**Rank Candidates for Job**
```http
POST /api/ranking/rank
Content-Type: application/json

{
  "job_id": 1,
  "candidate_ids": null,  // null = rank all candidates
  "limit": 10
}
```

**Get Job Rankings**
```http
GET /api/ranking/job/{job_id}?limit=10
```

**Get Matching Jobs for Candidate**
```http
GET /api/ranking/candidate/{candidate_id}?limit=5
```

**Get System Stats**
```http
GET /api/ranking/stats
```

## 📊 Sample Data

The `data/` directory contains sample datasets:

- `sample_jobs.json` - 3 sample job postings
- `sample_candidates.json` - 4 sample candidate profiles

Load them through the UI:
1. Go to Jobs page
2. Click "Upload CSV"
3. Select `data/sample_jobs.json`
4. Repeat for candidates

## 🧮 Ranking Algorithm

### Score Calculation

Each candidate receives scores across 4 dimensions:

1. **Semantic Score** - Uses SentenceTransformer embeddings to compute cosine similarity between job description and candidate profile
2. **Skills Score** - Matches required skills with candidate skills using both direct matching and semantic similarity
3. **Experience Score** - Evaluates candidate experience against job requirements with bonus for exceeding requirements
4. **Behavioral Score** - Considers GitHub activity, project portfolio, and continuous learning (certifications)

### Final Score
```
Overall Score = (Semantic × 0.40) + (Skills × 0.25) + (Experience × 0.20) + (Behavioral × 0.15)
```

Scores range from 0 to 1, converted to percentage (0-100%) for display.

## 🎨 UI Features

### Dashboard
- Real-time system statistics
- Quick navigation to jobs and candidates
- Feature highlights

### Jobs Manager
- Create, edit, delete jobs
- Bulk CSV/JSON import
- View and rank candidates for each job

### Candidates Manager
- Add individual candidates
- Bulk import from CSV/JSON/Excel
- Track skills and experience
- Manage behavioral signals

### Ranking Results
- Ranked candidate list with scores
- Detailed score breakdowns
- Key matching points
- Identified skill gaps
- Actionable recommendations

## 🔧 Configuration

### Backend (backend/.env)
```env
PYTHONUNBUFFERED=1
DATABASE_URL=sqlite:///./recruiter.db
API_TITLE=AI Recruiter API
EMBEDDING_MODEL=all-MiniLM-L6-v2
```

### Ranking Weights (backend/app/config.py)
```python
SEMANTIC_WEIGHT = 0.40      # Job-to-profile semantic fit
SKILLS_WEIGHT = 0.25        # Skills alignment
EXPERIENCE_WEIGHT = 0.20    # Experience match
BEHAVIORAL_WEIGHT = 0.15    # Activity signals
```

## 📝 Example Workflow

1. **Add Jobs**
   - Create job postings with detailed descriptions
   - Specify required and nice-to-have skills
   - Set experience requirements

2. **Add Candidates**
   - Upload candidate profiles
   - Include skills and experience data
   - Add behavioral signals (GitHub, certifications)

3. **Run Rankings**
   - Select a job
   - Click "View Rankings"
   - System automatically ranks all candidates

4. **Review Results**
   - See ranked candidates with match percentages
   - Review individual score breakdowns
   - Identify key matches and gaps
   - Make informed hiring decisions

## 🤝 Contributing

Contributions are welcome! Areas for enhancement:
- Additional NLP models and analysis
- Advanced filtering options
- Resume parsing integration
- Interview scheduling
- Offer management

## 📄 License

This project is open source and available under the MIT License.

## 🆘 Troubleshooting

### Backend won't start
- Check Python version (3.9+)
- Ensure all dependencies installed: `pip install -r requirements.txt`
- Verify no other service on port 8000

### Frontend shows "API Connection Error"
- Verify backend is running on port 8000
- Check CORS is enabled (should be by default)
- Verify `.env` has correct `REACT_APP_API_URL`

### Embeddings not loading
- Run: `python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('all-MiniLM-L6-v2')"`
- This downloads ~100MB model, may take a few minutes first time

### Out of memory with large datasets
- Process candidates in batches
- Use the `limit` parameter in ranking API
- Consider using PostgreSQL instead of SQLite for production

## 🚀 Next Steps

1. Load sample data through the UI
2. Create your own jobs and candidates
3. Run ranking to see the system in action
4. Customize scoring weights for your use case
5. Integrate with your existing HR system

---

**Happy Recruiting! 🎉**
