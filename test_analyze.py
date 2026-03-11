import requests
from bs4 import BeautifulSoup

r = requests.get('https://www.qbitai.com/', headers={'User-Agent': 'Mozilla/5.0'})
soup = BeautifulSoup(r.text, 'html.parser')

h2s = soup.find_all('h2')
h3s = soup.find_all('h3')
print(f'h2标签: {len(h2s)} 个')
print(f'h3标签: {len(h3s)} 个')
print(f'总计: {len(h2s) + len(h3s)} 个')

print('\n查找所有带href的a标签（包含/202的文章链接）:')
links = soup.find_all('a', href=True)
article_links = [a for a in links if '/202' in a.get('href', '')]
print(f'包含/202的链接: {len(article_links)} 个')

# 去重
seen_urls = set()
unique_articles = []
for link in article_links:
    url = link['href']
    if url not in seen_urls:
        seen_urls.add(url)
        title = link.get_text(strip=True)
        if title and len(title) > 5:
            unique_articles.append({'title': title, 'url': url})

print(f'去重后的文章: {len(unique_articles)} 个')
print('\n前15篇文章:')
for i, article in enumerate(unique_articles[:15], 1):
    print(f'{i}. {article["title"][:60]}')
    print(f'   {article["url"]}')

