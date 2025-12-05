from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image
import pytesseract
import io
import re
from typing import Optional


app = FastAPI(
    title="Receipt OCR Backend",
    version="0.1.0"
)

def extract_merchant_name(text: str) -> Optional[str]:
    """
    En basit haliyle: boş olmayan ilk satırı mağaza adı kabul ediyoruz.
    Sonra daha akıllı hale getirebiliriz.
    """
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if not lines:
        return None
    # Çok uzun olmasın diye 60 karakter ile kısaltıyoruz
    return lines[0][:60]


def extract_date(text: str) -> Optional[str]:
    """
    Fişte 'TARİH' geçen satırı öncelikli olarak tarar,
    bulamazsa tüm metinde tarih arar.
    """
    lines = text.splitlines()

    # 1) Önce TARİH geçen satırlara bak
    for line in lines:
        upper = line.upper()
        if "TAR" in upper:  # TARİH / TARIH / TARıH vs.
            m = re.search(r"(\d{1,2}[./-]\d{1,2}[./-]\d{2,4})", line)
            if m:
                return m.group(1)

    # 2) Bulunamazsa tüm metinde ara (eski yöntem)
    m = re.search(r"(\d{1,2}[./-]\d{1,2}[./-]\d{2,4})", text)
    if m:
        return m.group(1)

    return None


def extract_time(text: str) -> Optional[str]:
    """
    Fişte 'SAAT' geçen satırı öncelikli olarak tarar.
    """
    lines = text.splitlines()

    # 1) Önce SAAT geçen satırlara bak
    for line in lines:
        upper = line.upper()
        if "SAAT" in upper or "SAA" in upper:
            m = re.search(r"(\d{1,2}[:.]\d{2})", line)
            if m:
                return m.group(1)

    # 2) Bulunamazsa tüm metinde ara
    m = re.search(r"(\d{1,2}[:.]\d{2})", text)
    if m:
        return m.group(1)

    return None


def extract_total(text: str) -> Optional[float]:
    """
    Önce 'GENEL TOPLAM' satırını, sonra 'TOPLAM' içeren satırları tarar.
    Oradan virgüllü/paralı sayıyı çeker.
    """
    # 1) GENEL TOPLAM satırını tüm metin içinde ara
    m = re.search(
        r"GENEL\s+TOPLAM[^\d]*(\d+[.,]\d{2})",
        text,
        flags=re.IGNORECASE,
    )
    if not m:
        # 2) Sadece TOPLAM geçen satırlar
        m = re.search(
            r"TOPLAM[^\d]*(\d+[.,]\d{2})",
            text,
            flags=re.IGNORECASE,
        )

    # 3) Hâlâ yoksa, en alttaki para benzeri değeri almaya çalış
    if not m:
        m = re.search(r"(\d+[.,]\d{2})\s*(TL)?\s*$", text, flags=re.MULTILINE)

    if not m:
        return None

    raw_number = m.group(1)
    normalized = raw_number.replace(".", "").replace(",", ".")
    try:
        return float(normalized)
    except ValueError:
        return None


def extract_vat_total(text: str) -> Optional[float]:
    """
    'KDV' geçen satırlardan sondakini bulup içindeki tutarı çekmeye çalışır.
    Ör: 'KDV 18%   10,20' gibi.
    """
    lines = text.splitlines()
    candidate_lines = [line for line in lines if "KDV" in line.upper()]

    if not candidate_lines:
        return None

    # En sondaki KDV satırı genelde toplam KDV olur
    for line in reversed(candidate_lines):
        cleaned = line.replace(" ", "")
        m = re.search(r"(\d+[.,]\d{2})", cleaned)
        if m:
            raw_number = m.group(1)
            normalized = raw_number.replace(".", "").replace(",", ".")
            try:
                return float(normalized)
            except ValueError:
                continue

    return None

# Gerekirse frontend'den istek alabilmek için (ileride React için lazım olacak)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # geliştirme için şimdilik hepsine izin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 👉 Tesseract'ın kurulu olduğu yolu buraya yaz
# Eğer senin sisteminde farklıysa ona göre değiştir
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


@app.get("/health")
async def health_check():
    return {"status": "ok"}


@app.post("/api/ocr/receipt")
async def ocr_receipt(file: UploadFile = File(...)):
    """
    Bir fiş/fatura resmi alır, OCR ile ham metni çıkarır
    ve JSON olarak döner. Şimdilik sadece raw_text dönüyoruz.
    """
    # Dosyayı belleğe oku
    image_bytes = await file.read()
    image = Image.open(io.BytesIO(image_bytes))

    # OCR işlemi (Türkçe + İngilizce)
    raw_text = pytesseract.image_to_string(image, lang="tur+eng")

    merchant_name = extract_merchant_name(raw_text)
    date = extract_date(raw_text)
    time = extract_time(raw_text)
    total = extract_total(raw_text)
    vat_total = extract_vat_total(raw_text)

    result = {
        "merchant_name": merchant_name,
        "date": date,
        "time": time,
        "total": total,
        "vat_total": vat_total,
        "items": [],
        "raw_text": raw_text
    }

    

    return JSONResponse(content=result)
