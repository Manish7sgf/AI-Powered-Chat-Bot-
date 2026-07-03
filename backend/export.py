"""
Export utilities for conversation history
Supports PDF, Markdown, Word, and plain text formats
"""
import json
from datetime import datetime
from typing import List, Dict
from io import BytesIO

try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
    from reportlab.lib.units import inch
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False

try:
    from docx import Document
    from docx.shared import Pt, Inches, RGBColor
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False


class ExportManager:
    """Handles conversation export in multiple formats."""
    
    @staticmethod
    def export_as_markdown(history: List[Dict], title: str = "IndiAI Conversation") -> str:
        """Export conversation as Markdown."""
        lines = [f"# {title}\n"]
        lines.append(f"*Exported on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n")
        lines.append("---\n")
        
        for msg in history:
            role = msg['role']
            content = msg['content']
            lines.append(f"\n**{role}:**\n")
            lines.append(f"{content}\n")
        
        return "\n".join(lines)
    
    @staticmethod
    def export_as_text(history: List[Dict], title: str = "IndiAI Conversation") -> str:
        """Export conversation as plain text."""
        lines = [title]
        lines.append("=" * len(title))
        lines.append(f"Exported: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        lines.append("-" * 60 + "\n")
        
        for msg in history:
            role = msg['role']
            content = msg['content']
            lines.append(f"\n{role}:")
            lines.append(content)
            lines.append("-" * 40)
        
        return "\n".join(lines)
    
    @staticmethod
    def export_as_json(history: List[Dict]) -> str:
        """Export conversation as JSON."""
        export_data = {
            "title": "IndiAI Conversation",
            "exported_at": datetime.now().isoformat(),
            "message_count": len(history),
            "messages": history
        }
        return json.dumps(export_data, indent=2)
    
    @staticmethod
    def export_as_pdf(history: List[Dict], title: str = "IndiAI Conversation") -> BytesIO:
        """Export conversation as PDF (requires reportlab)."""
        if not REPORTLAB_AVAILABLE:
            raise ImportError("reportlab is required for PDF export. Install with: pip install reportlab")
        
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        story = []
        
        # Styles
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=16,
            textColor=RGBColor(80, 150, 200),
            spaceAfter=10
        )
        role_style = ParagraphStyle(
            'RoleStyle',
            parent=styles['Normal'],
            fontSize=11,
            textColor=RGBColor(50, 50, 50),
            spaceAfter=5,
            fontName='Helvetica-Bold'
        )
        
        # Add title
        story.append(Paragraph(title, title_style))
        story.append(Paragraph(f"Exported: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
        story.append(Spacer(1, 0.3 * inch))
        
        # Add messages
        for i, msg in enumerate(history):
            story.append(Paragraph(f"{msg['role']}:", role_style))
            story.append(Paragraph(msg['content'], styles['Normal']))
            story.append(Spacer(1, 0.2 * inch))
            
            # Page break every 10 messages
            if (i + 1) % 10 == 0:
                story.append(PageBreak())
        
        doc.build(story)
        buffer.seek(0)
        return buffer
    
    @staticmethod
    def export_as_docx(history: List[Dict], title: str = "IndiAI Conversation") -> BytesIO:
        """Export conversation as Word document (requires python-docx)."""
        if not DOCX_AVAILABLE:
            raise ImportError("python-docx is required for Word export. Install with: pip install python-docx")
        
        doc = Document()
        
        # Add title
        title_para = doc.add_heading(title, level=1)
        title_para.style = 'Heading 1'
        
        # Add export info
        doc.add_paragraph(f"Exported: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        doc.add_paragraph("")  # Blank line
        
        # Add messages
        for msg in history:
            role = msg['role']
            content = msg['content']
            
            # Add role as bold paragraph
            p = doc.add_paragraph()
            run = p.add_run(f"{role}: ")
            run.bold = True
            run.font.size = Pt(11)
            
            # Add content
            doc.add_paragraph(content, style='Normal')
            doc.add_paragraph("")  # Blank line
        
        # Save to bytes
        buffer = BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        return buffer
