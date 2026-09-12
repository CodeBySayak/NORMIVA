from duckduckgo_search import DDGS
from urllib.parse import urlparse
import time

def search_web(query: str, max_results: int = 5):
    """
    Search the web using DuckDuckGo (free, no API key).
    Returns structured results:
    {
        "title": "...",
        "url": "...",
        "snippet": "...",
        "domain": "..."
    }
    """
    try:
        results = []
        # Add a small delay to avoid aggressive rate limiting if called rapidly
        time.sleep(0.5)
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=max_results):
                url = r.get("href", "")
                parsed_url = urlparse(url)
                domain = parsed_url.netloc
                
                results.append({
                    "title": r.get("title", ""),
                    "url": url,
                    "snippet": r.get("body", ""),
                    "domain": domain
                })
        return results
    except Exception as e:
        print(f"Web search error: {e}")
        return []

if __name__ == "__main__":
    # Test search
    res = search_web("site:bis.gov.in coconut oil BIS standard")
    for r in res:
        print(r)
