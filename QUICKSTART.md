# Quick Start Guide

## 🚀 Schnellstart mit Docker (empfohlen)

1. **Repository klonen:**
```bash
git clone https://github.com/Sykios/scientific-paper-pdf-summarizer.git
cd scientific-paper-pdf-summarizer
```

2. **Docker Container starten:**
```bash
docker-compose up -d
```

3. **Ollama Modell herunterladen:**
```bash
docker exec -it pdf-summarizer-ollama ollama pull qwen2.5:7b
```

4. **Anwendung nutzen:**
   - Frontend: http://localhost:8501
   - Backend API: http://localhost:8000/docs

## 💻 Lokale Installation

1. **Repository klonen:**
```bash
git clone https://github.com/Sykios/scientific-paper-pdf-summarizer.git
cd scientific-paper-pdf-summarizer
```

2. **Setup ausführen:**
```bash
./setup.sh
```

3. **Ollama installieren:**
```bash
# Linux
curl -fsSL https://ollama.ai/install.sh | sh

# macOS
brew install ollama

# Windows: Download von https://ollama.ai
```

4. **Ollama starten und Modell laden:**
```bash
# Terminal 1: Ollama Server starten
ollama serve

# Terminal 2: Modell herunterladen
ollama pull qwen2.5:7b
# oder
ollama pull llama3:8b
```

5. **Anwendung starten:**
```bash
./start.sh
```

Oder manuell:
```bash
# Terminal 1: Backend
source venv/bin/activate
uvicorn backend.main:app --reload

# Terminal 2: Frontend
source venv/bin/activate
streamlit run frontend/app.py
```

6. **Browser öffnen:**
   - Frontend: http://localhost:8501
   - Backend API: http://localhost:8000/docs

## 📚 Verwendung

1. **PDFs hochladen:**
   - Sidebar öffnen
   - 1-10 PDF-Dateien auswählen
   - "PDFs hochladen" klicken

2. **Fragen stellen:**
   - Frage im Textfeld eingeben
   - "Frage stellen" klicken
   - Antwort mit Quellenangaben erhalten

3. **Export:**
   - "Konversation exportieren" in der Sidebar
   - Markdown-Datei herunterladen

## 🔧 Konfiguration

### Modell ändern

In `backend/main.py`:
```python
llm = OllamaLLM(model="llama3:8b")  # statt qwen2.5:7b
```

### Chunk-Größe anpassen

In `backend/main.py`:
```python
pdf_processor = PDFProcessor(chunk_size=500, overlap=100)
```

### Retrieval-Parameter

In `backend/main.py` bei der `query_documents` Route:
```python
results = retriever.hybrid_retrieve(
    query=request.query,
    top_k=request.top_k,
    alpha=0.7  # Mehr Gewicht auf BM25 (0.5 = ausgeglichen)
)
```

## 🧪 Tests ausführen

```bash
# Alle Tests
pytest

# Mit Coverage
pytest --cov=backend --cov-report=html

# Einzelner Test
pytest tests/test_api.py -v
```

## 🐛 Troubleshooting

### Ollama nicht erreichbar

```bash
# Prüfen ob Ollama läuft
curl http://localhost:11434/api/tags

# Ollama neu starten
pkill ollama
ollama serve
```

### ChromaDB Fehler

```bash
# Datenbank zurücksetzen
rm -rf data/chroma_db
# Anwendung neu starten
```

### Port bereits in Verwendung

```bash
# Backend auf anderem Port
uvicorn backend.main:app --port 8001

# Frontend auf anderem Port
streamlit run frontend/app.py --server.port 8502
```

### Import-Fehler

```bash
# Sicherstellen, dass alle Dependencies installiert sind
pip install -r requirements.txt

# Von Projektroot ausführen
cd /path/to/scientific-paper-pdf-summarizer
PYTHONPATH=. python backend/main.py
```

## 📊 Performance-Tipps

1. **GPU verwenden:** Ollama nutzt automatisch GPU falls verfügbar
2. **Kleinere Modelle:** `ollama pull qwen2.5:3b` für schnellere Antworten
3. **Chunk-Größe reduzieren:** Weniger Kontext = schnellere Verarbeitung
4. **Top-K reduzieren:** Weniger Dokumente = schnellere Antworten

## 🔗 Nützliche Links

- [Ollama Dokumentation](https://github.com/ollama/ollama)
- [ChromaDB Docs](https://docs.trychroma.com/)
- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [Streamlit Docs](https://docs.streamlit.io/)
