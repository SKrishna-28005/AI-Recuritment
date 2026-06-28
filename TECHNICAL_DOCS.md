# Technical Architecture - AI Recruiter

## System Overview

The AI Recruiter is a full-stack web application designed to intelligently rank candidates for job positions using AI and machine learning. The system employs multiple ranking signals to provide nuanced, context-aware candidate recommendations.

## Technology Stack

### Backend
- **Framework**: FastAPI 0.104.1
- **Server**: Uvicorn (ASGI)
- **Language**: Python 3.9+
- **Key Libraries**:
  - `sentence-transformers`: Semantic embeddings
  - `nltk`: Natural language processing
  - `scikit-learn`: Machine learning utilities
  - `numpy/pandas`: Data processing
  - `pydantic`: Data validation

### Frontend
- **Library**: React 18.2.0
- **Routing**: React Router 6
- **Styling**: Tailwind CSS 3.3.6
- **HTTP Client**: Axios
- **UI Components**: Lucide React, React Icons
- **Notifications**: React Hot Toast
- **Animations**: Framer Motion

### Database
- **Primary**: SQLite (development)
- **Production-ready**: Can scale to PostgreSQL

## Architecture Components

### 1. API Layer (Backend Routes)

#### `/api/jobs`
- **POST**: Create job posting
- **GET**: List all jobs
- **GET /{id}**: Get specific job
- **PUT /{id}**: Update job
- **DELETE /{id}**: Delete job
- **POST /bulk/upload**: Bulk import jobs

#### `/api/candidates`
- **POST**: Create candidate profile
- **GET**: List all candidates
- **GET /{id}**: Get specific candidate
- **PUT /{id}**: Update candidate
- **DELETE /{id}**: Delete candidate
- **POST /{id}/behavioral-signals**: Update signals
- **POST /bulk/upload**: Bulk import candidates

#### `/api/ranking`
- **POST /rank**: Rank candidates for job
- **GET /job/{jobId}**: Get rankings for job
- **GET /candidate/{candidateId}**: Get matching jobs
- **GET /stats**: System statistics

### 2. Service Layer (Business Logic)

#### EmbeddingService
```python
class EmbeddingService:
    - get_embeddings(text): Generate embeddings for text
    - get_batch_embeddings(texts): Batch embedding generation
    - calculate_similarity(): Cosine similarity between embeddings
    - find_similar_skills(): Match skills semantically
```

**Purpose**: Handles semantic understanding using Sentence Transformers model (all-MiniLM-L6-v2)

#### NLPService
```python
class NLPService:
    - extract_entities(): Extract skills, seniority from text
    - extract_requirements(): Parse job requirements
    - analyze_job_description(): Comprehensive job analysis
    - _calculate_complexity(): Measure job complexity
```

**Purpose**: NLP analysis of job descriptions and candidate profiles

#### RankingService
```python
class RankingService:
    - rank_candidates(): Main ranking orchestrator
    - _calculate_scores(): Multi-dimensional scoring
    - _calculate_semantic_score(): Semantic matching
    - _calculate_skills_score(): Skills alignment
    - _calculate_experience_score(): Experience matching
    - _calculate_behavioral_score(): Activity signals
    - _identify_key_matches(): Highlight strengths
    - _identify_gaps(): Identify weaknesses
    - _generate_recommendation(): Create recommendation text
```

**Purpose**: Orchestrates the ranking algorithm combining all signals

### 3. Data Models (Pydantic Schemas)

#### JobResponse
```python
- title: str
- description: str
- department: str
- seniority_level: str
- experience_years: int
- location: str
- required_skills: List[str]
- nice_to_have_skills: List[str]
- responsibilities: List[str]
- embeddings: Optional[List[float]]
```

#### CandidateResponse
```python
- name: str
- email: str
- phone: Optional[str]
- location: str
- skills: List[str]
- experience: List[ExperienceEntry]
- education: List[EducationEntry]
- total_experience_years: float
- bio: str
- behavioral_signals: CandidateBehavioral
- embeddings: Optional[List[float]]
```

#### RankingResult
```python
- candidate_id: int
- candidate_name: str
- rank: int
- scores: RankingScore (4-dimensional)
- match_percentage: float
- key_matches: List[str]
- gaps: List[str]
- recommendation: str
```

### 4. Ranking Algorithm Details

#### Multi-Dimensional Scoring

1. **Semantic Score (40% weight)**
   - Computes cosine similarity between job description and candidate bio
   - Uses pre-trained SentenceTransformer embeddings
   - Range: 0.0 to 1.0
   - Fallback: Jaccard similarity on keywords

2. **Skills Score (25% weight)**
   - Direct skill matching: Count common skills
   - Semantic matching: Find similar skills using embeddings
   - Score = (direct_matches + 0.8*semantic_matches) / total_required_skills
   - Range: 0.0 to 1.0

3. **Experience Score (20% weight)**
   - Compares candidate years to required years
   - Bonus: Up to +0.2 for exceeding requirements (diminishing)
   - Penalty: Score reduced if insufficient experience
   - Range: 0.0 to 1.2 (capped at 1.0)

4. **Behavioral Score (15% weight)**
   - GitHub activity score: github_activity / 100 × 0.4
   - Learning score: certifications / 5 × 0.3
   - Project portfolio: projects / 10 × 0.3
   - Range: 0.0 to 1.0

#### Final Scoring Formula
```
Overall Score = (Semantic × 0.40) + 
                (Skills × 0.25) + 
                (Experience × 0.20) + 
                (Behavioral × 0.15)

Range: 0.0 - 1.0 (displayed as percentage)
```

