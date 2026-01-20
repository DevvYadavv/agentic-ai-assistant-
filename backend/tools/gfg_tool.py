import requests
from typing import Optional

class GFGTool:
    """GeeksforGeeks search tool for programming topics"""
    
    @staticmethod
    def search(query: str) -> dict:
        """Search GFG for programming-related queries"""
        try:
            # Using Google Custom Search for GFG
            search_query = f"{query} site:geeksforgeeks.org"
            
            # Simple web search simulation
            # In production, you'd use a proper search API
            return {
                "success": True,
                "query": query,
                "message": f"Search results for '{query}' on GeeksforGeeks",
                "suggestion": f"Visit: https://www.geeksforgeeks.org/?s={query.replace(' ', '+')}"
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    @staticmethod
    def get_code_example(topic: str) -> dict:
        """Get code examples for a topic"""
        try:
            # Simulated code examples - in production, you'd scrape or use an API
            examples = {
                "python": """
# Python Example
def hello_world():
    print("Hello, World!")
    
hello_world()
""",
                "java": """
// Java Example
public class HelloWorld {
    public static void main(String[] args) {
        System.out.println("Hello, World!");
    }
}
""",
                "javascript": """
// JavaScript Example
function helloWorld() {
    console.log("Hello, World!");
}

helloWorld();
"""
            }
            
            topic_lower = topic.lower()
            for lang, code in examples.items():
                if lang in topic_lower:
                    return {
                        "success": True,
                        "topic": topic,
                        "language": lang,
                        "code": code
                    }
            
            return {
                "success": True,
                "topic": topic,
                "message": f"For detailed examples, visit GeeksforGeeks"
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}

gfg_tool = GFGTool()