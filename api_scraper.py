# api_scraper.py
import os
import httpx
import logging
import time # <-- IMPORT TIME
from tenacity import retry, stop_after_attempt, wait_exponential
from pydantic import ValidationError
from models.lso_models import LawyerProfile

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class ApiScraper:
    """
    Scrapes lawyer data from the Law Society of Ontario's public search API.
    This version ONLY uses the JSON API and does not visit the detail pages.
    """
    def __init__(self):
        self.api_url = os.getenv("LSO_API_URL")
        self.api_key = os.getenv("LSO_API_KEY")
        if not self.api_url or not self.api_key:
            raise ValueError("API URL and Key must be set in the .env file.")

        self.api_headers = {
            "Content-Type": "application/json",
            "api-key": self.api_key,
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
        }

    @retry(wait=wait_exponential(multiplier=1, min=2, max=30), stop=stop_after_attempt(3), reraise=True)
    def _make_api_request(self, payload: dict) -> dict:
        """Makes a POST request to the API with retries."""
        with httpx.Client(headers=self.api_headers, timeout=30.0) as client:
            response = client.post(self.api_url, json=payload)
            response.raise_for_status()
            return response.json()

    def get_profiles_by_city(self, city: str) -> list[dict]:
        """
        Scrapes all basic profiles for a given city and returns them as a list of dictionaries.
        """
        logging.info(f"Starting API scrape for city: {city}")
        initial_payload = {"search": "*", "filter": f"membercitynormalized/any(m: m eq '{city}')", "count": True, "top": 1, "skip": 0}
        initial_data = self._make_api_request(initial_payload)
        total_count = initial_data.get("@odata.count", 0)

        if total_count == 0:
            logging.warning(f"No records found for city: {city}")
            return []
            
        logging.info(f"Found {total_count} total records for {city}. Starting paginated fetch.")
        
        all_records = []
        skip = 0
        top = 500
        
        while skip < total_count:
            payload = {"search": "*", "filter": f"membercitynormalized/any(m: m eq '{city}')", "orderby": "memberlastname, memberfirstname", "skip": skip, "top": top, "count": True}
            data = self._make_api_request(payload)
            records = data.get("value", [])
            if not records:
                break
            
            for record in records:
                try:
                    profile = LawyerProfile.model_validate(record)
                    all_records.append(profile.model_dump())
                except ValidationError as e:
                    logging.warning(f"Skipping record due to validation error: {e}")

            skip += len(records)
            logging.info(f"Fetched {len(all_records)}/{total_count} profiles...")
            
            # --- ADDED DELAY FOR SAFETY ---
            time.sleep(0.5)

        logging.info(f"Finished fetching basic profiles for {city}.")
        return all_records