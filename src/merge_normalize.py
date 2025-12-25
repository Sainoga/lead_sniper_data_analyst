import json
import re
from typing import Dict, List
from utils.validators import validate_inn, normalize_url, clean_text

def normalize_company(company: Dict) -> Dict:
    normalized = company.copy()
    
    inn = company.get('inn', '')
    if inn:
        normalized['inn'] = str(inn).strip()
    
    name = company.get('name', '')
    if name:
        normalized['name'] = clean_text(name)
    
    site = company.get('site', '')
    if site:
        normalized['site'] = normalize_url(site)
    
    size = company.get('support_team_size_min', 0)
    if isinstance(size, str):
        normalized['support_team_size_min'] = int(re.sub(r'\D', '', size) or 0)
    else:
        normalized['support_team_size_min'] = int(size or 0)
    
    bool_fields = [
        'has_support_email', 'has_contact_form', 'has_online_chat',
        'has_messengers', 'has_support_section', 'has_kb_or_faq',
        'mentions_24_7'
    ]
    
    for field in bool_fields:
        value = company.get(field, False)
        if isinstance(value, str):
            normalized[field] = value.lower() in ['true', '1', 'yes', 'да']
        else:
            normalized[field] = bool(value)
    
    text_fields = ['support_evidence', 'evidence_url', 'evidence_type', 'source']
    for field in text_fields:
        if field in normalized:
            normalized[field] = clean_text(str(normalized[field]))
    
    return normalized

def remove_duplicates(companies: List[Dict]) -> List[Dict]:
    unique_companies = {}
    
    for company in companies:
        inn = company.get('inn', '')
        name = company.get('name', '').lower()
        
        if inn:
            key = inn
        elif name:
            key = name
        else:
            continue
        
        if key not in unique_companies or \
           company.get('support_team_size_min', 0) > unique_companies[key].get('support_team_size_min', 0):
            unique_companies[key] = company
    
    return list(unique_companies.values())

def merge_and_normalize(companies: List[Dict]) -> List[Dict]:
    print("Нормализация данных...")
    normalized = [normalize_company(c) for c in companies]
    
    print("Удаление дубликатов...")
    deduplicated = remove_duplicates(normalized)
    
    filtered = [
        c for c in deduplicated 
        if (c.get('support_team_size_min', 0) >= 10 and
            c.get('support_evidence') and
            c.get('evidence_url') and
            c.get('inn'))
    ]
    
    filtered.sort(key=lambda x: x.get('support_team_size_min', 0), reverse=True)
    
    with open('data/intermediate/normalized_companies.json', 'w', encoding='utf-8') as f:
        json.dump(filtered, f, ensure_ascii=False, indent=2)
    
    print(f"После фильтрации осталось {len(filtered)} компаний")
    return filtered