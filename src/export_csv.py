import csv
import pandas as pd
from typing import List, Dict
from datetime import datetime

def export_to_csv(companies: List[Dict]) -> str:
    if not companies:
        print("Нет данных для экспорта")
        return ""
    
    csv_data = []
    
    for company in companies:
        row = {
            'inn': company.get('inn', ''),
            'name': company.get('name', ''),
            'site': company.get('site', ''),
            'support_team_size_min': company.get('support_team_size_min', 0),
            'support_evidence': company.get('support_evidence', ''),
            'evidence_url': company.get('evidence_url', ''),
            'evidence_type': company.get('evidence_type', ''),
            'source': company.get('source', 'rusprofile'),
            'has_support_email': 1 if company.get('has_support_email') else 0,
            'has_contact_form': 1 if company.get('has_contact_form') else 0,
            'has_online_chat': 1 if company.get('has_online_chat') else 0,
            'has_messengers': 1 if company.get('has_messengers') else 0,
            'has_support_section': 1 if company.get('has_support_section') else 0,
            'has_kb_or_faq': 1 if company.get('has_kb_or_faq') else 0,
            'mentions_24_7': 1 if company.get('mentions_24_7') else 0,
            'support_email': company.get('support_email', ''),
            'support_url': company.get('support_url', ''),
            'kb_url': company.get('kb_url', ''),
            'chat_vendor': company.get('chat_vendor', ''),
            'revenue': company.get('revenue', ''),
            'employees': company.get('employees', ''),
            'okved_main': company.get('okved_main', '')
        }
        csv_data.append(row)
    
    df = pd.DataFrame(csv_data)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"data/companies_{timestamp}.csv"
    
    df.to_csv(filename, index=False, encoding='utf-8-sig')
    df.to_csv('data/companies.csv', index=False, encoding='utf-8-sig')
    
    # Статистика
    print("\n Статистика экспорта:")
    print(f"Всего компаний: {len(df)}")
    print(f"С поддержкой email: {df['has_support_email'].sum()}")
    print(f"С онлайн чатом: {df['has_online_chat'].sum()}")
    print(f"С разделом поддержки: {df['has_support_section'].sum()}")
    print(f"С FAQ: {df['has_kb_or_faq'].sum()}")
    print(f"Круглосуточно: {df['mentions_24_7'].sum()}")
    
    return filename