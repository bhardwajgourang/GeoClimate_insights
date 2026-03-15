import google.generativeai as genai
import os
import logging

logger = logging.getLogger(__name__)

from app.config import settings

# Configure API Key
API_KEY = settings.GEMINI_API_KEY

if not API_KEY:
    logger.warning("GEMINI_API_KEY is not set. AI features will be disabled or mock answers.")
else:
    genai.configure(api_key=API_KEY)

async def generate_climatology_summary(city_name: str, stats: dict) -> str:
    """
    Generates a natural language summary of the climatology data using Gemini.
    """
    if not API_KEY:
        return f"AI Summary unavailable: GEMINI_API_KEY not set. (Mock: {city_name} is a great place!)"

    model = genai.GenerativeModel('gemini-flash-latest')
    
    # Construct a prompt with the data
    prompt = f"""
    You are a climate expert. Analyze the following 30-year climatology data for {city_name} and write a concise, interesting paragraph (max 3 sentences) summarizing its climate.
    Focus on:
    1. The general climate type.
    2. When the hottest/coolest months are.
    3. Rainfall patterns (monsoon timing, dry spells).
    
    Data:
    - Annual Avg Temp: {stats.get('avg_temp', 'N/A')}°C
    - Total Annual Rain: {stats.get('total_rain', 'N/A')}mm
    - Wettest Month: {stats.get('wettest_month', 'N/A')}
    - Hottest Month: {stats.get('hottest_month', 'N/A')}
    
    Keep it engaging and suitable for a dashboard.
    """

    import asyncio
    
    max_retries = 3
    base_delay = 5  # increased start delay

    for attempt in range(max_retries):
        try:
            response = await model.generate_content_async(prompt)
            return response.text
        except Exception as e:
            error_str = str(e)
            if "429" in error_str and attempt < max_retries - 1:
                wait_time = base_delay * (3 ** attempt) # 5, 15, 45 seconds
                logger.warning(f"Gemini Rate Limit (429). Retrying in {wait_time}s... (Attempt {attempt + 1}/{max_retries})")
                await asyncio.sleep(wait_time)
            else:
                logger.error(f"Gemini API Error: {e}")
                return "Unable to generate AI summary at this time (Quota Exceeded or Error)."
