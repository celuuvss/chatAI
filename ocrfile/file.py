# main.py
import os
import tempfile
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
import mysql.connector
from mysql.connector import Error
from datetime import datetime
from typing import Optional

# file parsing libs
from PyPDF2 import PdfReader
from pptx import Presentation
import docx
from pdf2image import convert_from_bytes
import pytesseract
from PIL import Image

# --- CONFIG: sesuaikan ---
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",   # isi password mysql kamu
    "database": "filedb"
}

# jika tesseract tidak di PATH (windows), atur lokasinya:
# pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
# Uncomment dan sesuaikan jika diperlukan.

# --- helper: db insert ---
def insert_file_to_db(file_name: str, mime: str, file_bytes: bytes, extracted_text: Optional[str]):
    conn = None
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cur = conn.cursor()
        sql = "INSERT INTO uploaded_files (file_name, mime_type, file_data, extracted_text) VALUES (%s,%s,%s,%s)"
        cur.execute(sql, (file_name, mime, file_bytes, extracted_text))
        conn.commit()
        inserted_id = cur.lastrowid
        cur.close()
        return inserted_id
    except Error as e:
        raise e
    finally:
        if conn and conn.is_connected():
            conn.close()

# --- helper: extractors ---
def extract_text_from_pdf_bytes(data: bytes) -> str:
    text = ""
    try:
        reader = PdfReader(data)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    except Exception as e:
        # PyPDF2 juga menerima file-like, but sometimes raising; fallback handled later
        pass

    # jika ekstraksi text kosong atau sangat pendek, coba OCR (image-based PDF)
    if not text or len(text.strip()) < 20:
        try:
            images = convert_from_bytes(data)
            ocr_texts = []
            for img in images:
                ocr_texts.append(pytesseract.image_to_string(img))
            ocr_full = "\n".join(ocr_texts)
            if ocr_full.strip():
                return ocr_full
        except Exception as e:
            # gagal pdf2image/poppler atau tesseract
            pass

    return text

def extract_text_from_pptx_bytes(data: bytes) -> str:
    text_chunks = []
    # write to temp file because python-pptx expects path
    with tempfile.NamedTemporaryFile(suffix=".pptx", delete=True) as tmp:
        tmp.write(data)
        tmp.flush()
        prs = Presentation(tmp.name)
        for slide in prs.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    txt = shape.text
                    if txt:
                        text_chunks.append(txt)
    return "\n".join(text_chunks)

def extract_text_from_docx_bytes(data: bytes) -> str:
    with tempfile.NamedTemporaryFile(suffix=".docx", delete=True) as tmp:
        tmp.write(data)
        tmp.flush()
        doc = docx.Document(tmp.name)
        paras = [p.text for p in doc.paragraphs if p.text]
    return "\n".join(paras)

# --- FastAPI app ---
app = FastAPI(title="File Upload + Extractor")

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    filename = file.filename
    content_type = file.content_type
    data = await file.read()

    if not filename:
        raise HTTPException(status_code=400, detail="Filename required")

    ext = os.path.splitext(filename)[1].lower()

    extracted_text = ""
    try:
        if ext == ".pdf":
            extracted_text = extract_text_from_pdf_bytes(data)
        elif ext in (".pptx",):
            extracted_text = extract_text_from_pptx_bytes(data)
        elif ext in (".docx",):
            extracted_text = extract_text_from_docx_bytes(data)
        elif ext == ".doc":
            # .doc (older) not well supported in pure-Python.
            # One approach: save and call 'antiword' or libreoffice in headless mode.
            extracted_text = "[.doc support limited — convert to .docx recommended]"
        else:
            extracted_text = "[Unsupported extension: {}]".format(ext)
    except Exception as e:
        extracted_text = f"[Error extracting text: {str(e)}]"

    # if still empty, put a note
    if not extracted_text or not extracted_text.strip():
        extracted_text = "[No text extracted — possibly scanned image PDF; enable OCR or check file]"

    # insert to db
    try:
        inserted_id = insert_file_to_db(filename, content_type, data, extracted_text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"DB insert failed: {str(e)}")

    return JSONResponse({
        "status": "ok",
        "id": inserted_id,
        "file_name": filename,
        "mime_type": content_type,
        "extracted_text_preview": extracted_text[:1000]
    })

@app.get("/file/{file_id}")
def get_file_record(file_id: int):
    conn = mysql.connector.connect(**DB_CONFIG)
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT id, file_name, mime_type, uploaded_at, extracted_text FROM uploaded_files WHERE id=%s", (file_id,))
    res = cur.fetchone()
    cur.close()
    conn.close()
    if not res:
        raise HTTPException(status_code=404, detail="File not found")
    return res
