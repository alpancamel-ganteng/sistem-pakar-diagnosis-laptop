# Diagnosis Awal Kerusakan Laptop - Prototipe Versi 2 (M4)
Python 3.9+, tanpa library tambahan.

    python -m unittest discover -s tests -t . -v      # uji mesin dan pengaman (tanpa LLM)
    export LLM_API_KEY=...                             # jangan di-commit
    python -m src.app                                  # aplikasi
    python -m eval.evaluate --ulang 1                  # evaluasi; lalu --ulang 3

Model evaluasi M4: openai/gpt-oss-20b (Groq), suhu 0, prompt m4-v1.

Pengaturan opsional: LLM_BASE_URL (default Groq), LLM_MODEL (default openai/gpt-oss-20b), LLM_JEDA (detik).

Gemini: LLM_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai dan isi LLM_MODEL.
