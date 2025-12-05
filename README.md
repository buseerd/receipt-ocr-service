Bu proje, fiş veya fatura görsellerinden otomatik olarak metin çıkaran ve bu metni anlamlı alanlara bölerek (mağaza adı, tarih, saat, toplam tutar vb.) JSON formatında sunan basit bir OCR tabanlı web uygulamasıdır.

Sistem iki ana bileşenden oluşur:

FastAPI tabanlı Backend (Python + Tesseract OCR)

React tabanlı Frontend (Vite)

Amaç, görsel yükleyen şirket veya kullanıcıların fiş bilgisini standart bir veri formatında elde etmesini sağlamaktır.

Özellikler

Görsel yükleme → OCR → JSON çıktı akışı

Tesseract ile metin çıkarma

React arayüzü ile kolay kullanım

Mağaza adı, tarih, saat, toplam tutar gibi alanların otomatik ayrıştırılması

Geliştirmeye açık modüler backend mimarisi

OpenCV entegrasyonu için hazır altyapı

 Proje Yapısı
receipt-ocr-service/
│
├── backend/
│   ├── main.py              → FastAPI + OCR servisleri
│   ├── requirements.txt
│   └── (venv hariç)
│
└── frontend/
    ├── src/                 → React bileşenleri
    ├── package.json
    └── node_modules/ (git'e dahil değildir)

 Kullanılan Teknolojiler
Backend

Python 3

FastAPI

Tesseract OCR

PIL (Pillow)

Regex tabanlı metin ayrıştırma

Frontend

React

Vite

Fetch API
