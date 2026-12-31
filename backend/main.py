import random
from datetime import datetime
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from database import get_conn, init_db

ADMIN_PIN = "1234"

app = FastAPI(title="IOI-Flow Carnival API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    init_db()


class RegisterRequest(BaseModel):
    uid: str
    name: str
    balance: int = Field(ge=0, default=100)


class TopUpRequest(BaseModel):
    uid: str
    amount: int = Field(gt=0)


class PurchaseRequest(BaseModel):
    uid: str
    stall_id: str


class AdminPricesRequest(BaseModel):
    pin: str
    prices: dict[str, int]


class AdminPinRequest(BaseModel):
    pin: str


def now_time() -> str:
    return datetime.now().strftime("%I:%M:%S %p")


def fetch_state():
    conn = get_conn()
    users = {
        row["uid"]: {"name": row["name"], "balance": row["balance"]}
        for row in conn.execute("SELECT uid, name, balance FROM users").fetchall()
    }
    stalls = [
        {
            "id": row["id"],
            "name": row["name"],
            "icon": row["icon"],
            "cost": row["cost"],
            "winChance": row["win_chance"],
            "prize": row["prize"],
            "traffic": row["traffic"],
        }
        for row in conn.execute("SELECT * FROM stalls").fetchall()
    ]
    history = [
        {
            "time": row["time"],
            "uid": row["uid"],
            "user": row["user_name"],
            "label": row["label"],
            "amountText": row["amount_text"],
            "cssClass": row["css_class"],
            "balanceAfter": row["balance_after"],
        }
        for row in conn.execute("SELECT * FROM history ORDER BY id DESC LIMIT 50").fetchall()
    ]
    meta = dict(conn.execute("SELECT key, value FROM meta").fetchall())
    conn.close()
    return {
        "usersDB": users,
        "stalls": stalls,
        "history": history,
        "totalRevenue": meta.get("total_revenue", 0),
        "totalVisits": meta.get("total_visits", 0),
    }


@app.get("/api/state")
def get_state():
    return fetch_state()


@app.post("/api/users/register")
def register_user(req: RegisterRequest):
    uid = req.uid.strip().upper()
    name = req.name.strip()
    if not uid or not name:
        raise HTTPException(status_code=400, detail="UID and Name are required.")

    conn = get_conn()
    existing = conn.execute("SELECT uid FROM users WHERE uid = ?", (uid,)).fetchone()
    if existing:
        conn.close()
        raise HTTPException(status_code=409, detail="This UID is already registered.")

    conn.execute("INSERT INTO users (uid, name, balance) VALUES (?, ?, ?)", (uid, name, req.balance))
    conn.execute(
        "INSERT INTO history (time, uid, user_name, label, amount_text, css_class, balance_after) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (now_time(), uid, name, "New Card Registered", f"+{req.balance}", "tag-credit", req.balance),
    )
    conn.commit()
    conn.close()
    return {"message": f"Registered {name} ({uid})", "state": fetch_state()}


@app.post("/api/wallet/topup")
def top_up(req: TopUpRequest):
    uid = req.uid.strip().upper()
    conn = get_conn()
    user = conn.execute("SELECT name, balance FROM users WHERE uid = ?", (uid,)).fetchone()
    if not user:
        conn.close()
        raise HTTPException(status_code=404, detail="User UID not found.")

    new_balance = user["balance"] + req.amount
    conn.execute("UPDATE users SET balance = ? WHERE uid = ?", (new_balance, uid))
    conn.execute(
        "INSERT INTO history (time, uid, user_name, label, amount_text, css_class, balance_after) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (now_time(), uid, user["name"], "Wallet Top-Up", f"+{req.amount}", "tag-credit", new_balance),
    )
    conn.commit()
    conn.close()
    return {"message": f"Added {req.amount} coins to {user['name']}'s wallet!", "state": fetch_state()}


@app.post("/api/purchase")
def purchase(req: PurchaseRequest):
    uid = req.uid.strip().upper()
    conn = get_conn()
    user = conn.execute("SELECT name, balance FROM users WHERE uid = ?", (uid,)).fetchone()
    stall = conn.execute("SELECT * FROM stalls WHERE id = ?", (req.stall_id,)).fetchone()

    if not user:
        conn.close()
        raise HTTPException(status_code=404, detail="User UID not found.")
    if not stall:
        conn.close()
        raise HTTPException(status_code=404, detail="Stall not found.")
    if user["balance"] < stall["cost"]:
        conn.close()
        raise HTTPException(status_code=400, detail="Insufficient Coins! Please top-up your wallet.")

    new_balance = user["balance"] - stall["cost"]
    conn.execute("UPDATE users SET balance = ? WHERE uid = ?", (new_balance, uid))
    conn.execute("UPDATE stalls SET traffic = traffic + 10 WHERE id = ?", (stall["id"],))
    conn.execute("UPDATE meta SET value = value + ? WHERE key = 'total_revenue'", (stall["cost"],))
    conn.execute("UPDATE meta SET value = value + 1 WHERE key = 'total_visits'")
    conn.execute(
        "INSERT INTO history (time, uid, user_name, label, amount_text, css_class, balance_after) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (now_time(), uid, user["name"], f"{stall['icon']} {stall['name']}", f"-{stall['cost']}", "tag-debit", new_balance),
    )

    won = False
    prize = 0
    if stall["win_chance"] > 0 and random.random() < stall["win_chance"]:
        won = True
        prize = stall["prize"]
        new_balance += prize
        conn.execute("UPDATE users SET balance = ? WHERE uid = ?", (new_balance, uid))
        conn.execute(
            "INSERT INTO history (time, uid, user_name, label, amount_text, css_class, balance_after) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (now_time(), uid, user["name"], f"🎉 Prize: {stall['name']}", f"+{prize}", "tag-win", new_balance),
        )

    conn.commit()
    conn.close()
    return {
        "won": won,
        "prize": prize,
        "stallName": stall["name"],
        "state": fetch_state(),
    }


@app.post("/api/admin/verify")
def verify_pin(req: AdminPinRequest):
    if req.pin != ADMIN_PIN:
        raise HTTPException(status_code=401, detail="Incorrect Admin PIN.")
    return {"ok": True}


@app.post("/api/admin/prices")
def update_prices(req: AdminPricesRequest):
    if req.pin != ADMIN_PIN:
        raise HTTPException(status_code=401, detail="Unauthorized.")

    conn = get_conn()
    for stall_id, new_cost in req.prices.items():
        if new_cost > 0:
            conn.execute("UPDATE stalls SET cost = ? WHERE id = ?", (new_cost, stall_id))
    conn.commit()
    conn.close()
    return {"message": "Stall prices updated!", "state": fetch_state()}


@app.post("/api/admin/reset-analytics")
def reset_analytics(req: AdminPinRequest):
    if req.pin != ADMIN_PIN:
        raise HTTPException(status_code=401, detail="Unauthorized.")
    conn = get_conn()
    conn.execute("UPDATE stalls SET traffic = 0")
    conn.execute("UPDATE meta SET value = 0 WHERE key IN ('total_revenue', 'total_visits')")
    conn.commit()
    conn.close()
    return {"message": "Analytics reset to zero.", "state": fetch_state()}


@app.post("/api/admin/clear-history")
def clear_history(req: AdminPinRequest):
    if req.pin != ADMIN_PIN:
        raise HTTPException(status_code=401, detail="Unauthorized.")
    conn = get_conn()
    conn.execute("DELETE FROM history")
    conn.commit()
    conn.close()
    return {"message": "Transaction history cleared.", "state": fetch_state()}


@app.post("/api/admin/factory-reset")
def factory_reset(req: AdminPinRequest):
    if req.pin != ADMIN_PIN:
        raise HTTPException(status_code=401, detail="Unauthorized.")
    conn = get_conn()
    conn.execute("DELETE FROM users")
    conn.execute("DELETE FROM stalls")
    conn.execute("DELETE FROM history")
    conn.execute("DELETE FROM meta")
    conn.commit()
    conn.close()
    init_db()
    return {"message": "All data reset to factory defaults.", "state": fetch_state()}