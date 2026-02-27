import os
import json
from fpdf import FPDF
from datetime import datetime

def export_to_jira_json(prd_content: str, project_key: str = "PROJ") -> dict:
    """
    Export PRD as Jira-compatible JSON
    """
    # Parse user stories from PRD
    import re
    pattern = r'\*\*US-(\d+)\*\*: (.+?)(?=\*\*US-|\n##|\Z)'
    matches = re.findall(pattern, prd_content, re.DOTALL)
    
    stories = []
    for story_id, content in matches:
        lines = content.strip().split('\n')
        summary = lines[0]
        
        # Extract priority
        priority_match = re.search(r'\*\*Priority:\*\* (\w+)', content)
        priority = priority_match.group(1) if priority_match else 'Medium'
        
        stories.append({
            "fields": {
                "project": {"key": project_key},
                "summary": summary,
                "description": content.strip(),
                "issuetype": {"name": "Story"},
                "priority": {"name": priority.capitalize()}
            }
        })
    
    return {
        "epic": {
            "fields": {
                "project": {"key": project_key},
                "summary": "New Feature Implementation",
                "description": "Auto-generated from ProductFlow AI",
                "issuetype": {"name": "Epic"}
            }
        },
        "stories": stories
    }

def export_to_pdf(prd_content: str, output_path: str):
    """
    Export PRD as PDF
    """
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    
    # Split content into lines
    for line in prd_content.split('\n'):
        # Handle headings
        if line.startswith('# '):
            pdf.set_font("Arial", 'B', 16)
            pdf.cell(0, 10, line[2:], ln=True)
            pdf.set_font("Arial", size=12)
        elif line.startswith('## '):
            pdf.set_font("Arial", 'B', 14)
            pdf.cell(0, 8, line[3:], ln=True)
            pdf.set_font("Arial", size=12)
        elif line.startswith('### '):
            pdf.set_font("Arial", 'B', 12)
            pdf.cell(0, 6, line[4:], ln=True)
            pdf.set_font("Arial", size=12)
        else:
            # Regular text
            if line.strip():
                pdf.multi_cell(0, 5, line)
    
    pdf.output(output_path)
    return output_path

def save_to_file(content: str, filename: str, directory: str = "./exports") -> str:
    """
    Save content to file
    """
    os.makedirs(directory, exist_ok=True)
    filepath = os.path.join(directory, filename)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    
    return filepath