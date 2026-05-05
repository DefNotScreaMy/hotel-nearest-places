# 🏨 Hotel Nearest Places to Visit

A **Flask REST API** that takes a hotel name, finds its geographic coordinates using an LLM (Groq / Llama3), and returns the 10 nearest points of interest with distances, travel routes (OpenRouteService), and weather info (OpenWeatherMap).

---

## 🚀 Features

- 🤖 **LLM-powered geocoding** — Groq (Llama3-8b) extracts hotel coordinates and nearby POIs from natural language
- 🗺️ **Route calculation** — OpenRouteService API for road distances and directions
- ⛅ **Weather info** — OpenWeatherMap current conditions for each POI
- 📍 **Overpass / OpenStreetMap** integration for POI enrichment
- 🌐 CORS-enabled Flask REST API

---

## 🛠️ Tech Stack

`Python` · `Flask` · `Groq API (Llama3)` · `OpenRouteService` · `OpenWeatherMap` · `Overpy (OpenStreetMap)` · `Geopy`

---

## ⚙️ Setup

```bash
git clone https://github.com/benromdhaneaziz/hotel-nearest-places.git
cd hotel-nearest-places
python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env   # fill in your API keys
python app.py
```

---

## 🔑 Environment Variables

| Variable | Description |
|----------|-------------|
| `GROQ_API_KEY` | [Groq Console](https://console.groq.com/) |
| `ORS_API_KEY` | [OpenRouteService](https://openrouteservice.org/) |
| `OWM_API_KEY` | [OpenWeatherMap](https://openweathermap.org/api) |

---

## 👤 Author

**Mohamed Aziz Ben Romdhane** — [GitHub](https://github.com/benromdhaneaziz) · [LinkedIn](https://www.linkedin.com/in/mohamed-aziz-ben-romdhane-986110408/)
