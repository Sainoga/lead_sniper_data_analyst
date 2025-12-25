import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.collect_seeds import collect_initial_companies
from src.enrich_sites import enrich_companies_from_sites
from src.enrich_jobs import enrich_companies_from_jobs
from src.merge_normalize import merge_and_normalize
from src.export_csv import export_to_csv
from utils.helpers import setup_logging, measure_time

@measure_time
def main():
    
    print("Запуск пайплайна сбора данных о компаниях")
    
    print("Этап 1: Сбор первичного списка компаний...")
    companies = collect_initial_companies()
    print(f"Собрано {len(companies)} компаний")
    
    print("Этап 2: Парсинг сайтов и сбор признаков поддержки...")
    companies = enrich_companies_from_sites(companies)
    
    print("Этап 3: Поиск данных о вакансиях поддержки...")
    companies = enrich_companies_from_jobs(companies)
    
    print("Этап 4: Очистка и нормализация данных...")
    companies = merge_and_normalize(companies)

    print("Этап 5: Экспорт в CSV...")
    result_path = export_to_csv(companies)
    
    print(f"\n Готово! Результаты сохранены в {result_path}")
    print(f"Итоговое количество компаний: {len(companies)}")
    

    filtered = [c for c in companies if c.get('support_team_size_min', 0) >= 10]
    print(f"Компаний с поддержкой 10+: {len(filtered)}")

if __name__ == "__main__":
    main()