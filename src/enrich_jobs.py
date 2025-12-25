import requests
import json
import time
from typing import Dict, List
import config

def search_support_vacancies(company_name: str) -> List[Dict]:
    vacancies = []
    try:
        params = {
            'text': f'{company_name} {config.sources["hh"]["search_text"]}',
            'per_page': config.sources["hh"]["per_page"],
            'area': 113,  # Россия
            'only_with_salary': False
        }
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'HH-User-Agent': 'DataCollection/1.0'
        }
        
        response = requests.get(
            config.sources["hh"]["url"],
            params=params,
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            vacancies = data.get('items', [])
        
        time.sleep(0.1)  
        
    except Exception as e:
        print(f"Ошибка при поиске вакансий для {company_name}: {e}")
    
    return vacancies

def extract_support_evidence(vacancies: List[Dict]) -> Dict:
    if not vacancies:
        return {}
    
    evidence = {
        'vacancy_count': len(vacancies),
        'team_size_mentions': [],
        'evidence_texts': []
    }
    
    support_keywords = ['поддерж', 'helpdesk', 'контакт-центр', 'оператор', 'специалист']
    
    for vacancy in vacancies[:10]: 
        name = vacancy.get('name', '').lower()
        snippet = vacancy.get('snippet', {}).get('requirement', '').lower()
        
        if any(keyword in name or keyword in snippet for keyword in support_keywords):
            for pattern in config.keywords['team_size_patterns']:
                import re
                text = f"{name} {snippet}"
                matches = re.findall(fr'(\d+)[^\d]*{pattern}', text, re.IGNORECASE)
                if matches:
                    numbers = [int(m) for m in matches]
                    max_size = max(numbers)
                    if max_size >= 10:
                        evidence['team_size_mentions'].append(max_size)
                        evidence['evidence_texts'].append(
                            f"В вакансии '{vacancy.get('name')}' указано: {max_size} {pattern}"
                        )
    
    return evidence

def enrich_companies_from_jobs(companies: List[Dict]) -> List[Dict]:
    enriched = []
    
    for i, company in enumerate(companies):
        print(f"Поиск вакансий {i+1}/{len(companies)}: {company.get('name', 'Unknown')}")
        
        if company.get('support_team_size_min', 0) >= 10:
            enriched.append(company)
            continue
        
        vacancies = search_support_vacancies(company.get('name', ''))
        evidence = extract_support_evidence(vacancies)
        
        if evidence.get('team_size_mentions'):
            max_size = max(evidence['team_size_mentions'])
            if max_size >= 10:
                company['support_team_size_min'] = max_size
                company['support_evidence'] = evidence['evidence_texts'][0]
                company['evidence_url'] = vacancies[0].get('alternate_url', '')
                company['evidence_type'] = 'jobs'
        
        elif evidence.get('vacancy_count', 0) >= config.rules['min_vacancies_for_estimation']:
            estimated_size = evidence['vacancy_count'] * config.rules['level_b_multiplier']
            if estimated_size >= 10:
                company['support_team_size_min'] = estimated_size
                company['support_evidence'] = (
                    f"Открыто {evidence['vacancy_count']} вакансий поддержки, "
                    f"оценка команды: {estimated_size} человек"
                )
                company['evidence_url'] = f"https://hh.ru/search/vacancy?text={company.get('name')}"
                company['evidence_type'] = 'jobs'
        
        elif (company.get('mentions_24_7') and 
              (company.get('has_online_chat') or company.get('has_support_email'))):
            company['support_team_size_min'] = 10
            company['support_evidence'] = (
                "Поддержка 24/7 + несколько каналов связи → минимум 10 человек"
            )
            company['evidence_url'] = company.get('site', '')
            company['evidence_type'] = 'site'
        
        enriched.append(company)
    
    with open('data/raw/hh_vacancies.json', 'w', encoding='utf-8') as f:
        json.dump(enriched, f, ensure_ascii=False, indent=2)
    
    return enriched