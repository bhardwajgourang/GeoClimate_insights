import asyncio
import logging
from google import genai
from google.genai import types
from app.config import settings

logger = logging.getLogger(__name__)

API_KEY = settings.GEMINI_API_KEY
MODEL = "gemini-2.0-flash"  # Stable GA release — not a preview, safe long-term

async def generate_climatology_summary(city_name: str, stats: dict) -> str:
    if not API_KEY:
        return "AI Summary unavailable: GEMINI_API_KEY not set."

    prompt = f"""You are a climate expert. Analyze the following 30-year climatology data for {city_name} and write a concise, interesting paragraph (max 3 sentences) summarizing its climate.
Focus on: the general climate type, hottest/coolest months, and rainfall patterns.

Data:
- Annual Avg Temp: {stats.get('avg_temp', 'N/A')}°C
- Total Annual Rain: {stats.get('total_rain', 'N/A')}mm
- Wettest Month: {stats.get('wettest_month', 'N/A')}
- Hottest Month: {stats.get('hottest_month', 'N/A')}

Keep it engaging and suitable for a dashboard."""

    client = genai.Client(api_key=API_KEY)
    max_retries = 3
    base_delay = 5

    for attempt in range(max_retries):
        try:
            response = await client.aio.models.generate_content(
                model=MODEL,
                contents=prompt,
            )
            return response.text
        except Exception as e:
            error_str = str(e)
            if "429" in error_str and attempt < max_retries - 1:
                wait_time = base_delay * (3 ** attempt)
                logger.warning(f"Gemini rate limit. Retrying in {wait_time}s... (attempt {attempt + 1}/{max_retries})")
                await asyncio.sleep(wait_time)
            else:
                logger.error(f"Gemini API error: {e}")
                return "Unable to generate AI summary at this time."
