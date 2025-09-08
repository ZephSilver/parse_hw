import requests
from bs4 import BeautifulSoup
from datetime import datetime
import fake_headers

headers_generator = fake_headers.Headers(
    os='Win',
    browser='chrome'
)

KEYWORDS = ['дизайн', 'фото', 'web', 'python']


def parse_articles():
    url = 'https://habr.com/ru/articles/'

    try:
        response = requests.get(
            url=url,
            headers=headers_generator.generate()
        )
        response.raise_for_status()

        soup = BeautifulSoup(response.text, 'lxml')

        articles = soup.find_all('article')
        found_article = []

        for article in articles:
            title_element = article.find('h2').find('a') if article.find('h2') else None
            if not title_element:
                continue

            title = title_element.text.strip()
            link = title_element.get('href')

            if link and not link.startswith('http'):
                link = 'https://habr.com' + link

            time_element = article.find('time')
            if time_element and time_element.get('datetime'):
                date_str = time_element.get('datetime')
                try:
                    date_obj = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                    date_formatted = date_obj.strftime('%Y-%m-%d %H:%M')
                except:
                    date_formatted = date_str
            else:
                date_formatted = None

            preview_text = ''

            article_text_elem = article.find('div', class_='article-formatted-body')
            if article_text_elem:
                preview_text += article_text_elem.get_text().lower() + ' '

            tags = article.find_all('a', class_='tm-article-snippet__hubs-item-link')
            for tag in tags:
                preview_text += tag.get_text().lower() + " "

            preview_text += title.lower() + ' '

            for keyword in KEYWORDS:
                if keyword.lower() in preview_text:
                    found_article.append({
                        'date' : date_formatted,
                        'title' : title,
                        'link' : link
                    })
                    break

        if found_article:
            for article in found_article:
                print(f"{article['date']} – {article['title']} – {article['link']}")
        else:
            print('Статьи по заданным ключевым словам не найдены')

    except requests.RequestException as e:
        print(f'Ошибка запроса: {e}')
    except Exception as e:
        print(f'Ошибка: {e}')


if __name__ == '__main__':
    parse_articles()
