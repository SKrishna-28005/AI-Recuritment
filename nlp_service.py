"""NLP service for text processing and job understanding."""
import re
from typing import List, Dict, Tuple
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords

try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')
    
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

class NLPService:
    """Natural Language Processing service for job and candidate analysis."""
    
    # Job keywords categorization
    SENIORITY_KEYWORDS = {
        'entry': ['entry-level', 'junior', 'fresh', 'graduate', 'trainee', 'internship'],
        'mid': ['mid-level', 'intermediate', 'experienced', 'professional'],
        'senior': ['senior', 'lead', 'principal', 'expert', 'architect', 'staff'],
        'executive': ['director', 'manager', 'chief', 'vp', 'c-level']
    }
    
    SKILL_KEYWORDS = {
        'programming': ['python', 'java', 'javascript', 'c++', 'c#', 'go', 'rust', 'kotlin', 'typescript', 'php', 'ruby'],
        'data': ['sql', 'nosql', 'mongodb', 'postgresql', 'mysql', 'elasticsearch', 'redis'],
        'web': ['react', 'angular', 'vue', 'nodejs', 'express', 'django', 'flask', 'fastapi', 'spring', 'asp.net'],
        'ml_ai': ['machine learning', 'deep learning', 'nlp', 'computer vision', 'tensorflow', 'pytorch', 'scikit-learn', 'keras'],
        'cloud': ['aws', 'azure', 'gcp', 'kubernetes', 'docker', 'cloud computing'],
        'devops': ['ci/cd', 'jenkins', 'gitlab', 'github actions', 'terraform', 'ansible'],
    }
    
    def extract_entities(self, text: str) -> Dict[str, List[str]]:
        """Extract important entities from text."""
        text_lower = text.lower()
        entities = {}
        
        # Extract skills
        skills = set()
        for category, keywords in self.SKILL_KEYWORDS.items():
            for keyword in keywords:
                if keyword in text_lower:
                    skills.add(keyword)
        entities['skills'] = list(skills)
        
        # Extract seniority level
        entities['seniority'] = 'Mid-level'
        for level, keywords in self.SENIORITY_KEYWORDS.items():
            for keyword in keywords:
                if keyword in text_lower:
                    entities['seniority'] = level.capitalize()
                    break
        
        return entities
    
    def extract_requirements(self, text: str) -> Dict[str, List[str]]:
        """Extract job requirements from description."""
        requirements = {
            'must_have': [],
            'nice_to_have': [],
            'languages': [],
            'certifications': []
        }
        
        sentences = sent_tokenize(text)
        text_lower = text.lower()
        
        for sentence in sentences:
            if any(word in sentence.lower() for word in ['must have', 'required', 'mandatory']):
                requirements['must_have'].append(sentence.strip())
            elif any(word in sentence.lower() for word in ['nice to have', 'preferred', 'optional']):
                requirements['nice_to_have'].append(sentence.strip())
            elif any(word in sentence.lower() for word in ['certificate', 'certification']):
                requirements['certifications'].append(sentence.strip())
        
        # Extract programming languages
        for skill in self.SKILL_KEYWORDS['programming']:
            if skill in text_lower:
                requirements['languages'].append(skill.title())
        
        return requirements
    
    def analyze_job_description(self, description: str) -> Dict:
        """Comprehensive job description analysis."""
        analysis = {
            'entities': self.extract_entities(description),
            'requirements': self.extract_requirements(description),
            'key_points': self._extract_key_sentences(description),
            'word_count': len(description.split()),
            'complexity_score': self._calculate_complexity(description)
        }
        return analysis
    
    def _extract_key_sentences(self, text: str, num_sentences: int = 5) -> List[str]:
        """Extract key sentences from text."""
        sentences = sent_tokenize(text)
        # Simple heuristic: sentences with more keywords are key sentences
        scored_sentences = []
        
        for sent in sentences:
            score = 0
            words = word_tokenize(sent.lower())
            for skill_list in self.SKILL_KEYWORDS.values():
                score += sum(1 for word in words if word in skill_list)
            scored_sentences.append((sent.strip(), score))
        
        # Sort by score and return top sentences
        scored_sentences.sort(key=lambda x: x[1], reverse=True)
        return [sent for sent, _ in scored_sentences[:num_sentences]]
    
    def _calculate_complexity(self, text: str) -> float:
        """Calculate job complexity score (0.0 to 1.0)."""
        # Simple metrics
        word_count = len(text.split())
        unique_words = len(set(text.lower().split()))
        
        # Count technical terms
        tech_count = 0
        for skill_list in self.SKILL_KEYWORDS.values():
            tech_count += sum(1 for skill in skill_list if skill in text.lower())
        
        # Calculate complexity
        complexity = min(1.0, (unique_words / max(word_count, 1)) * 0.5 + (tech_count / 20) * 0.5)
        return float(complexity)

# Global instance
nlp_service = NLPService()
