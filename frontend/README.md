# 🎡 IOI-Flow Carnival Kiosk

A full-stack cashless carnival wallet, game kiosk, and live analytics dashboard built with **FastAPI**, **SQLite**, and **HTML/CSS/JS** (Pastel Bento UI).

## ✨ Features
- NFC/QR card simulation with 60s auto-lock wallet session
- Multiple carnival stalls with probability-based bonus coin wins
- Real-time revenue, stall traffic analytics, and top-5 leaderboard
- PIN-protected Admin Panel (`1234`) for price updates, resets, and CSV export
- Persistent storage with SQLite (`carnival.db`)

## 🛠️ Tech Stack
- **Backend:** Python, FastAPI, SQLite
- **Frontend:** HTML, CSS (Bento Grid), Vanilla JavaScript

## 🚀 Run Locally

### Backend (Port 8000)
```zsh
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000