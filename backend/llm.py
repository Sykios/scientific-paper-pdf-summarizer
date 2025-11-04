"""
LLM integration module using Ollama.
Handles communication with local Ollama instance.
"""
import ollama
from typing import List, Dict, Optional


class OllamaLLM:
    """Interface to Ollama LLM."""
    
    def __init__(self, model: str = "qwen2.5:7b", host: str = "http://localhost:11434"):
        """
        Initialize Ollama LLM.
        
        Args:
            model: Model name (qwen2.5:7b or llama3:8b)
            host: Ollama API host
        """
        self.model = model
        self.host = host
        
    def generate_answer(
        self,
        query: str,
        context_chunks: List[Dict],
        system_prompt: Optional[str] = None
    ) -> str:
        """
        Generate answer based on query and retrieved context.
        
        Args:
            query: User question
            context_chunks: Retrieved document chunks with metadata
            system_prompt: Optional system prompt
            
        Returns:
            Generated answer with citations
        """
        if not context_chunks:
            return "Kann ich nicht belegen. Keine relevanten Dokumente gefunden."
        
        # Build context with citations
        context_parts = []
        for i, chunk in enumerate(context_chunks):
            title = chunk['metadata'].get('title', 'Unknown')
            page = chunk['metadata'].get('page_number', 'Unknown')
            text = chunk['text']
            context_parts.append(f"[{i+1}] {title}, Seite {page}:\n{text}")
        
        context_text = "\n\n".join(context_parts)
        
        # Default system prompt if not provided
        if not system_prompt:
            system_prompt = """Du bist ein wissenschaftlicher Assistent. 
Beantworte Fragen ausschließlich basierend auf den bereitgestellten Dokumenten.
Zitiere IMMER die Quelle in der Form [Titel, Seite X].
Wenn du die Antwort nicht aus den Dokumenten belegen kannst, antworte mit: "Kann ich nicht belegen."
Sei präzise und verwende direkte Zitate, wenn möglich."""
        
        # Build prompt
        prompt = f"""Kontext aus den Dokumenten:
{context_text}

Frage: {query}

Antwort (mit Quellenangaben [Titel, Seite X]):"""
        
        try:
            # Call Ollama
            response = ollama.generate(
                model=self.model,
                prompt=prompt,
                system=system_prompt,
                options={
                    'temperature': 0.1,  # Low temperature for factual responses
                    'top_p': 0.9,
                }
            )
            
            return response['response']
        except Exception as e:
            return f"Fehler bei der Anfrage an Ollama: {str(e)}"
    
    def check_model_available(self) -> bool:
        """
        Check if the specified model is available in Ollama.
        
        Returns:
            True if model is available, False otherwise
        """
        try:
            models = ollama.list()
            available_models = [m['name'] for m in models.get('models', [])]
            return any(self.model in m for m in available_models)
        except Exception:
            return False
