import re
from urllib.parse import urlparse

def validate_inn(inn: str) -> bool:
    inn = str(inn).strip()
    if not inn.isdigit():
        return False
    if len(inn) not in [10, 12]:
        return False
    return True

def normalize_url(url: str) -> str:
    if not url:
        return ''
    
    url = url.strip()
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    
    if url.endswith('/'):
        url = url[:-1]
    
    return url

def clean_text(text: str) -> str:
    if not text:
        return ''
    
    text = ' '.join(text.split())
    
    text = re.sub(r'[^\w\s\-.,:;!?@()/\\]', '', text)
    
    return text.strip()