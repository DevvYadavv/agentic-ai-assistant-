import requests
from typing import Optional

class WikipediaTool:
    """Wikipedia search and retrieval tool"""
    
    @staticmethod
    def search(query: str, limit: int = 3) -> dict:
        """Search Wikipedia for a query"""
        try:
            search_url = "https://en.wikipedia.org/w/api.php"
            search_params = {
                "action": "opensearch",
                "search": query,
                "limit": limit,
                "format": "json"
            }
            
            response = requests.get(search_url, params=search_params, timeout=10)
            results = response.json()
            
            if len(results) > 1 and results[1]:
                return {
                    "success": True,
                    "titles": results[1],
                    "descriptions": results[2],
                    "urls": results[3]
                }
            else:
                return {"success": False, "error": "No results found"}
                
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def get_summary(title: str) -> dict:
        """Get Wikipedia page summary"""
        try:
            url = "https://en.wikipedia.org/w/api.php"
            params = {
                "action": "query",
                "format": "json",
                "titles": title,
                "prop": "extracts",
                "exintro": True,
                "explaintext": True,
            }
            
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            pages = data.get("query", {}).get("pages", {})
            
            for page_id, page_data in pages.items():
                if "extract" in page_data:
                    return {
                        "success": True,
                        "title": page_data.get("title", ""),
                        "summary": page_data.get("extract", "")
                    }
            
            return {"success": False, "error": "No summary found"}
            
        except Exception as e:
            return {"success": False, "error": str(e)}

wikipedia_tool = WikipediaTool()