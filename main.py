import yaml
import logging
import csv
from pathlib import Path
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def load_config(config_path="config.yaml"):
    """Loads configuration from a YAML file."""
    path = Path(__file__).parent / config_path
    if not path.exists():
        logger.error(f"Config file not found: {path}")
        raise FileNotFoundError(f"Config file not found: {path}")
    
    with open(path, 'r') as f:
        try:
            config = yaml.safe_load(f)
            logger.info("Configuration loaded successfully.")
            return config
        except yaml.YAMLError as exc:
            logger.error(f"Error parsing config file: {exc}")
            raise

def save_matches_to_csv(matches, filename="matched_jobs.csv"):
    """Saves the matched jobs to a CSV file."""
    if not matches:
        logger.info("No matches to save.")
        return

    keys = matches[0].keys()
    try:
        with open(filename, 'w', newline='', encoding='utf-8') as output_file:
            dict_writer = csv.DictWriter(output_file, fieldnames=keys)
            dict_writer.writeheader()
            dict_writer.writerows(matches)
        logger.info(f"Results saved to {filename}")
    except Exception as e:
        logger.error(f"Failed to save results to CSV: {e}")

def main():
    logger.info("Starting Job Discovery Engine...")
    
    try:
        config = load_config()
        
        # 1. Load Profile Summary
        profile_summary = config.get('profile_summary', '')
        
        # Append structured info to the summary string for the AI matcher
        if 'years_of_experience' in config:
            profile_summary += f"\nYears of Experience: {config['years_of_experience']}"
        if 'skills' in config and config['skills']:
            profile_summary += f"\nSkills: {', '.join(config['skills'])}"

        if not profile_summary:
            logger.warning("No 'profile_summary' found. Matching might be poor.")
        else:
            logger.info("Loaded profile summary from config.")
            logger.debug(f"Combined Profile Text: {profile_summary}")

        # 2. Search for Jobs
        from job_search_engine import JobSearchEngine
        search_engine = JobSearchEngine(config)
        jobs = search_engine.search_jobs()
        logger.info(f"Found {len(jobs)} potential jobs.")
        
        # 3. Match Jobs with AI
        from ai_matcher import AIMatcher
        matcher = AIMatcher(config)
        # Using profile_summary as the text to match against
        matched_jobs = matcher.match_jobs(profile_summary, jobs)
        
        logger.info("Top matched jobs:")
        for job in matched_jobs[:5]:
            logger.info(f"- {job['title']} at {job['company']} (Score: {job.get('match_score', 0):.2f})")
            
        # 4. Save Results
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_filename = f"matched_jobs_{timestamp}.csv"
        save_matches_to_csv(matched_jobs, output_filename)
        
    except Exception as e:
        logger.critical(f"Job Discovery failed: {e}", exc_info=True)

if __name__ == "__main__":
    main()
