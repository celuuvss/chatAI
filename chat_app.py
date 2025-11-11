from fastapi import FastAPI, File, UploadFile, Form, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import mysql.connector
import fitz
import io

app = FastAPI()

# === Konfigurasi CORS ===
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# === Setup Template & Static ===
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# === Koneksi Database ===
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="chatbot_sop"
    )

# === Halaman Admin (HTML Upload) ===
@app.get("/admin", response_class=HTMLResponse)
def admin_page(request: Request):
    return templates.TemplateResponse("admin.html", {"request": request})

# === Endpoint Upload SOP ===
@app.post("/upload_sop")
async def upload_sop(
    file: UploadFile = File(...),
    nama_sop: str = Form(...),
    description: str = Form("Deskripsi belum diisi")
):
    try:
        content = await file.read()
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO sop_files (title, description, file_data, file_name) VALUES (%s, %s, %s, %s)",
            (nama_sop, description, content, file.filename)
        )
        conn.commit()
        conn.close()
        return {"message": "SOP berhasil diunggah!"}
    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=500)


# === Fungsi baca isi PDF ===
def extract_pdf_text(pdf_bytes: bytes) -> str:
    pdf_stream = io.BytesIO(pdf_bytes)
    doc = fitz.open(stream=pdf_stream, filetype="pdf")
    text = ""
    for page in doc:
        text += page.get_text()
    return text.lower()

# === Endpoint Tanya SOP ===
@app.post("/ask_sop")
async def ask_sop(question: str = Form(...)):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT title, file_data FROM sop_files")
        sops = cursor.fetchall()
        conn.close()

        if not sops:
            return {"answer": "Belum ada SOP yang diunggah."}

        question_lower = question.lower()
        best_match = None
        for nama_sop, pdf_data in sops:
            text = extract_pdf_text(pdf_data)
            if any(word in text for word in question_lower.split()):
                best_match = nama_sop
                break

        if best_match:
            return {"answer": f"Jawaban dari SOP '{best_match}' ditemukan."}
        else:
            return {"answer": "Maaf, tidak ditemukan SOP yang relevan."}
    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=500)
