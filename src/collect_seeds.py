import json
import requests
import time
from typing import List, Dict
from utils.parsers import parse_rusprofile_page
from utils.validators import validate_inn
import config

def get_companies_from_rusprofile() -> List[Dict]:
    companies = []
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    for category in config.sources['rusprofile']['categories']:
        url = f"{config.sources['rusprofile']['url']}/codes/{category}"
        try:
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            page_companies = parse_rusprofile_page(response.text)
            companies.extend(page_companies)
            time.sleep(1) 
        except Exception as e:
            print(f"Ошибка при получении категории {category}: {e}")
    
    return companies[:config.sources['rusprofile']['limit']]

def get_companies_from_saas_list() -> List[Dict]:

    saas_companies = [
        {
            'inn': '7736050003',
            'name': 'Яндекс',
            'site': 'https://yandex.ru',
            'source': 'custom_list'
        },
        {
            'inn': '7707033414',
            'name': 'Сбер',
            'site': 'https://sber.ru',
            'source': 'custom_list'
        },

    ]
    return saas_companies

def collect_initial_companies() -> List[Dict]:

    print("Сбор данных из Rusprofile...")
    rusprofile_companies = get_companies_from_rusprofile()
    
    print("Добавление целевых SaaS компаний...")
    saas_companies = get_companies_from_saas_list()
    

    all_companies = {}
    for company in rusprofile_companies + saas_companies:
        inn = company.get('inn')
        if inn and validate_inn(inn):
            all_companies[inn] = company
    

    with open('data/raw/rusprofile_companies.json', 'w', encoding='utf-8') as f:
        json.dump(list(all_companies.values()), f, ensure_ascii=False, indent=2)
    
    return list(all_companies.values())