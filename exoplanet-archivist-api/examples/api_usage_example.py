import requests

# Natural language query example
def natural_language_query():
    response = requests.post(
        "http://localhost:8080/api/query",
        json={
            "query": "Find rocky planets with potential for life",
            "user_id": "user123"
        }
    )
    print("Natural Language Query Response:")
    print(response.json())

# Health check example
def health_check():
    response = requests.get("http://localhost:8080/api/health")
    print("Health Check Response:")
    print(response.json())

# Basic search example
def basic_search():
    response = requests.get("http://localhost:8080/api/search?q=TRAPPIST")
    print("Basic Search Response:")
    print(response.json())

if __name__ == "__main__":
    natural_language_query()
    health_check()
    basic_search()