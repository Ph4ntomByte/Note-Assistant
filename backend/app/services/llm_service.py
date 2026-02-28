from typing import List, Dict

class LLMService:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(LLMService, cls).__new__(cls)
        return cls._instance
    
    async def answer_question(
        self, 
        question: str, 
        context_chunks: List[Dict[str, str]]
    ) -> str:
        if not context_chunks:
            return "I couldn't find relevant information to answer this question."
        
        answer_parts = []
        answer_parts.append(f"Based on your notes, here's what I found:\n")
        
        for i, chunk in enumerate(context_chunks[:3], 1):
            answer_parts.append(f"\n{i}. From '{chunk['title']}':")
            answer_parts.append(f"   {chunk['content'][:200]}...")
        
        return "\n".join(answer_parts)
    
    async def summarize_note(self, title: str, content: str, file_type: str) -> str:
        lines = content.split('\n')
        non_empty_lines = [l.strip() for l in lines if l.strip()]
        
        summary_parts = []
        summary_parts.append(f"**Summary of '{title}'**\n")
        summary_parts.append(f"**File Type**: {file_type.upper()}\n")
        summary_parts.append(f"**Content Overview**:")
        
        if len(non_empty_lines) > 5:
            summary_parts.append(f"- First section: {non_empty_lines[0][:100]}...")
            summary_parts.append(f"- Key content: {non_empty_lines[len(non_empty_lines)//2][:100]}...")
            summary_parts.append(f"- Final section: {non_empty_lines[-1][:100]}...")
        else:
            for line in non_empty_lines[:3]:
                summary_parts.append(f"- {line[:150]}...")
        
        summary_parts.append(f"\n**Total Length**: {len(content)} characters")
        
        return "\n".join(summary_parts)
    
    async def summarize_multiple_notes(
        self, 
        notes: List[Dict[str, str]]
    ) -> str:
        summary_parts = []
        summary_parts.append(f"**Summary of {len(notes)} Notes**\n")
        
        for i, note in enumerate(notes, 1):
            summary_parts.append(f"\n{i}. **{note['title']}** ({note['file_type'].upper()})")
            lines = [l.strip() for l in note['content'].split('\n') if l.strip()]
            if lines:
                summary_parts.append(f"   - {lines[0][:150]}...")
        
        return "\n".join(summary_parts)