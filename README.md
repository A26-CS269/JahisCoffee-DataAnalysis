# Jahis Coffee Data Analysis

## Menjalankan dashboard (Python 3.11+)
    cd dashboard
    pip install -r requirements.txt
    streamlit run app.py
Buka http://localhost:8501.

## Menjalankan notebook
    pip install -r dashboard/requirements.txt jupyter matplotlib openpyxl
    cd notebook
    jupyter notebook JahisCoffee_Analysis.ipynb
Pilih "Restart & Run All".

## Isi
- `data/`: CSV item (sumber dashboard) dan Excel (mutasi primer + dummy)
- `notebook/`, `dashboard/`, `laporan/`

## Catatan
- Data item berlabel "Data Dummy".
- `data/` memuat nama pelanggan dan referensi pembayaran. Jangan dibagikan ke publik tanpa anonimisasi.
- Dengan filter kategori, revenue dan AOV hanya menghitung item kategori terpilih.
