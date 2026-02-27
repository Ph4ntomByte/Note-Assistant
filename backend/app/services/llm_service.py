from openai import AsyncOpenAI
import os
from typing import List, Dict

class LLMService:
    _instance = None
    _client = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(LLMService, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._client is None:
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise ValueError("OPENAI_API_KEY not found in environment")
            self._client = AsyncOpenAI(api_key=api_key)
    
    async def answer_question(
        self, 
        question: str, 
        context_chunks: List[Dict[str, str]]
    ) -> str:
        context_text = "\n\n".join([
            f"From '{chunk['title']}' ({chunk['file_type']}):\n{chunk['content']}"
            for chunk in context_chunks
        ])
        
        messages = [
            {
                "role": "system",
                "content": "You are a helpful AI assistant that answers questions based on provided notes and documents. Answer using ONLY information from the provided context. If the context doesn't contain enough information, say so. Cite which note the information comes from. Be concise but complete."
            },
            {
                "role": "user",
                "content": f"""Context from notes:
{context_text}

Question: {question}

Answer:"""
            }
        ]

        response = await self._client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            max_tokens=2000,
            temperature=0.7
        )
        
        return response.choices[0].message.content
    
    async def summarize_note(self, title: str, content: str, file_type: str) -> str:
        messages = [
            {
                "role": "system",
                "content": "You are a helpful AI assistant that creates concise, structured summaries of notes and documents."
            },
            {
                "role": "user",
                "content": f"""Summarize the following note. Focus on key points, main ideas, and important details.

Note Title: {title}
File Type: {file_type}

Content:
{content}

Provide a clear, structured summary with:
1. Main topic/purpose
2. Key points (3-5 bullet points)
3. Important details or conclusions

Summary:"""
            }
        ]

        response = await self._client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            max_tokens=1000,
            temperature=0.5
        )
        
        return response.choices[0].message.content
    
    async def summarize_multiple_notes(
        self, 
        notes: List[Dict[str, str]]
    ) -> str:
        notes_text = "\n\n---\n\n".join([
            f"Note: {note['title']} ({note['file_type']})\n{note['content'][:1000]}..."
            for note in notes
        ])
        
        messages = [
            {
                "role": "system",
                "content": "You are a helpful AI assistant that synthesizes information from multiple documents and identifies common themes and insights."
            },
            {
                "role": "user",
                "content": f"""Provide a comprehensive summary of these related notes. Identify common themes, relationships, and key insights.

Notes:
{notes_text}

Create a unified summary that:
1. Identifies main themes across all notes
2. Highlights connections and relationships
3. Extracts key insights
4. Notes any contradictions or different perspectives

Summary:"""
            }
        ]

        response = await self._client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            max_tokens=2000,
            temperature=0.5
        )
        
        return response.choices[0].message.content