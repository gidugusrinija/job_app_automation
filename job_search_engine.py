import logging
import time
import random
import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

class JobSearchEngine:
    def __init__(self, config):
        self.config = config
        self.results = []

    def search_jobs(self):
        """
        Orchestrates the job search using SerpApi (Google Jobs).
        """
        keywords = self.config['search']['keywords']
        locations = self.config['job_preferences']['locations']
        api_key = self.config['search'].get('api_key')

        if not api_key or api_key == "YOUR_SERPAPI_KEY_HERE":
            logger.warning("No valid SerpApi key found. Using mock data.")
            return self._search_mock(keywords, locations)

        if not keywords:
            logger.warning("No keywords found in config.")
            return self.results

        # Construct fully consolidated query: (kw1 OR kw2) jobs (loc1 OR loc2)
        joined_keywords = " OR ".join(f'"{kw}"' for kw in keywords)
        
        # Join locations with OR if there are multiple, else use the single one
        if locations:
            joined_locations = " OR ".join(f'"{loc}"' for loc in locations)
            location_part = f"({joined_locations})"
        else:
            location_part = ""

        # Base query
        final_query = f"({joined_keywords}) jobs {location_part}"
        
        # Add site filtering from config

        
        # Add date filtering
        posted_within = self.config['search'].get('posted_within', 'week')
        chips_map = {
            'today': 'date_posted:today',
            '3days': 'date_posted:3days',
            'week': 'date_posted:week',
            'month': 'date_posted:month'
        }
        chips = chips_map.get(posted_within, 'date_posted:week')

        # Add site filtering if requested
        sites = self.config['search'].get('sites', [])
        site_query_part = ""
        # Check if user wants specific sites (and not just default generic list)
        if sites and 'linkedin' in [s.lower() for s in sites]:
             site_query_part = " site:linkedin.com"
        
        # Primary Search
        primary_query = final_query + site_query_part
        logger.info(f"Executing Primary API Call for: {primary_query} (Filter: {posted_within})")
        
        try:
            self._search_serpapi_direct(primary_query, api_key, chips)
            
            # Fallback Retry Strategy
            if not self.results and site_query_part:
                logger.warning("Primary search returned 0 results. Retrying without site filter...")
                logger.info(f"Executing Fallback API Call for: {final_query} (Filter: {posted_within})")
                self._search_serpapi_direct(final_query, api_key, chips)
                
        except Exception as e:
            logger.error(f"Failed to execute search: {e}")
        
        return self.results

    def _search_serpapi_direct(self, query, api_key, chips=None):
        """
        Fetches jobs from Google Jobs via SerpApi using a direct query string.
        """
        logger.info(f"Sending query to SerpApi...")
        
        params = {
            "engine": "google_jobs",
            "q": query,
            "api_key": api_key,
            "hl": "en",
        }
        
        if chips:
            params['chips'] = chips
        
        try:
            response = requests.get("https://serpapi.com/search", params=params)
            response.raise_for_status()
            data = response.json()
            
            jobs = data.get("jobs_results", [])
            for job in jobs:
                # Extract the best possible direct link
                link = job.get('share_link') # Default fallback
                
                # Check for direct application links
                if job.get('apply_options'):
                    # Prioritize the first direct application link
                    link = job['apply_options'][0].get('link')
                elif job.get('related_links'):
                    link = job['related_links'][0].get('link')

                mapped_job = {
                    'title': job.get('title'),
                    'company': job.get('company_name'),
                    'location': job.get('location'),
                    'description': job.get('description'),
                    'url': link,
                    'source': 'google_jobs'
                }
                self.results.append(mapped_job)
                
            logger.info(f"Found {len(jobs)} jobs via API.")
            
        except Exception as e:
            logger.error(f"SerpApi request failed: {e}")

    def _search_mock(self, keywords, locations):
        """
        Fallback mock search if no API key is provided.
        """
        logger.info("Using Mock Search...")
        # Simulating finding a job for demonstration
        fake_job = {
            'title': 'Python Developer (Mock)',
            'company': 'Tech Corp',
            'location': 'Remote',
            'url': 'https://www.indeed.com/viewjob?jk=123456',
            'description': 'We are looking for a Python developer with AI experience...',
            'source': 'mock'
        }
        self.results.append(fake_job)
        return self.results
