"""
Streamlit frontend for scientific paper PDF summarizer.
Provides user interface for uploading PDFs and querying documents.
"""
import streamlit as st
import requests
import os
from datetime import datetime


# Configuration
API_URL = os.getenv("API_URL", "http://localhost:8000")


def check_backend_health():
    """Check if backend is available."""
    try:
        response = requests.get(f"{API_URL}/health", timeout=2)
        return response.status_code == 200
    except:
        return False


def upload_pdfs(files):
    """Upload PDFs to backend."""
    files_data = [('files', (f.name, f, 'application/pdf')) for f in files]
    response = requests.post(f"{API_URL}/upload", files=files_data)
    return response.json()


def query_documents(query, top_k=5):
    """Query documents."""
    response = requests.post(
        f"{API_URL}/query",
        json={"query": query, "top_k": top_k}
    )
    return response.json()


def get_documents():
    """Get list of uploaded documents."""
    response = requests.get(f"{API_URL}/documents")
    return response.json()


def clear_documents():
    """Clear all documents."""
    response = requests.delete(f"{API_URL}/clear")
    return response.json()


def export_conversation():
    """Export conversation history."""
    response = requests.get(f"{API_URL}/export")
    return response.json()


def main():
    """Main Streamlit application."""
    st.set_page_config(
        page_title="Scientific Paper PDF Summarizer",
        page_icon="📚",
        layout="wide"
    )
    
    st.title("📚 Scientific Paper PDF Summarizer")
    st.markdown("### Lokale RAG-Anwendung für wissenschaftliche PDFs")
    
    # Check backend health
    if not check_backend_health():
        st.error("⚠️ Backend ist nicht erreichbar. Bitte starten Sie den Backend-Server.")
        st.code("python -m uvicorn backend.main:app --reload", language="bash")
        return
    
    # Sidebar
    with st.sidebar:
        st.header("📤 PDFs hochladen")
        st.markdown("Laden Sie 1-10 wissenschaftliche PDFs hoch.")
        
        uploaded_files = st.file_uploader(
            "PDF-Dateien auswählen",
            type=['pdf'],
            accept_multiple_files=True,
            help="Maximal 10 PDFs"
        )
        
        if st.button("PDFs hochladen", type="primary", disabled=not uploaded_files):
            if len(uploaded_files) > 10:
                st.error("Maximal 10 PDFs erlaubt!")
            else:
                with st.spinner("PDFs werden verarbeitet..."):
                    try:
                        result = upload_pdfs(uploaded_files)
                        st.success(f"✅ {result['files_processed']} PDFs erfolgreich verarbeitet!")
                        st.info(f"📄 Gesamt-Chunks: {result['total_chunks']}")
                        
                        # Show processed files
                        with st.expander("Details"):
                            for file_info in result['files']:
                                st.write(f"- **{file_info['filename']}**: {file_info['chunks']} Chunks")
                    except Exception as e:
                        st.error(f"❌ Fehler beim Hochladen: {str(e)}")
        
        st.markdown("---")
        
        # Document management
        st.header("📋 Dokumente")
        
        if st.button("Dokumente aktualisieren"):
            try:
                docs = get_documents()
                if docs['count'] > 0:
                    st.info(f"📊 {docs['count']} Dokumente hochgeladen")
                    for doc in docs['documents']:
                        size_mb = doc['size'] / (1024 * 1024)
                        st.write(f"- {doc['filename']} ({size_mb:.2f} MB)")
                else:
                    st.info("Noch keine Dokumente hochgeladen.")
            except Exception as e:
                st.error(f"Fehler: {str(e)}")
        
        if st.button("🗑️ Alle Dokumente löschen", type="secondary"):
            if st.checkbox("Bestätigen"):
                try:
                    result = clear_documents()
                    st.success("✅ Alle Dokumente gelöscht!")
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Fehler: {str(e)}")
        
        st.markdown("---")
        
        # Export conversation
        st.header("💾 Export")
        if st.button("Konversation exportieren"):
            try:
                result = export_conversation()
                st.download_button(
                    label="📥 Markdown herunterladen",
                    data=result['markdown'],
                    file_name=f"conversation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                    mime="text/markdown"
                )
                st.success(f"✅ {result['count']} Einträge bereit zum Download")
            except Exception as e:
                st.error(f"❌ Fehler: {str(e)}")
    
    # Main content
    st.header("💬 Fragen stellen")
    st.markdown("Stellen Sie Fragen zu den hochgeladenen wissenschaftlichen Arbeiten.")
    
    # Query settings
    col1, col2 = st.columns([4, 1])
    with col1:
        query = st.text_area(
            "Ihre Frage:",
            placeholder="z.B. Was sind die Hauptergebnisse der Studie?",
            height=100
        )
    with col2:
        top_k = st.number_input(
            "Top-K Dokumente",
            min_value=1,
            max_value=10,
            value=5,
            help="Anzahl der relevantesten Dokumente"
        )
    
    if st.button("🔍 Frage stellen", type="primary", disabled=not query):
        with st.spinner("Antwort wird generiert..."):
            try:
                result = query_documents(query, top_k)
                
                # Display answer
                st.markdown("### 📝 Antwort")
                st.markdown(result['answer'])
                
                # Display sources
                if result['sources']:
                    st.markdown("### 📚 Quellen")
                    for i, source in enumerate(result['sources'], 1):
                        with st.expander(
                            f"{i}. [{source['title']}, Seite {source['page']}] "
                            f"(Relevanz: {source['relevance_score']})"
                        ):
                            st.markdown(source['text_preview'])
                else:
                    st.warning("Keine Quellen gefunden.")
                
                # Timestamp
                st.caption(f"Erstellt: {result['timestamp']}")
                
            except Exception as e:
                st.error(f"❌ Fehler bei der Abfrage: {str(e)}")
    
    # Instructions
    with st.expander("ℹ️ Anleitung"):
        st.markdown("""
        **So verwenden Sie die Anwendung:**
        
        1. **PDFs hochladen**: Laden Sie 1-10 wissenschaftliche PDFs über die Seitenleiste hoch.
        2. **Frage stellen**: Geben Sie Ihre Frage im Textfeld ein und klicken Sie auf "Frage stellen".
        3. **Antwort erhalten**: Die KI beantwortet Ihre Frage mit direkten Zitaten aus den Dokumenten.
        4. **Quellen prüfen**: Überprüfen Sie die angegebenen Quellen mit Titel und Seitenzahl.
        5. **Konversation exportieren**: Exportieren Sie Ihre Fragen und Antworten als Markdown-Datei.
        
        **Hinweise:**
        - Antworten enthalten immer Quellenangaben im Format [Titel, Seite X].
        - Wenn keine Antwort gefunden wird, erhalten Sie die Meldung "Kann ich nicht belegen."
        - Die Anwendung verwendet hybride Suche (BM25 + Embeddings) für beste Ergebnisse.
        - LLM: qwen2.5:7b oder llama3:8b via Ollama (lokal).
        """)


if __name__ == "__main__":
    main()
