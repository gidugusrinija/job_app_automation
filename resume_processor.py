import logging
import os
from pathlib import Path

# Attempt to import pdfminer, handle if not installed
try:
    from pdfminer.high_level import extract_text
except ImportError:
    extract_text = None

logger = logging.getLogger(__name__)

class ResumeProcessor:
    def __init__(self, resume_path):
        self.resume_path = Path(resume_path)
        if not self.resume_path.exists():
            raise FileNotFoundError(f"Resume file not found at: {self.resume_path}")

    def extract_text(self):
        """Extracts text from the resume file."""
        if self.resume_path.suffix.lower() == '.pdf':
            return self._extract_from_pdf()
        elif self.resume_path.suffix.lower() in ['.txt', '.md']:
            return self._extract_from_text()
        else:
            logger.warning(f"Unsupported file format: {self.resume_path.suffix}")
            return ""

    def _extract_from_pdf(self):
        if extract_text is None:
            logger.error("pdfminer.six is not installed. Please install it to parse PDFs.")
            return ""
        
        try:
            text = extract_text(self.resume_path)
            # Basic cleanup
            text = text.replace('\n', ' ').strip()
            return text
        except Exception as e:
            logger.error(f"Failed to extract PDF text: {e}")
            return ""

    def _extract_from_text(self):
        try:
            with open(self.resume_path, 'r', encoding='utf-8') as f:
                return f.read().strip()
        except Exception as e:
            logger.error(f"Failed to read text file: {e}")
            return ""

    # TODO: Add method to parse skills, education, etc. using NLP/Regex
