# Scientific Paper PDF Summarizer

Eine lokale RAG-Anwendung (Retrieval-Augmented Generation) für wissenschaftliche PDFs mit hybridem Retrieval, lokaler KI und zitatbasierter Antwortgenerierung.

## 🎯 Features

- **PDF-Upload**: Hochladen von 1-10 wissenschaftlichen PDFs
- **Hybrides Retrieval**: Kombination aus BM25 und Embeddings (bge-small-en-v1.5)
- **Vektordatenbank**: ChromaDB für effiziente Dokumentensuche
- **Lokale KI**: Ollama mit qwen2.5:7b oder llama3:8b
- **Zitatbasierte Antworten**: Alle Antworten mit Quellenangaben [Titel, Seite]
- **Intelligentes Chunking**: ~1k Tokens pro Chunk mit 200 Token Überlappung
- **Markdown-Export**: Exportieren der Konversationshistorie
- **Keine externen APIs**: Vollständig lokal lauffähig
- **Docker-Support**: Einfache Containerisierung
- **CI/CD**: Automatisierte Tests und Builds

## 🏗️ Architektur

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│  Streamlit  │────▶│   FastAPI    │────▶│   Ollama    │
│     UI      │     │   Backend    │     │     LLM     │
└─────────────┘     └──────────────┘     └─────────────┘
                           │
                           ▼
                    ┌──────────────┐
                    │   ChromaDB   │
                    │  + BM25      │
                    └──────────────┘
```

## 📋 Voraussetzungen

- Python 3.11+
- Docker & Docker Compose (optional)
- Ollama (für lokale LLM-Inferenz)

## 🚀 Installation

### Lokale Installation

1. Repository klonen:
```bash
git clone https://github.com/Sykios/scientific-paper-pdf-summarizer.git
cd scientific-paper-pdf-summarizer
```

2. Virtuelle Umgebung erstellen:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# oder
venv\Scripts\activate  # Windows
```

3. Abhängigkeiten installieren:
```bash
pip install -r requirements.txt
```

4. Ollama installieren und Modell herunterladen:
```bash
# Ollama installieren (siehe https://ollama.ai)
curl -fsSL https://ollama.ai/install.sh | sh

# Modell herunterladen
ollama pull qwen2.5:7b
# oder
ollama pull llama3:8b
```

### Docker Installation

1. Mit Docker Compose starten:
```bash
docker-compose up -d
```

2. Ollama-Modell im Container herunterladen:
```bash
docker exec -it pdf-summarizer-ollama ollama pull qwen2.5:7b
```

## 🎮 Verwendung

### Lokale Ausführung

1. Backend starten:
```bash
uvicorn backend.main:app --reload --port 8000
```

2. Frontend starten (neues Terminal):
```bash
streamlit run frontend/app.py
```

3. Browser öffnen:
   - Frontend UI: http://localhost:8501
   - Backend API: http://localhost:8000
   - API Dokumentation: http://localhost:8000/docs

### Docker Ausführung

```bash
docker-compose up -d
```

Dienste sind erreichbar unter:
- Frontend: http://localhost:8501
- Backend: http://localhost:8000
- Ollama: http://localhost:11434

## 📖 API-Endpunkte

### `POST /upload`
PDFs hochladen und verarbeiten.

**Request:**
```bash
curl -X POST "http://localhost:8000/upload" \
  -F "files=@paper1.pdf" \
  -F "files=@paper2.pdf"
```

**Response:**
```json
{
  "status": "success",
  "files_processed": 2,
  "total_chunks": 150,
  "files": [...]
}
```

### `POST /query`
Frage an die Dokumente stellen.

**Request:**
```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Was sind die Hauptergebnisse?",
    "top_k": 5
  }'
```

**Response:**
```json
{
  "answer": "Die Hauptergebnisse sind... [Titel, Seite 5]",
  "sources": [...],
  "timestamp": "2024-01-01T12:00:00"
}
```

### `GET /documents`
Liste aller hochgeladenen Dokumente.

### `DELETE /clear`
Alle Dokumente löschen.

### `GET /export`
Konversationshistorie als Markdown exportieren.

### `GET /health`
Gesundheitsstatus der Anwendung.

## 🔧 Konfiguration

Erstellen Sie eine `.env` Datei basierend auf `.env.example`:

```bash
cp .env.example .env
```

Anpassen der Variablen:
```env
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=qwen2.5:7b
API_URL=http://localhost:8000
```

## 🧪 Tests

Tests ausführen:
```bash
pytest tests/ -v
```

Mit Coverage:
```bash
pytest tests/ --cov=backend --cov-report=html
```

Linting:
```bash
flake8 backend
black backend --check
```

## 📊 Funktionsweise

### 1. PDF-Verarbeitung
- PDFs werden mit PyMuPDF extrahiert
- Text wird in Chunks von ~1k Tokens aufgeteilt
- 200 Token Überlappung zwischen Chunks
- Metadata (Titel, Seite) wird gespeichert

### 2. Hybrides Retrieval
- **BM25**: Keyword-basierte Suche für präzise Treffer
- **Embeddings**: Semantische Suche mit bge-small
- **Kombination**: Gewichtete Fusion (alpha=0.5)

### 3. Antwortgenerierung
- Top-K relevante Chunks werden abgerufen
- Kontext wird an Ollama LLM übergeben
- LLM generiert Antwort mit Zitaten
- Format: "Antwort... [Titel, Seite X]"
- Falls keine Antwort möglich: "Kann ich nicht belegen."

## 🐳 Docker Details

### Services
- **backend**: FastAPI Server (Port 8000)
- **frontend**: Streamlit UI (Port 8501)
- **ollama**: LLM Server (Port 11434)

### Volumes
- `./data`: Persistente Daten (PDFs, ChromaDB)
- `ollama-data`: Ollama Modelle

### Netzwerk
Alle Services kommunizieren über `pdf-summarizer-network`.

## 🔒 Sicherheit

- Keine externen API-Aufrufe
- Alle Daten bleiben lokal
- Keine Telemetrie
- Open-Source-Komponenten

## 📝 Lizenz

MIT License

## 🤝 Beitragen

Beiträge sind willkommen! Bitte erstellen Sie einen Pull Request.

## 🐛 Bekannte Probleme

- Ollama muss manuell gestartet und das Modell heruntergeladen werden
- Große PDFs (>100 Seiten) können länger zum Verarbeiten brauchen
- ChromaDB erfordert persistenten Speicher

## 📚 Technologie-Stack

- **Backend**: FastAPI, Python 3.11
- **Frontend**: Streamlit
- **Vector DB**: ChromaDB
- **Embeddings**: sentence-transformers (bge-small)
- **BM25**: rank-bm25
- **LLM**: Ollama (qwen2.5:7b / llama3:8b)
- **PDF**: PyMuPDF
- **Container**: Docker, Docker Compose
- **CI/CD**: GitHub Actions

## 🔗 Links

- [Ollama](https://ollama.ai)
- [ChromaDB](https://www.trychroma.com)
- [FastAPI](https://fastapi.tiangolo.com)
- [Streamlit](https://streamlit.io)

## 📧 Kontakt

Bei Fragen oder Problemen bitte ein Issue erstellen.