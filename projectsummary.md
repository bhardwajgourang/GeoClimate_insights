# 🌍 ClimaCast: Project Summary

## 🎯 Objective & Aim
The primary objective of **ClimaCast** is to serve as a comprehensive, full-stack geospatial application that visualizes 30-year historical climate data and provides accessible, AI-generated insights for over 60 Indian cities (including Tier 1, Tier 2, and specific locations like Alwar). It aims to make complex meteorological data easy to understand through interactive charts, maps, and natural language summaries.

## 🛠️ Tech Stack
- **Frontend**: React, Vite, Tailwind CSS, Recharts (for data visualization), React-Leaflet (for geospatial mapping).
- **Backend**: FastAPI, Python 3.12, AsyncPG (for async database operations), Google Generative AI SDK (Gemini Flash).
- **Database**: PostgreSQL 15 (Dockerized).
- **Data Engineering / Scripts**: Python (Pandas, asyncio, aiohttp, requests).
- **Infrastructure**: Docker & Docker Compose for orchestration.

## 🧠 Algorithms & Core Logic Used
1. **Data Aggregation & Statistical Climatology**: 
   - Time-series aggregation using **Pandas**. Daily weather records (Temperature: `T2M`, Precipitation: `PRECTOTCORR`) from 1985 to 2015 are grouped by month.
   - The script calculates the 30-year **mean** for each month to produce standard climatic normals (monthly climatology).
2. **Asynchronous Batch Processing**: 
   - Uses `asyncio` and `aiohttp` alongside `asyncpg` to concurrently fetch raw data from the NASA POWER API and bulk-insert the processed results into PostgreSQL. Semaphore logic limits concurrency to respect NASA rate limits.
3. **AI Generation with Exponential Backoff**:
   - Uses the **Gemini Flash** LLM to generate natural language summaries based on the statistical normals (Annual Avg Temp, Total Rain, Wettest/Hottest Months).
   - Implements a retry mechanism with **exponential backoff** to handle HTTP 429 Too Many Requests errors from the Gemini API.


## 🏛️ Architecture

The application follows a standard modular architecture with defined frontend, backend, and data layers:

![Architecture Diagram](/Users/gaurang_/Desktop/climate/assets/climacast_architecture.png)

This architecture is broken down into four distinct layers that communicate with one another:

1. **Frontend Layer (React Application):** 
   - Built on Vite with React, styled using Tailwind CSS, and uses Recharts/Leaflet for visuals.
   - This is what the user interacts with in their browser. 
   - It sends requests to the backend (via REST API) for climate stats and AI summaries.

2. **Backend Server (FastAPI Service):** 
   - A high-performance Python backend server using FastAPI.
   - It acts as the "middleman". When the React frontend asks for data, the backend queries the database. When the frontend asks for an AI summary, the backend contacts Google Gemini.

3. **Data Layer (PostgreSQL):** 
   - A relational database running inside a Docker Container.
   - It stores the thousands of rows of historical 30-year climate data (already processed by the ingestion pipeline script) so the backend can fetch it instantly.

4. **External Services (NASA & Gemini APIs):**
   - **NASA POWER API:** Provides the raw historical meteorological data that the data ingestion pipeline scripts grab.
   - **Google Gemini Flash:** A third-party AI LLM. The backend sends the climate normals to this AI, and the AI responds with a human-readable summary that is sent all the way back up to the frontend UI.


1. **Data Ingestion Pipeline (`scripts/pipeline.py`)**: 
   - **Extract**: Fetches daily JSON point data from the NASA POWER API.
   - **Transform**: Cleans the data (handling missing `-999` values) and computes the 30-year monthly averages using Pandas.
   - **Load**: Inserts stations and standard climatic normals into the PostgreSQL database.
2. **Backend Services (`backend/app`)**:
   - The FastAPI backend reads from the database and exposes REST endpoints (e.g., `/climatology/{station_id}`).
   - The `/summary` endpoint dynamically builds a prompt with the climate stats and queries the Gemini AI for a concise, 3-sentence insight paragraph.
3. **Frontend Application (`frontend/src`)**:
   - The React app fetches data from the API on mount or station change.
   - It restructures columnar API payloads into row-based formats for Recharts.
   - Renders the interactive components (Line/Bar charts, Sidebar Map, Data Cards, and the AI Insight box) inside an intuitive Layout.

## ✨ Main Features
- **Interactive Geospatial Dashboard**: View a Leaflet map pinpointing the selected city.
- **Dynamic Climate Charts**: Interactive Recharts graphs showing average temperature and precipitation trends throughout the year.
- **Multi-City Database**: Pre-loaded analysis for 50+ major Indian cities, easily searchable via a dropdown.
- **AI-Powered "Smart Insights"**: Automated, easy-to-read natural language explanations of a city's general climate type, hottest/coolest periods, and monsoon patterns via Google Gemini.

## 🚀 Future Improvements (Roadmap)
- **Chat with Data (RAG)**: Implement Retrieval-Augmented Generation to allow users to ask dynamic conversational questions like "Compare the rainfall in Mumbai vs. Delhi".
- **Forecasting / Predictive Modeling**: Integrate time-series forecasting models (like ARIMA or Prophet) to predict future climate trends, going beyond historical normals.
