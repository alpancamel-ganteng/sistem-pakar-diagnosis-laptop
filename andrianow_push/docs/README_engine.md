# Mesin inferensi (M2)

Struktur:
- `src/engine.py` : aturan R1-R6, logika tiga nilai, pemilihan pertanyaan, kondisi berhenti, meta-aturan M-1
- `src/cli.py` : antarmuka terminal untuk mencoba (tanpa LLM)
- `tests/run_test_cases.py` : menjalankan 29 skenario dari `data/test_cases.json`
- `data/test_cases.json` : skenario uji dan hasil acuan

Menjalankan (Python 3.8+, tanpa dependensi tambahan):

    python -m tests.run_test_cases
    python -m src.cli
