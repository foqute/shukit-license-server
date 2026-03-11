import sqlite3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

DB_PATH = "shukit_license.db"
MAX_DEVICES = 2

class ActivateRequest(BaseModel):
    serial: str
    device_id: str

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.get("/")
def root():
    return {"ok": True, "service": "ShuKit License Server"}

@app.post("/activate")
def activate(req: ActivateRequest):
    conn = db()
    cur = conn.cursor()

    # 1. 시리얼 존재 확인
    cur.execute("SELECT serial FROM licenses WHERE serial = ?", (req.serial,))
    row = cur.fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=400, detail="Invalid serial")

    # 2. 이미 등록된 장치인지 확인
    cur.execute(
        "SELECT id FROM activations WHERE serial = ? AND device_id = ?",
        (req.serial, req.device_id)
    )
    already = cur.fetchone()
    if already:
        conn.close()
        return {
            "ok": True,
            "message": "Already activated on this device",
            "serial": req.serial,
            "device_id": req.device_id
        }

    # 3. 현재 활성화 장치 수 확인
    cur.execute(
        "SELECT COUNT(*) as cnt FROM activations WHERE serial = ?",
        (req.serial,)
    )
    cnt = cur.fetchone()["cnt"]

    if cnt >= MAX_DEVICES:
        conn.close()
        raise HTTPException(status_code=403, detail="Activation limit exceeded")

    # 4. 새 장치 등록
    cur.execute(
        "INSERT INTO activations (serial, device_id) VALUES (?, ?)",
        (req.serial, req.device_id)
    )
    conn.commit()
    conn.close()

    return {
        "ok": True,
        "message": "Activated successfully",
        "serial": req.serial,
        "device_id": req.device_id
    }