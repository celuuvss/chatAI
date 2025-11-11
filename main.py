import difflib
import mysql.connector
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Folder untuk CSS dan HTML
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# CORS (optional)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/", response_class=HTMLResponse)
async def get_home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# === MySQL connection ===
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",         # ganti sesuai user MySQL
        password="",         # isi password jika ada
        database="chatbot_sop"
    )

# === Ambil SOP dari database ===
def get_sop_data():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT area, sop_text FROM sop")
    data = cursor.fetchall()
    conn.close()
    # return dictionary: {area: sop_text}
    return {row["area"].lower(): row["sop_text"] for row in data}

@app.post("/chat")
async def chat(req: Request):
    try:
        data = await req.json()
        message = data.get("message", "").lower().strip()

        sop_data = get_sop_data()
        areas = list(sop_data.keys())
        for area in areas:
            if area in message:
                return JSONResponse({"reply": sop_data[area]})

        match = difflib.get_close_matches(message, areas, n=1, cutoff=0.4)
        if match:
            reply = sop_data[match[0]]
        else:
            reply = "Maaf, saya belum memiliki informasi untuk area tersebut."

        return JSONResponse({"reply": reply})
    except Exception as e:
        print("❌ ERROR:", e)
        return JSONResponse({"reply": f"Terjadi error di server: {str(e)}"})
