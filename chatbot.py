# import difflib
# import mysql.connector
# from fastapi import FastAPI, Request
# from fastapi.responses import HTMLResponse, JSONResponse
# from fastapi.staticfiles import StaticFiles
# from fastapi.templating import Jinja2Templates
# from fastapi.middleware.cors import CORSMiddleware

# # === Inisialisasi aplikasi FastAPI ===
# app = FastAPI()

# # === CORS supaya bisa diakses dari browser ===
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # === Folder static & template ===
# app.mount("/static", StaticFiles(directory="static"), name="static")
# templates = Jinja2Templates(directory="templates")

# # # === Koneksi ke MySQL ===
# # def get_db_connection():
# #     return mysql.connector.connect(
# #         host="localhost",
# #         user="root",          # ubah kalau pakai user lain
# #         password="",          # isi kalau pakai password
# #         database="chatbot_sop"
# #     )

# # # === Ambil data SOP dari database ===
# def get_sop_data():
#     # conn = get_db_connection()
#     # cursor = conn.cursor(dictionary=True)
#     # cursor.execute("SELECT area, sop_text FROM sop")
#     # data = cursor.fetchall()
#     # conn.close()
#     # return {row["area"].lower(): row["sop_text"] for row in data}
#     return {
#   "area_a": "Untuk memasuki area A, wajib memakai helm keselamatan, rompi reflektif, dan sepatu safety.",
#   "area_b": "Untuk area B, wajib memakai masker pelindung dan sarung tangan.",
#   "area_c": "Untuk area C, hanya personel berizin yang boleh masuk dan harus memakai pakaian antistatik."
# }

# # === Halaman utama ===
# @app.get("/", response_class=HTMLResponse)
# async def home(request: Request):
#     return templates.TemplateResponse("index.html", {"request": request})

# # === API Chat ===
# @app.get("/test")
# async def test():
#     return JSONResponse({"reply": "oke"})

# @app.post("/chat")
# async def chat(req: Request):
#     data = await req.json()
#     message = data.get("message", "").lower()

#     return JSONResponse({"reply": message})

#     sop_data = get_sop_data()
#     areas = list(sop_data.keys())


#     # Langsung deteksi area berdasarkan kata kunci
#     for area in areas:
#         if area in message:
#             return JSONResponse({"reply": sop_data[area]})

#     # Kalau tidak ketemu, coba fuzzy match
#     match = difflib.get_close_matches(message, areas, n=1, cutoff=0.4)
#     if match:
#         reply = sop_data[match[0]]
#     else:
#         reply = "Maaf, saya belum memiliki informasi untuk area tersebut."

#     return JSONResponse({"reply": reply})
