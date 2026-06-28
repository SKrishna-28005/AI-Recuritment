#!/usr/bin/env python3
"""
Redrob Hackathon - Candidate Ranker (optimized for speed & correctness)

Strategy:
  Pass 1 (FAST - pure Python, no ML):
    - Stream candidates.jsonl line-by-line
    - Apply hard filters (experience, consulting-only, inactivity)
    - Score with: direct_skill_match + experience + behavioral_signals
    - Keep top 2000

  Pass 2 (DEEP - semantic embeddings):
    - Load sentence-transformer model ONCE
    - Pre-embed all job skills
    - Score top 2000 candidates with semantic similarity
    - Re-rank and take final top 100

  Output: submission.csv per validate_submission.py spec
"""
import json
import csv
import sys
import os
import argparse
from datetime import datetime, date
from typing import Optional

# ─────────────────────────────────────────────────────────────
# Config / Weights
# ─────────────────────────────────────────────────────────────
SKILLS_WEIGHT      = 0.25
EXPERIENCE_WEIGHT  = 0.20
BEHAVIORAL_WEIGHT  = 0.15
SEMANTIC_WEIGHT    = 0.40

REFERENCE_DATE     = datetime(2026, 6, 28)
INACTIVITY_CUTOFF  = 180  # days

# Job requirements derived from JD
REQUIRED_EXPERIENCE_YEARS = 5

JD_TEXT = """
Senior AI Engineer Founding Team. Production experience with embeddings-based retrieval systems
such as sentence-transformers, OpenAI embeddings, BGE, E5, deployed to real users.
Production experience with vector databases or hybrid search infrastructure including
Pinecone, Weaviate, Qdrant, Milvus, OpenSearch, Elasticsearch, FAISS.
Strong Python. Hands-on experience designing evaluation frameworks for ranking systems 
including NDCG, MRR, MAP, offline-to-online correlation, A/B test interpretation.
LLM fine-tuning LoRA QLoRA PEFT. Learning-to-rank XGBoost neural.
Recommendation system search retrieval ranking candidate matching.
Startup product company applied ML AI production deployment.
"""

REQUIRED_SKILLS = {
    "python", "sentence-transformers", "sentence transformers",
    "openai embeddings", "bge", "e5", "embeddings", "embedding",
    "pinecone", "weaviate", "qdrant", "milvus", "opensearch",
    "elasticsearch", "faiss", "vector database", "vector db",
    "ndcg", "mrr", "map", "a/b testing", "hybrid search",
    "retrieval", "ranking", "recommendation", "rag",
    "llm", "fine-tuning", "fine tuning", "lora", "qlora", "peft",
    "transformers", "bert", "nlp", "ir",
}

NICE_TO_HAVE_SKILLS = {
    "xgboost", "learning-to-rank", "learning to rank",
    "pytorch", "tensorflow", "keras",
    "distributed systems", "kafka", "spark",
    "open source", "open-source",
}

CONSULTING_FIRMS = {
    "tcs", "infosys", "wipro", "accenture",
    "cognizant", "capgemini", "hcl", "tech mahindra",
}

IRRELEVANT_TITLES = {
    "marketing", "sales", "hr ", "human resource",
    "recruiter", "finance", "operations manager",
    "business development", "account manager",
}


# ─────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────
def parse_date(s: Optional[str]) -> Optional[datetime]:
    if not s:
        return None
    for fmt in ("%Y-%m-%d", "%Y-%m", "%Y"):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            continue
    return None


def days_since_active(last_active_str: Optional[str]) -> int:
    dt = parse_date(last_active_str)
    if dt is None:
        return 0
    return (REFERENCE_DATE - dt).days


def skills_from_list(raw_skills) -> list:
    """Extract skill names from either list-of-strings or list-of-dicts."""
    if not raw_skills:
        return []
    if isinstance(raw_skills, list):
        result = []
        for s in raw_skills:
            if isinstance(s, dict):
                result.append(s.get("name", "").lower().strip())
            elif isinstance(s, str):
                result.append(s.lower().strip())
        return [s for s in result if s]
    if isinstance(raw_skills, str):
        return [s.lower().strip() for s in raw_skills.split(",") if s.strip()]
    return []


def direct_skill_score(candidate_skills_lower: set) -> float:
    """Direct + nice-to-have match score (0-1)."""
    req_hits = len(REQUIRED_SKILLS & candidate_skills_lower)
    nice_hits = len(NICE_TO_HAVE_SKILLS & candidate_skills_lower)
    # Partial substring match for multi-word skills
    partial = 0
    for rs in REQUIRED_SKILLS:
        if any(rs in cs or cs in rs for cs in candidate_skills_lower):
            partial += 0.5
    total = req_hits + (nice_hits * 0.5) + partial
    return min(1.0, total / max(len(REQUIRED_SKILLS), 1))


