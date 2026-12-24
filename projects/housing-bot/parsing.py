import requests
import pandas as pd
from bs4 import BeautifulSoup

URL = 'https://worldpopulationreview.com/country-rankings/affordable-housing-by-country'

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
}

def get_continent_name(country_name):

    try:
        url = f"https://restcountries.com/v3.1/name/{country_name}?fullText=true"
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            return data[0].get('region', 'Unknown')
        return 'Unknown'
    except:
        return 'Unknown'

def parse_housing_data():
    response = requests.get(URL, headers=HEADERS)
    if response.status_code != 200:
        return f"❌ Ошибка. Статус код: {response.status_code}"
    
    soup = BeautifulSoup(response.text, 'html.parser')
    
    table = soup.find('table', class_= "wpr-table min-w-full border-collapse")
    if not table:
       return "❌ Таблица не найдена. Возможно, структура сайта изменилась."
    headers = [th.text.strip() for th in table.find_all('th')]

    parsed_data = []

    rows = table.find_all('tr')[1:] 
    
    for row in rows:
        cols = row.find_all(['td', 'th'])
        if len(cols) >= 5:  
            country = cols[1].text.strip()       
            ratio_str = cols[2].text.strip()     
            mortgage_str = cols[3].text.strip()  
            index_str = cols[4].text.strip()     
            
            try:
                ratio = float(ratio_str.replace(',', ''))
                mortgage_pct = float(mortgage_str.replace('%', '').replace(',', ''))
                affordability_index = float(index_str.replace(',', ''))
            except ValueError:
                continue
            
            # Добавляем вывод в терминал, чтобы видеть, что скрипт не висит
            print(f"🔍 Запрашиваем континент для страны: {country}...")
            
            continent = get_continent_name(country)
            parsed_data.append({
                'континент': continent,
                'страна': country,
                'ratio': ratio,
                '%': mortgage_pct,
                'index': affordability_index
            })

    df = pd.DataFrame(parsed_data)
    
    csv_filename = 'housing_data.csv'
    df.to_csv(csv_filename, index=False, encoding='utf-8')
    return f"Парсинг завершен! Собрано {len(df)} записей."

if __name__ == '__main__':
    parse_housing_data()