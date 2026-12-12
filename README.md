# 🏥 Dashboard Analitik Tuberkulosis (TBC) Provinsi Jawa Barat

Aplikasi web visualisasi data interaktif berbasis Python (Streamlit & Plotly) untuk menganalisis sebaran wilayah, tren penemuan dan pengobatan tahunan, perbandingan pasien menurut gender, proporsi beban kasus dan risiko kematian, serta konsistensi tingkat keberhasilan pengobatan TBC di **27 Kabupaten/Kota Provinsi Jawa Barat** (2019–2025).

## 📊 Pertanyaan Analitis & Visualisasi
1. **Sebaran Spasial Wilayah (*Scatter Map*):** Kabupaten/Kota mana di Jawa Barat yang memiliki beban kasus TBC tertinggi serta tingkat keberhasilan dan kematian terbesar?
2. **Tren Penemuan & Pengobatan Tahunan (*Area & Multi-Line Chart*):** Bagaimana fluktuasi jumlah kasus yang ditemukan, terdaftar diobati, dan berhasil sembuh dari tahun ke tahun?
3. **Perbandingan Gender per Wilayah (*Grouped Bar Chart*):** Bagaimana perbandingan jumlah pasien TBC yang terdaftar diobati antara Laki-laki dan Perempuan di 10 wilayah utama?
4. **Proporsi Kasus & Risiko Kematian (*Treemap*):** Bagaimana proporsi kontribusi beban kasus tiap Kabupaten/Kota terhadap total Provinsi Jawa Barat sekaligus tingkat kematian selama pengobatan (%)?
5. **Konsistensi Capaian Kesembuhan (*Heatmap*):** Bagaimana konsistensi persentase keberhasilan pengobatan TBC di seluruh 27 Kabupaten/Kota dari tahun 2019 hingga 2025?

## 🛠️ Teknologi yang Digunakan
- **Bahasa Pemrograman:** Python 3.10+
- **Pengolahan & Integrasi Data:** Pandas, NumPy (dengan fitur *Auto-Reload* multi-dataset)
- **Visualisasi Interaktif:** Plotly Express & Plotly Graph Objects
- **Framework Web & Deployment:** Streamlit & Streamlit Community Cloud

## 📚 Sumber Dataset Resmi
- **Open Data Provinsi Jawa Barat (`opendata.jabarprov.go.id`):**
  1. *Jumlah Kasus Penyakit Tuberkulosis Berdasarkan Kabupaten/Kota di Jawa Barat* (`od_18515`)
  2. *Jumlah Semua Kasus Tuberkulosis Terdaftar dan Diobati Berdasarkan Kabupaten/Kota dan Jenis Kelamin di Jawa Barat* (`od_17459`)
  3. *Jumlah Keberhasilan Pengobatan Semua Kasus Tuberkulosis Berdasarkan Kabupaten/Kota dan Jenis Kelamin di Jawa Barat* (`od_17462`)
  4. *Jumlah Kematian Selama Pengobatan Tuberkulosis Berdasarkan Kabupaten/Kota di Jawa Barat* (`od_17463`)

## 👥 Anggota Kelompok 6
- **SHIVA NUR Khaerunnisa** (230660121048) – *Dataset Preparation & Data Integration*
- **VENUS LUPITA** (230660121115) – *Visual Design & Custom Medical Theme*
- **KAILA ZAHWA** (230660121137) – *Dashboard Architecture & Interactivity*
- **RANGGA NUR R** (230660121121) – *Deployment & Data Storytelling*
