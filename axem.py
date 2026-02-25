import requests
import sqlite3
import logging
from bs4 import BeautifulSoup

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

url = "https://edition.cnn.com"

try:
    r = requests.get(url, timeout=5)
    if r.status_code == 200:
        logging.info(f"Сайт {url} доступний")
    else:
        logging.warning(f"Сайт {url} недоступний (код {r.status_code})")
except requests.exceptions.RequestException:
    logging.error(f"Помилка з'єднання з {url}")
    exit()

html = r.text
soup = BeautifulSoup(html, "html.parser")


conn = sqlite3.connect("news.sl3")
cur = conn.cursor()


cur.execute("CREATE TABLE IF NOT EXISTS News_parser (id INTEGER PRIMARY KEY, title TEXT, link TEXT);")
conn.commit()


for header_tag in ["h1", "h2", "h3"]:
    for header in soup.find_all(header_tag):
        title = header.get_text(strip=True)
        link_tag = header.find("a")
        link = link_tag['href'] if link_tag and link_tag.has_attr('href') else url

        if link.startswith("/"):
            link = url + link
        print(f"{title} -> {link}")
        cur.execute("INSERT INTO News_parser (title, link) VALUES (?, ?)", (title, link))

conn.commit()
conn.close()