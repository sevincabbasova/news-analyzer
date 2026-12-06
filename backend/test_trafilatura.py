import trafilatura

url = "https://news.milli.az/world/1349333.html"

downloaded = trafilatura.fetch_url(url)

if downloaded:
    article_text = trafilatura.extract(downloaded)

    if article_text:
        print(article_text)
    else:
        print("Məqalə mətni çıxarılmadı.")
else:
    print("Səhifə yüklənmədi.")