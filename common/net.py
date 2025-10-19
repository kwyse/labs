import requests as rq

from common import cache as ca


def read_html(url: str, cache_key: str) -> str:
    cached_file_name = f"{cache_key}.html"
    cached_html = ca.read(cached_file_name)
    if cached_html:
        return cached_html

    res = rq.get(
        url,
        headers={
            "Accept": "text/html",
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
        },
    )

    if res.status_code != 200:
        raise Exception(
            f"Unable to read HTML, URL: {url}, response_code: {res.status_code}, response_body: {res.text}"
        )

    html = res.text
    ca.write(cached_file_name, html)
    return html
