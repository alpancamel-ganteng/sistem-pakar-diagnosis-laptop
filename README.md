# Prototipe Diagnosis Laptop (M3)
Prototipe versi 1 menggunakan Python dan Forward Chaining berdasarkan aturan R1–R6 dari M1.

## Kebutuhan
Python 3.9 atau lebih baru. Tidak memerlukan library tambahan.

## Menjalankan
Dari folder utama:
```bash
python src/main.py
```
Jawab pertanyaan dengan `ya` atau `tidak`; tekan Enter jika belum tahu.

## Pengujian
```bash
python -m unittest discover -s tests -v
```

## Struktur
- `src/expert_system.py`: aturan dan mesin inferensi.
- `src/main.py`: antarmuka terminal.
- `tests/test_expert_system.py`: pengujian otomatis.
- `data/test_cases_m3.json`: skenario uji contoh.

## Peran LLM
LLM belum diintegrasikan pada M3. Pada M4, LLM direncanakan mengekstrak kandidat fakta dari bahasa alami dan menyusun penjelasan. Pengguna mengonfirmasi fakta; Forward Chaining tetap menentukan diagnosis.

## Batasan
Hasil hanya dugaan awal. Sistem tidak menyarankan pembongkaran perangkat, tidak mengirim data pribadi ke layanan pihak ketiga, dan hanya mencakup aturan R1–R6.
