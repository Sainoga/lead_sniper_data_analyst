import re
from bs4 import BeautifulSoup

def parse_rusprofile_page(html: str) -> list:
    companies = []
    soup = BeautifulSoup(html, 'html.parser')
    
    company_cards = soup.find_all('div', class_='company-item')
    
    for card in company_cards[:50]:  
        try:
            name_elem = card.find('a', class_='company-name')
            inn_elem = card.find('span', class_='inn')
            
            if name_elem and inn_elem:
                company = {
                    'name': name_elem.text.strip(),
                    'inn': re.sub(r'\D', '', inn_elem.text),
                    'source': 'rusprofile'
                }
                
                site_elem = card.find('a', href=re.compile(r'http'))
                if site_elem:
                    company['site'] = site_elem.get('href', '').strip()
                
                companies.append(company)
        except:
            continue
    
    return companies