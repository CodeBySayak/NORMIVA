import time
import json
from services.web_search import search_web
import re

# Simple in-memory cache for verification
_VERIFICATION_CACHE = {}

def verify_standard(is_number: str, title: str = ""):
    """
    Verify if a standard exists and is supported by an authoritative BIS source.
    Returns:
    {
        "status": "VERIFIED" | "PARTIALLY_VERIFIED" | "UNVERIFIED",
        "source": {
            "type": "BIS_OFFICIAL" | "GOVERNMENT" | "NONE",
            "url": "..."
        },
        "verified_at": timestamp,
        "is_number": "...",
        "title": "..."
    }
    """
    cache_key = is_number.strip().upper()
    if cache_key in _VERIFICATION_CACHE:
        return _VERIFICATION_CACHE[cache_key]

    # Clean up the IS number for better searching
    # Often formatted as IS XXXX:YYYY or IS XXXX (Part Y):YYYY
    search_query = f'site:bis.gov.in OR site:standards.bis.gov.in "{cache_key}"'
    
    # Try searching
    results = search_web(search_query, max_results=3)
    
    status = "UNVERIFIED"
    source_type = "NONE"
    source_url = None
    matched_title = title

    if results:
        # Check if any result is from an official domain and mentions the IS number
        for res in results:
            domain = res.get("domain", "")
            snippet = res.get("snippet", "")
            res_title = res.get("title", "")
            
            if "bis.gov.in" in domain:
                status = "VERIFIED"
                source_type = "BIS_OFFICIAL"
                source_url = res.get("url")
                
                # Check for newer version if year is present
                # IS XXXX:YYYY -> we can check if the result mentions a different year
                match = re.search(r'IS\s+\d+:\d{4}', res_title + " " + snippet, re.IGNORECASE)
                if match:
                    found_is = match.group(0).upper()
                    if found_is != cache_key and cache_key.startswith(found_is.split(":")[0]):
                        # Found a potentially newer/different revision
                        matched_title = res_title # Update title to the one from web
                        
                break

    if status == "UNVERIFIED":
        # Fallback to general gov.in check
        fallback_query = f'site:gov.in "{cache_key}"'
        fallback_results = search_web(fallback_query, max_results=3)
        if fallback_results:
            for res in fallback_results:
                domain = res.get("domain", "")
                if "gov.in" in domain:
                    status = "PARTIALLY_VERIFIED"
                    source_type = "GOVERNMENT"
                    source_url = res.get("url")
                    break

    result = {
        "status": status,
        "source": {
            "type": source_type,
            "url": source_url
        },
        "verified_at": time.time(),
        "is_number": cache_key,
        "title": matched_title
    }
    
    _VERIFICATION_CACHE[cache_key] = result
    return result

if __name__ == "__main__":
    # Test
    print(verify_standard("IS 542:2018", "Coconut Oil - Specification"))
    print(verify_standard("IS 999999", "Fake Standard"))
