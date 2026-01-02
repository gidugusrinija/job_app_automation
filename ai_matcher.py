import logging
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

logger = logging.getLogger(__name__)

class AIMatcher:
    def __init__(self, config):
        self.config = config
        self.model_name = 'all-MiniLM-L6-v2' # Lightweight efficient model
        self.model = None
        
    def load_model(self):
        """Lazy load the model to save resources if not needed immediately."""
        if self.model is None:
            logger.info(f"Loading Sentence Transformer model: {self.model_name}...")
            try:
                self.model = SentenceTransformer(self.model_name)
                logger.info("Model loaded successfully.")
            except Exception as e:
                logger.error(f"Failed to load model: {e}")
                raise

    def match_jobs(self, resume_text, job_list):
        """
        Scores jobs based on semantic similarity to the resume.
        """
        if not resume_text:
            logger.warning("Resume text is empty. Cannot match.")
            return job_list

        self.load_model()
        
        # Embed resume
        resume_embedding = self.model.encode([resume_text])
        
        matched_jobs = []
        
        for job in job_list:
            job_desc = job.get('description', '') + " " + job.get('title', '')
            if not job_desc.strip():
                continue
                
            job_embedding = self.model.encode([job_desc])
            
            # Calculate cosine similarity
            score = cosine_similarity(resume_embedding, job_embedding)[0][0]
            
            # Add score to job object
            job['match_score'] = float(score) # Convert numpy float to native float
            matched_jobs.append(job)
            
        # Sort by score descending
        matched_jobs.sort(key=lambda x: x['match_score'], reverse=True)
        return matched_jobs

    # Cover letter generation removed to avoid PII usage.

