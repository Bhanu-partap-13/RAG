import os
import json
import pandas as pd
from pypdf import PdfReader
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

CORPUS_DIR = "./corpus"
PLAYBOOK_DIR = "./playbook"

def read_file_content(filepath):
    ext = os.path.splitext(filepath)[1].lower()
    try:
        if ext == ".txt":
            with open(filepath, 'r', encoding='utf-8') as f:
                return f.read()
        elif ext == ".pdf":
            reader = PdfReader(filepath)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text
        elif ext == ".csv":
            df = pd.read_csv(filepath)
            return df.to_string(index=False)
        elif ext == ".xlsx":
            df = pd.read_excel(filepath)
            return df.to_string(index=False)
        else:
            return ""
    except Exception as e:
        print(f"Error reading {filepath}: {e}")
        return ""

def load_corpus():
    corpus_texts = []
    for root, dirs, files in os.walk(CORPUS_DIR):
        for file in files:
            filepath = os.path.join(root, file)
            content = read_file_content(filepath)
            if content:
                # Add file name as a marker for citations
                corpus_texts.append(f"--- FILE: {file} ---\n{content}\n")
    return "\n".join(corpus_texts)

def generate_playbook():
    print("Loading corpus...")
    corpus_text = load_corpus()
    
    print("Connecting to AI to generate playbook...")
    client = OpenAI(
        api_key=os.environ.get("LITMUS_AI_API_KEY"),
        base_url=os.environ.get("LITMUS_AI_BASE_URL")
    )
    
    prompt = f"""
    You are an expert legal AI assistant. Your task is to analyze the following corpus of a firm's legal documents (standard forms, executed agreements, redlines, memos, approvals log, and an old clause matrix) and create a comprehensive negotiation playbook.
    
    The playbook must detail how this firm actually negotiates, clause by clause. Identify:
    1. The starting position (what is in their standard form).
    2. Fallbacks they have actually accepted (look at executed deals, redlines, and memos).
    3. Terms they never sign or always reject.
    4. Who signs off on what (deviation approvals).
    
    You must provide concrete citations to the filenames (e.g., 'approvals_log.csv', 'memo_2024_governing_law_position.txt', 'Bluepine_MSA_executed_2022.pdf') for every rule or position you extract.
    
    Output the playbook as a valid JSON object with the following schema:
    {{
        "clauses": [
            {{
                "topic": "Clause Topic (e.g., Limitation of Liability, Governing Law)",
                "starting_position": "Description of starting position",
                "accepted_fallbacks": ["fallback 1", "fallback 2"],
                "never_accept": ["never accept 1"],
                "approval_requirements": "details on who must approve deviations",
                "citations": ["file1.txt", "file2.pdf"]
            }}
        ]
    }}
    
    Here is the corpus:
    {corpus_text}
    """
    
    response = client.chat.completions.create(
        model="gpt-4o", # Replace with whatever model is available on the Litmus endpoint if it requires a specific one, or just gpt-4o as default
        messages=[
            {"role": "system", "content": "You are a legal AI assistant. Always output valid JSON."},
            {"role": "user", "content": prompt}
        ],
        response_format={ "type": "json_object" }
    )
    
    playbook_json = response.choices[0].message.content
    
    os.makedirs(PLAYBOOK_DIR, exist_ok=True)
    with open(os.path.join(PLAYBOOK_DIR, "playbook.json"), "w", encoding="utf-8") as f:
        f.write(playbook_json)
        
    print("Playbook generated successfully.")

if __name__ == "__main__":
    generate_playbook()