def experience_score(total_yrs: float) -> float:
    req = REQUIRED_EXPERIENCE_YEARS
    if total_yrs >= req:
        excess = min(total_yrs - req, req)
        return min(1.0, 1.0 + (excess / max(req, 1)) * 0.2)
    else:
        return min(1.0, (total_yrs / max(req, 1)) * 0.9)


def behavioral_score(signals: dict) -> float:
    github  = min(1.0, (signals.get("github_activity_score") or 0.0) / 100.0)
    certs   = min(1.0, (signals.get("certification_count") or 0) / 5.0)
    projects= min(1.0, (signals.get("project_count") or 0) / 10.0)
    base    = (github * 0.4 + certs * 0.3 + projects * 0.3) / 1.0

    mult = 1.0
    rr = signals.get("recruiter_response_rate")
    if rr is not None:
        if rr < 0.10:
            mult *= 0.2
        elif rr < 0.20:
            mult *= 0.4
        elif rr < 0.50:
            mult *= 0.7

    last_active = signals.get("last_active_date")
    inactive_days = days_since_active(last_active)
    if inactive_days > INACTIVITY_CUTOFF:
        mult *= 0.2

    open_to_work = signals.get("open_to_work_flag", True)
    if not open_to_work:
        mult *= 0.5

    return min(1.0, max(0.0, base * mult))


def title_penalty(career_history: list) -> float:
    if not career_history:
        return 1.0
    latest = career_history[0].get("title", "").lower()
    if any(t in latest for t in IRRELEVANT_TITLES):
        return 0.4
    return 1.0


def is_consulting_only(career_history: list) -> bool:
    if not career_history:
        return False
    for role in career_history:
        company = role.get("company", "").lower()
        if not any(cf in company for cf in CONSULTING_FIRMS):
            return False
    return True


def title_chaser(career_history: list) -> float:
    if len(career_history) < 3:
        return 1.0
    short = sum(1 for r in career_history if (r.get("duration_months") or 0) < 18)
    if short >= 3:
        return 0.6
    return 1.0


def build_candidate_text(profile: dict, career_history: list, skills: list) -> str:
    """Build a rich text blob for semantic embedding."""
    parts = []
    summary = profile.get("summary") or profile.get("headline") or ""
    if summary:
        parts.append(summary)
    for role in career_history[:4]:
        desc = role.get("description") or ""
        title = role.get("title") or ""
        company = role.get("company") or ""
        parts.append(f"{title} at {company}: {desc}")
    if skills:
        parts.append("Skills: " + ", ".join(skills[:30]))
    return "\n".join(parts)[:4000]  # keep token budget manageable


def fast_score(candidate_skills: set, total_yrs: float, signals: dict,
               career_history: list) -> float:
    s  = direct_skill_score(candidate_skills) * SKILLS_WEIGHT
    e  = experience_score(total_yrs) * EXPERIENCE_WEIGHT
    b  = behavioral_score(signals) * BEHAVIORAL_WEIGHT
    tp = title_penalty(career_history)
    tc = title_chaser(career_history)
    # Semantic placeholder = 0.5 (average)
    sem = 0.5 * SEMANTIC_WEIGHT
    return (s + e + b + sem) * tp * tc


def generate_reasoning(profile: dict, career: list, skills: list,
                       total_yrs: float, score_pct: float, signals: dict) -> str:
    bits = []
    bits.append(f"Score: {score_pct:.1f}%.")
    latest_title = career[0].get("title", "N/A") if career else "N/A"
    bits.append(f"Latest role: {latest_title}.")
    bits.append(f"Experience: {total_yrs:.1f} yrs.")
    matched = REQUIRED_SKILLS & set(skills)
    if matched:
        bits.append(f"Matched skills: {', '.join(list(matched)[:4])}.")
    rr = signals.get("recruiter_response_rate")
    if rr is not None and rr < 0.2:
        bits.append(f"Low recruiter response rate ({rr:.0%}).")
    last_active = signals.get("last_active_date")
    inactive_days = days_since_active(last_active)
    if inactive_days > INACTIVITY_CUTOFF:
        bits.append(f"Inactive for {inactive_days} days.")
    return " ".join(bits)


