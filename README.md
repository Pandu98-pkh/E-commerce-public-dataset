# E-Commerce Public Dataset Dashboard

Proyek analisis data akhir untuk menganalisis performa penjualan, dampak keterlambatan pengiriman terhadap ulasan pelanggan, metode pembayaran, distribusi geografis, serta segmentasi pelanggan RFM pada **E-Commerce Public Dataset** (periode utama Januari 2017 – Agustus 2018).

## Struktur Direktori

```text
E-Commerce Performance & Customer Analytics/
├── dashboard/
│   ├── dashboard.py
│   ├── geo_revenue_map.html # otomatis dibuat oleh notebook.ipynb
│   └── main_data.csv        # otomatis dibuat oleh notebook.ipynb
├── data/
│   ├── customers_dataset.csv
│   ├── geolocation_dataset.csv
│   ├── order_items_dataset.csv
│   ├── order_payments_dataset.csv
│   ├── order_reviews_dataset.csv
│   ├── orders_dataset.csv
│   ├── products_dataset.csv
│   ├── sellers_dataset.csv
│   └── product_category_name_translation.csv
├── notebook.ipynb
├── README.md
├── requirements.txt
└── url.txt                  # isi tautan Streamlit Community Cloud
```

## Pertanyaan Bisnis
Rentang analisis difokuskan pada **Januari 2017 – Agustus 2018** (20 bulan penuh) agar tren pertumbuhan bulanan tidak terdistorsi oleh bulan parsial di awal dan akhir rekaman dataset.

- **Pertanyaan 1 (Performa Penjualan & Kategori):** Berapa tingkat pertumbuhan jumlah pesanan dan total pendapatan (*revenue*, dalam BRL) secara bulanan (*Month-over-Month*) untuk pesanan berstatus `delivered`, serta 10 kategori produk mana yang menyumbang pendapatan tertinggi selama periode Januari 2017 – Agustus 2018?
  - *Specific*: Fokus pada pesanan `delivered`, metrik pendapatan (*item price + freight value*), dan 10 kategori produk teratas.
  - *Measurable*: Diukur dari jumlah pesanan unik, total pendapatan (BRL), dan persentase pertumbuhan MoM.
  - *Action-Oriented*: Menentukan kategori prioritas untuk promosi, stok, dan alokasi kampanye pemasaran.
  - *Relevant*: Pertumbuhan transaksi dan kontribusi kategori adalah KPI inti bisnis e-commerce.
  - *Time-bound*: Dibatasi periode Januari 2017 – Agustus 2018.

- **Pertanyaan 2 (Operasional Pengiriman & Kepuasan Pelanggan):** Seberapa besar perbedaan rata-rata skor ulasan pelanggan (`review_score`, skala 1–5) antara pesanan `delivered` yang tiba tepat waktu dan yang mengalami keterlambatan pengiriman (`delivery_delay_days > 0`) selama periode Januari 2017 – Agustus 2018?
  - *Specific*: Membandingkan rata-rata `review_score` berdasarkan kelompok ketepatan dan tingkat keterlambatan pengiriman.
  - *Measurable*: Diukur dengan rata-rata skor ulasan (1–5), selisih skor, dan persentase ulasan bintang 1–2.
  - *Action-Oriented*: Mengarahkan perbaikan SLA kurir, penetapan estimasi pengiriman yang realistis, dan mitigasi komplain.
  - *Relevant*: Keterlambatan pengiriman langsung memengaruhi kepuasan dan retensi pelanggan.
  - *Time-bound*: Dibatasi periode Januari 2017 – Agustus 2018.

- **Pertanyaan 3 (Metode Pembayaran & Konsentrasi Geografis):** Metode pembayaran apa yang mendominasi jumlah transaksi dan rata-rata nilai pesanan, serta 10 negara bagian (`customer_state`) mana yang menghasilkan jumlah pelanggan unik (`customer_unique_id`) dan pendapatan tertinggi selama periode Januari 2017 – Agustus 2018?
  - *Specific*: Fokus pada distribusi metode pembayaran utama dan performa 10 negara bagian teratas.
  - *Measurable*: Diukur dari pangsa transaksi (%), rata-rata nilai pembayaran (BRL), jumlah `customer_unique_id`, dan total pendapatan (BRL).
  - *Action-Oriented*: Menjadi dasar optimasi promo metode pembayaran dan penentuan prioritas ekspansi logistik/gudang regional.
  - *Relevant*: Efisiensi pembayaran dan penetrasi wilayah mendorong pertumbuhan pendapatan secara berkelanjutan.
  - *Time-bound*: Dibatasi periode Januari 2017 – Agustus 2018.

## Setup Environment

```bash
pip install -r requirements.txt
```

## Menjalankan Notebook

Buka `notebook.ipynb` menggunakan Jupyter Notebook / JupyterLab / VS Code, lalu jalankan seluruh sel (*Run All*) untuk menghasilkan `dashboard/main_data.csv`.

## Menjalankan Streamlit Dashboard

```bash
streamlit run dashboard/dashboard.py
```

Atau
```bash
python -m streamlit run dashboard/dashboard.py

```
