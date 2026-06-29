"""
EmailFinderTool - Find professional email addresses using Hunter.io.
Falls back to pattern generation when API key is not configured.
"""
import httpx
import logging
import re

logger = logging.getLogger(__name__)


class EmailFinderTool:
    """Find professional email addresses using Hunter.io."""
    name = "email_finder"
    description = "Find professional email addresses for contacts at a company"

    async def execute(self, domain: str, first_name: str, last_name: str) -> dict:
        """Find email address for a person at a company domain."""
        from app.config import HUNTER_API_KEY

        if not HUNTER_API_KEY:
            logger.warning("HUNTER_API_KEY not set, generating email patterns")
            return self._generate_patterns(domain, first_name, last_name)

        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.get(
                    "https://api.hunter.io/v2/email-finder",
                    params={
                        "domain": domain,
                        "first_name": first_name,
                        "last_name": last_name,
                        "api_key": HUNTER_API_KEY
                    }
                )
                response.raise_for_status()
                data = response.json()

                email_data = data.get("data", {})
                return {
                    "email": email_data.get("email", ""),
                    "confidence": email_data.get("confidence", 0),
                    "type": email_data.get("type", "unknown"),
                    "source": "hunter.io"
                }
        except Exception as e:
            logger.error(
                f"Email finder failed for {first_name} {last_name} "
                f"at {domain}: {e}"
            )
            return self._generate_patterns(domain, first_name, last_name)

    def _generate_patterns(
        self, domain: str, first_name: str, last_name: str
    ) -> dict:
        """Generate plausible email patterns when API is unavailable."""
        first = re.sub(r'[^a-z]', '', first_name.lower().strip())
        last = re.sub(r'[^a-z]', '', last_name.lower().strip())

        patterns = [
            f"{first}@{domain}",
            f"{first}.{last}@{domain}",
        ]
        if first and last:
            patterns.append(f"{first[0]}{last}@{domain}")
            patterns.append(f"{first}{last[0]}@{domain}")
        patterns.append(f"{first}_{last}@{domain}")

        # Filter out any None or empty values
        patterns = [p for p in patterns if p]

        return {
            "email": patterns[1] if len(patterns) > 1 else patterns[0],
            "confidence": 65,
            "type": "pattern_generated",
            "source": "pattern_generator",
            "alternative_patterns": patterns
        }
