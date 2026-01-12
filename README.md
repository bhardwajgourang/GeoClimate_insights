# 🌍 ClimaCast: AI-Powered Climate Intelligence

ClimaCast is a full-stack geospatial application that visualizes 30-year historical climate data and provides AI-generated insights for over 60 Indian cities.

## ✨ Features

- **Interactive Dashboard**:
  - **Geospatial Map**: Leaflet.js map pinpointing station locations.
  - **Climate Charts**: Interactive graphs (Recharts) showing temperature trends and precipitation patterns.
  - **Multi-City Search**: Search and analyze data for 50+ Indian cities (e.g., Delhi, Mumbai, Alwar, Jaipur).

- **🤖 AI Intelligence (Gemini)**:
  - **Auto-Summarization**: Generates natural language summaries of a city's climate profile using Google's Gemini Flash model.
  - **Smart Insights**: Analyzes "hottest months", "wettest months", and annual averages dynamically.

- **Data Pipeline**:
  - **NASA POWER API**: Ingests daily meteorological data from 1985-2015.
  - **Automated Processing**: Scripts to fetch, clean, and compute monthly climatology.
  - **PostgreSQL**: Robust storage for station metadata and climate time-series.

## 🛠️ Tech Stack

- **Frontend**: React, Vite, Tailwind CSS, Recharts, React-Leaflet.
- **Backend**: FastAPI, Python 3.12, AsyncPG, Google Generative AI SDK.
- **Database**: PostgreSQL 15 (Dockerized).
- **Infrastructure**: Docker Compose.

---

## 🚀 Getting Started

### Prerequisites
- Docker & Docker Compose
- Node.js (v18+)
- Python (v3.10+)

### 1. Setup Environment
Create a `.env` file in the `backend/` directory:

```bash
# backend/.env
DATABASE_URL=postgresql://postgres:postgres@db:5432/climacast
GEMINI_API_KEY=your_google_gemini_key_here
```

### 2. Run the Backend & Database
```bash
docker-compose up --build
```
*Backend runs at http://localhost:8000*

### 3. Run the Frontend
```bash
cd frontend
npm install
npm run dev
```
*Frontend runs at http://localhost:3000*

### 4. Ingest Data (First Run Only)
To populate the database with the 60+ cities:

```bash
# Install script dependencies
pip install pandas asyncpg aiohttp requests

# Run the pipeline
python3 scripts/pipeline.py
```

---

## 📂 Project Structure

```
├── backend/             # FastAPI Application
│   ├── app/
│   │   ├── api/         # Endpoints (climatology, stations, summary)
│   │   ├── services/    # Business logic (Gemini AI)
│   │   └── main.py      # Entry point
│
├── frontend/            # React Application
│   ├── src/
│   │   ├── components/  # Dashboard, Map, Charts, Search
│   │   └── App.tsx      # Main Logic
│
├── scripts/             # Data Engineering
│   ├── pipeline.py      # Main ingestion script
│   └── ingest_power.py  # Legacy single-station script
│
└── docker-compose.yml   # Infrastructure orchestration
```

## 🔮 Future Roadmap
- **Chat with Data (RAG)**: Ask questions like "Compare rainfall in Mumbai vs Delhi".
- **Forecasting**: Integrate predictive models for future climate trends.

---
Built with ❤️ by Gaurang
