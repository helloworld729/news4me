import requests
from bs4 import BeautifulSoup

r = requests.get('https://www.qbitai.com/', headers={'User-Agent': 'Mozilla/5.0'})
soup = BeautifulSoup(r.text, 'html.parser')

all_links = soup.find_all('a', href=True)
article_links = [a for a in all_links if '/202' in a.get('href', '')]

print(f'找到 {len(article_links)} 个包含/202的链接')
print('\n检查前20个链接的标题:')

seen_urls = set()
valid_count = 0

for i, link in enumerate(article_links, 1):
    url = link['href']
    if url in seen_urls:
        continue
    seen_urls.add(url)

    title = link.get_text(strip=True)
    print(f'\n{i}. 标题长度: {len(title)} | "{title[:50]}"')
    print(f'   URL: {url}')

    # 如果标题为空或太短，尝试从父容器找
    if not title or len(title) < 5:
        parent = link.find_parent(['article', 'div', 'li'])
        if parent:
            h_tag = parent.find(['h1', 'h2', 'h3', 'h4'])
            if h_tag:
                alt_title = h_tag.get_text(strip=True)
                print(f'   备选标题: "{alt_title}"')
                if len(alt_title) >= 5:
                    title = alt_title

    if title and len(title) >= 5:
        valid_count += 1

    if valid_count >= 15:
        break

print(f'\n有效文章数: {valid_count}')

