from __future__ import annotations

from datetime import datetime, timezone
from typing import Dict
from urllib.parse import urlparse, urlunparse

import requests
from bs4 import BeautifulSoup


class LeadEnrichmentService:

    def enrich(self, lead: dict[str, str]) -> dict[str, str]:

        enriched = dict(lead)

        enriched["lead_score"] = self._score_lead(lead)
        enriched["enriched_at"] = datetime.now(timezone.utc).isoformat()
        enriched["source"] = lead.get("source", "web-form")

        website = (
            lead.get("website")
            or lead.get("company_website")
            or lead.get("website_url")
        )

        if website:
            company_info = self.enrich_company(website)
            # keep user industry if entered
            if lead.get("industry"):
                company_info["industry"] = lead["industry"]

            enriched.update(company_info)

            return enriched


    def enrich_company(self, website: str) -> Dict[str, str]:

        defaults = {
            "company_title": "Unknown Company",
            "meta_description": "No description available",
            "industry": "Technology",
            "website_url": website,
        }

        try:

            parsed = urlparse(website)

            if not parsed.scheme:
                website = urlunparse(
                    parsed._replace(scheme="https")
                )

            response = requests.get(
                website,
                timeout=10,
                headers={
                    "User-Agent": "Mozilla/5.0"
                }
            )

            if response.status_code != 200:
                return defaults

            soup = BeautifulSoup(
                response.text,
                "html.parser"
            )

            title_tag = soup.find("title")

            title = (
                title_tag.get_text(strip=True)
                if title_tag
                else "Unknown Company"
            )

            description = ""

            meta = (
                soup.find(
                    "meta",
                    attrs={"name":"description"}
                )
                or
                soup.find(
                    "meta",
                    attrs={"property":"og:description"}
                )
            )

            if meta:
                description = meta.get(
                    "content",
                    ""
                )

            text = (
                title + " " + description
            ).lower()

            industry = "Technology"

            if any(
                word in text
                for word in
                ["car","vehicle","electric"]
            ):
                industry = "Automotive"

            elif any(
                word in text
                for word in
                ["finance","bank","payment"]
            ):
                industry = "Finance"

            elif any(
                word in text
                for word in
                ["software","cloud","saas"]
            ):
                industry = "Software"

            elif any(
                word in text
                for word in
                ["health","medical"]
            ):
                industry = "Healthcare"

            elif any(
                word in text
                for word in
                ["retail","shopping"]
            ):
                industry = "Retail"

            return {
                "company_title": title,
                "meta_description": description,
                "industry": industry,
                "website_url": website,
            }

        except Exception:
            return defaults


    def _score_lead(self, lead: dict[str, str]) -> str:

        score = 50

        if lead.get("company"):
            score += 20

        if lead.get("website"):
            score += 15

        if lead.get("industry"):
            score += 10

        return str(min(score,100))