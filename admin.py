from fastapi import FastAPI, Request, Form, UploadFile, File
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import mysql.connector, os, shutil
import uvicorn

app = FastAPI(title="Admin SOP App")

# === Folder untuk file upload ===
UPLOAD_FOLDER = "uploaded_files"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# === Mount folder static & templates ===
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# === Koneksi ke Database ===
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="chatbot_sop"
    )

# === Halaman utama ===
@app.get("/", response_class=HTMLResponse)
async def admin_page(request: Request):
    return templates.TemplateResponse("admin.html", {"request": request})

# === Upload file SOP ===
@app.post("/upload_sop")
async def upload_sop(
    nama_sop: str = Form(...),
    description: str = Form(...),
    file: UploadFile = File(...)
):
    try:
        # Simpan file ke folder lokal
        file_path = os.path.join(UPLOAD_FOLDER, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Simpan metadata ke database
        conn = get_db_connection()
        cursor = conn.cursor()

        query = """
            INSERT INTO sop_data (title, description, file_name, mime_type, file_path)
            VALUES (%s, %s, %s, %s, %s)
        """
        values = (nama_sop, description, file.filename, file.content_type, file_path)

        cursor.execute(query, values)
        conn.commit()

        cursor.close()
        conn.close()

        return JSONResponse(content={"message": "✅ File berhasil diupload!"})
    except Exception as e:
        return JSONResponse(content={"error": str(e)})


# === Jalankan server ===
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
