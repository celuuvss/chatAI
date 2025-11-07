from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import mysql.connector

app = FastAPI()

# === Mount folder static & templates ===
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# === Koneksi ke Database ===
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",  # ganti kalau MySQL kamu pakai password
        database="chatbot_sop"  # pastikan database ini sudah dibuat
    )

# === Halaman utama Admin ===
@app.get("/", response_class=HTMLResponse)
async def admin_page(request: Request):
    return templates.TemplateResponse("admin.html", {"request": request})

# === Simpan SOP ke Database ===
@app.post("/submit")
async def submit_data(area: str = Form(...), sop_text: str = Form(...)):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO sop (area, sop_text) VALUES (%s, %s)", (area, sop_text))
        conn.commit()
        cursor.close()
        conn.close()
        return JSONResponse(content={"message": "✅ SOP berhasil ditambahkan!"}, status_code=200)
    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=500)