#### Recommendation Tier
- **≥ 0.85**: 🌟 Highly Recommended
- **≥ 0.75**: ✓ Recommended
- **≥ 0.60**: ◆ Promising
- **≥ 0.45**: ⊗ Marginal
- **< 0.45**: ✗ Not Recommended

### 5. Data Processing Pipeline

#### DataLoader
- Auto-detects file format (CSV, JSON, JSONL, Excel)
- Handles encoding and parsing errors gracefully
- Returns list of dictionaries

#### DataProcessor
- Validates required fields
- Transforms raw data to Pydantic models
- Calculates derived fields (total_experience_years)
- Handles optional nested objects

#### In-Memory Store
- Stores jobs and candidates in memory
- Suitable for POC (production: use database)
- Provides CRUD operations

### 6. Frontend Architecture

#### Page Components
- **Dashboard**: System overview and statistics
- **JobManager**: Job CRUD and viewing
- **CandidateManager**: Candidate CRUD and profile management
- **RankingResults**: Display ranked candidates with detailed analysis

#### Key UI Components
- **Header**: Navigation and branding
- **StatsCard**: Metric display cards
- **RankingCard**: Individual ranking result display
- **ScoreVisualization**: Bar chart representation of scores

#### State Management
- React hooks (useState, useEffect)
- Direct API calls via Axios
- Toast notifications for feedback

#### API Integration
- Centralized `api.js` service
- Wrapper functions for all endpoints
- Automatic error handling

## Data Flow Diagram

```
┌─────────────────┐
│   React UI      │
└────────┬────────┘
         │
    ┌────▼─────┐
    │  Axios   │
    │ API Call │
    └────┬─────┘
         │
    ┌────▼──────────────┐
    │  FastAPI Router   │
    │  (jobs, candidates│
    │   ranking)        │
    └────┬──────────────┘
         │
    ┌────▼───────────────────┐
    │  Service Layer          │
    │ ┌──────────────────┐    │
    │ │ RankingService   │    │
    │ │ - Orchestrator   │    │
    │ └───┬──────────────┘    │
    │     ├─► EmbeddingService│
    │     │   (Semantic)      │
    │     ├─► NLPService      │
    │     │   (Text Analysis) │
    │     └─► Config          │
    │        (Weights)        │
    └────┬───────────────────┘
         │
    ┌────▼──────────────┐
    │  In-Memory Store  │
    │  (Jobs & Cands)   │
    └───────────────────┘
```

## Ranking Process Flow

```
1. User selects Job
       ↓
2. API receives ranking request
       ↓
3. Fetch job and all candidates
       ↓
4. For each candidate:
   ├─ Generate embeddings (job & candidate)
   ├─ Calculate semantic score
   ├─ Parse and match skills
   ├─ Evaluate experience
   ├─ Assess behavioral signals
   ├─ Combine scores (weighted average)
   ├─ Identify matches and gaps
   └─ Generate recommendation
       ↓
5. Sort candidates by overall score
       ↓
6. Return top-K ranked candidates
       ↓
7. Frontend displays rich UI with:
   ├─ Ranked list
   ├─ Score breakdowns
   ├─ Key matches
   ├─ Identified gaps
   └─ Recommendations
```

## Performance Considerations

### Optimization Strategies
1. **Batch Processing**: Embeddings generated in batches for efficiency
2. **Caching**: Could cache embeddings (future enhancement)
3. **Model Selection**: Using lightweight all-MiniLM-L6-v2 (~80MB)
4. **Lazy Loading**: Models loaded on first request

### Scalability Limits
- Current: In-memory store limits to ~10K records
- Recommended: Switch to PostgreSQL for >100K records
- Throughput: ~100 candidates ranked per second on 8GB RAM machine

## Error Handling

### Backend
- Pydantic validation for all inputs
- Try-catch blocks in service layer
- HTTP status codes (400, 404, 500)
- Detailed error messages in responses

### Frontend
- Axios error interceptors
- Toast notifications for errors
- Graceful fallbacks for failed requests
- Loading states during API calls

## Security Considerations

### Current (Development)
- CORS enabled for localhost
- No authentication/authorization
- In-memory data (volatile)

### Production Recommendations
- Add JWT authentication
- Implement role-based access control
- Use PostgreSQL with encrypted passwords
- Add rate limiting
- Validate all file uploads
- Use HTTPS
- Add audit logging

## Extension Points

### Easy to Enhance
1. **Additional Ranking Signals**: Add more dimensions to scoring
2. **NLP Models**: Swap embedding models or add custom ones
3. **Data Sources**: Add resume parsing, LinkedIn integration
4. **Visualizations**: Add charts and analytics
5. **Export Features**: PDF reports, email integrations
6. **Interviews**: Add scheduling and interview management

## Testing Strategy

### Recommended Tests
- **Unit**: Individual service functions
- **Integration**: API endpoints with test data
- **E2E**: Complete workflows from UI

### Sample Test Data
- `data/sample_jobs.json`: 3 jobs
- `data/sample_candidates.json`: 4 candidates

## Deployment

### Docker Deployment (Recommended)
```dockerfile
# Backend Dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "main.py"]

# Frontend Dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package.json package-lock.json .
RUN npm ci
COPY . .
RUN npm run build
CMD ["npm", "start"]
```

### Environment Variables
- Backend: `DATABASE_URL`, `EMBEDDING_MODEL`
- Frontend: `REACT_APP_API_URL`

---

**For detailed implementation, see source code with inline comments.**
