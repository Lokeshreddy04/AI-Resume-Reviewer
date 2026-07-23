from docx import Document
from pathlib import Path
import requests

path = Path('sample_resume.docx')
doc = Document()
doc.add_heading('Alex Morgan', level=1)
doc.add_paragraph('Data Scientist | Python | ML | NLP')
doc.add_paragraph('Professional Summary')
doc.add_paragraph('Results-driven data scientist with 3+ years of experience building machine learning systems, developing Python APIs, and deploying analytics solutions. Skilled in Python, SQL, scikit-learn, and cloud environments.')
doc.add_paragraph('Experience')
doc.add_paragraph('Senior Data Analyst, Acme Analytics (2022-Present)')
doc.add_paragraph('- Built Python-based ETL pipelines to process customer data at scale.')
doc.add_paragraph('- Developed machine learning models for churn prediction and recommendation systems.')
doc.add_paragraph('- Improved model accuracy by 18% through feature engineering and hyperparameter tuning.')
doc.save(path)
print(path.exists(), path)
with open(path, 'rb') as fh:
    files = {'file': ('sample_resume.docx', fh.read(), 'application/vnd.openxmlformats-officedocument.wordprocessingml.document')}
resp = requests.post('http://127.0.0.1:8000/review', files=files, data={'job_description': 'Data Scientist role with Python, SQL, ML, APIs, AWS, and model deployment experience.'}, timeout=120)
print('status', resp.status_code)
print(resp.text)
