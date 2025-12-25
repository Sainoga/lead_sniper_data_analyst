import re
import requests
import time
from typing import Dict, List
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import config

def parse_website(company: Dict) -> Dict:
    url = company.get('site')
    if not url:
        return company
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        text = soup.get_text().lower()
        
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)
        support_emails = [e for e in emails if any(kw in e.lower() for kw in config.keywords['support_emails'])]
        
        company['has_support_email'] = bool(support_emails)
        company['has_contact_form'] = bool(soup.find_all('form'))
        company['has_online_chat'] = bool(soup.find_all('div', class_=re.compile(r'chat|widget', re.I)))
        company['has_messengers'] = bool(re.search(r'telegram|whatsapp|viber', text, re.I))
        
        support_links = []
        for link in soup.find_all('a', href=True):
            link_text = link.get_text().lower()
            href = link['href'].lower()
            if any(keyword in link_text or keyword in href for keyword in config.keywords['support_sections']):
                support_links.append(urljoin(url, link['href']))
        
        company['has_support_section'] = bool(support_links)
        if support_links:
            company['support_url'] = support_links[0]
        
        faq_links = []
        for link in soup.find_all('a', href=True):
            link_text = link.get_text().lower()
            href = link['href'].lower()
            if any(keyword in link_text or keyword in href for keyword in config.keywords['faq_keywords']):
                faq_links.append(urljoin(url, link['href']))
        
        company['has_kb_or_faq'] = bool(faq_links)
        if faq_links:
            company['kb_url'] = faq_links[0]
        
        company['mentions_24_7'] = any(
            re.search(pattern, text, re.IGNORECASE) 
            for pattern in config.keywords['hours_24_7']
        )
        
        for pattern in config.keywords['team_size_patterns']:
            regex = fr'(\d+)[^\d]*{pattern}'
            matches = re.findall(regex, text, re.IGNORECASE)
            if matches:
                numbers = [int(m) for m in matches]
                max_size = max(numbers)
                if max_size >= 10:
                    company['support_team_size_min'] = max_size
                    company['support_evidence'] = f"На сайте указано: {max_size} {pattern}"
                    company['evidence_url'] = url
                    company['evidence_type'] = 'site'
                    break
        
    except Exception as e:
        print(f"Ошибка при парсинге {url}: {e}")
    
    time.sleep(2)  
    return company

def enrich_companies_from_sites(companies: List[Dict]) -> List[Dict]:
    enriched = []
    for i, company in enumerate(companies):
        print(f"Парсинг сайта {i+1}/{len(companies)}: {company.get('name', 'Unknown')}")
        enriched_company = parse_website(company)
        enriched.append(enriched_company)
    
    with open('data/raw/parsed_sites.json', 'w', encoding='utf-8') as f:
        json.dump(enriched, f, ensure_ascii=False, indent=2)
    
    return enriched