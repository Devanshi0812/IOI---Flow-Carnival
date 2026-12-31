# 🎡 IOI-Flow Carnival 

A full-stack cashless event wallet, game kiosk, and live analytics dashboard built with **FastAPI**, **SQLite**, and **HTML/CSS/JS** featuring a clean Pastel Bento UI.

## ✨ Key Features
- **NFC / QR Card Simulation:** Instant tap-to-scan wallet activation with a 60-second auto-lock security timer.
- **Interactive Stalls & Win Logic:** Multiple carnival stalls (Coding Challenge, Ring Toss, Pizza Stall) with real-time coin deduction and probability-based bonus wins.
- **Live Analytics Dashboard:** Real-time revenue tracking, total visits, and stall traffic metrics synced with the backend.
- **Admin Panel (`PIN: 1234`):** PIN-protected controls for stall management, resets, and printable/exportable logs.
- **Persistent Storage:** All user wallets, transactions, and visit logs are stored in SQLite (`carnival.db`).

## 🛠️ Tech Stack
- **Backend:** Python, FastAPI, SQLite, Uvicorn
- **Frontend:** HTML5, CSS3 (Pastel Bento Grid), Vanilla JavaScript

## 🚀 Run Locally

### 1. Start the Backend (Port 8000)
```zsh
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000