# ─────────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidates", default="../data/candidates.jsonl")
    parser.add_argument("--out",        default="../team_submission.csv")
    parser.add_argument("--top-k",      type=int, default=2000,
                        help="Number of candidates to deep-rank with embeddings")
    args = parser.parse_args()

    # ── PASS 1: Fast heuristic scoring ────────────────────────
    print("Pass 1: fast scoring...", flush=True)
    pool = []
    skipped = 0
    total = 0

    with open(args.candidates, "r", encoding="utf-8") as f:
        for raw_line in f:
            raw_line = raw_line.strip()
            if not raw_line:
                continue
            total += 1

            try:
                raw = json.loads(raw_line)
            except json.JSONDecodeError:
                skipped += 1
                continue

            cid     = raw.get("candidate_id")
            profile = raw.get("profile", {})
            career  = raw.get("career_history", [])
            signals = raw.get("redrob_signals", {})
            certs   = raw.get("certifications", [])

            # Enrich signals with certification count
            if "certification_count" not in signals:
                signals["certification_count"] = len(certs)

            total_yrs = profile.get("years_of_experience") or 0.0
            raw_skills = raw.get("skills", [])
            skill_names = skills_from_list(raw_skills)
            skill_set   = set(skill_names)

            # ── Hard filters ──────────────────────────────────
            if total_yrs < 2.5:           # Too junior
                skipped += 1; continue

            if is_consulting_only(career): # Consulting-only career
                skipped += 1; continue

            # Completely dead profile
            inactive_days = days_since_active(signals.get("last_active_date"))
            rr = signals.get("recruiter_response_rate") or 1.0
            if inactive_days > INACTIVITY_CUTOFF and rr < 0.05:
                skipped += 1; continue

            fs = fast_score(skill_set, total_yrs, signals, career)
            cand_text = build_candidate_text(profile, career, skill_names)

            pool.append({
                "cid":        cid,
                "profile":    profile,
                "career":     career,
                "signals":    signals,
                "skills":     skill_names,
                "skill_set":  skill_set,
                "total_yrs":  total_yrs,
                "fast_score": fs,
                "text":       cand_text,
            })

            if total % 10000 == 0:
                print(f"  processed {total:,} candidates, pool={len(pool):,}", flush=True)

    print(f"Pass 1 done. Total={total:,}, kept={len(pool):,}, skipped={skipped:,}", flush=True)

    # Sort by fast score and take top-k for deep scoring
    pool.sort(key=lambda x: x["fast_score"], reverse=True)
    top_k = pool[:args.top_k]

    # ── PASS 2: Semantic embedding (load model once) ───────────
    print(f"\nPass 2: loading embedding model...", flush=True)
    try:
        from sentence_transformers import SentenceTransformer
        import numpy as np
        model = SentenceTransformer("all-MiniLM-L6-v2")
        print("Model loaded.", flush=True)

        # Embed job description once
        jd_emb = model.encode(JD_TEXT, convert_to_numpy=True, show_progress_bar=False)

        print(f"Embedding {len(top_k)} candidate profiles...", flush=True)
        texts = [c["text"] for c in top_k]
        BATCH = 64
        all_embs = []
        for i in range(0, len(texts), BATCH):
            batch = texts[i:i+BATCH]
            embs  = model.encode(batch, convert_to_numpy=True, show_progress_bar=False)
            all_embs.extend(embs)
            if (i // BATCH) % 5 == 0:
                print(f"  embedded {i+len(batch)}/{len(texts)}", flush=True)

        # Cosine similarity
        jd_norm = jd_emb / (np.linalg.norm(jd_emb) + 1e-10)
        for item, emb in zip(top_k, all_embs):
            e_norm = emb / (np.linalg.norm(emb) + 1e-10)
            sem    = float(np.clip(np.dot(jd_norm, e_norm), 0.0, 1.0))

            # Final score
            fs = (sem                                          * SEMANTIC_WEIGHT +
                  direct_skill_score(item["skill_set"])        * SKILLS_WEIGHT +
                  experience_score(item["total_yrs"])          * EXPERIENCE_WEIGHT +
                  behavioral_score(item["signals"])            * BEHAVIORAL_WEIGHT)
            fs *= title_penalty(item["career"]) * title_chaser(item["career"])
            item["final_score"] = min(fs * 100, 100.0)

    except Exception as e:
        print(f"Warning: embedding failed ({e}). Using fast scores only.", flush=True)
        for item in top_k:
            item["final_score"] = item["fast_score"] * 100

    # ── Sort and write top 100 ─────────────────────────────────
    # Round first so tie-break sort is consistent with what gets written to CSV
    for item in top_k:
        item["final_score"] = round(item.get("final_score", item["fast_score"] * 100), 2)

    top_k.sort(key=lambda x: (-x["final_score"], x["cid"]))

    print(f"\nWriting submission to {args.out}...", flush=True)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["candidate_id", "rank", "score", "reasoning"])
        for rank, item in enumerate(top_k[:100], 1):
            reasoning = generate_reasoning(
                item["profile"], item["career"], item["skills"],
                item["total_yrs"], item["final_score"], item["signals"]
            )
            writer.writerow([item["cid"], rank, item["final_score"], reasoning])

    print(f"Done! Top candidate: {top_k[0]['cid']} score={top_k[0]['final_score']:.2f}%")
    print(f"Submission saved to {args.out}")


if __name__ == "__main__":
    main()
