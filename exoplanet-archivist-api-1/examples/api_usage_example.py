import requests

# Natural language query example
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
response = requests.get("http://localhost:8080/api/health")
print("\nHealth Check Response:")
print(response.json())

# Basic search example
response = requests.get("http://localhost:8080/api/search?q=TRAPPIST")
print("\nBasic Search Response:")
print(response.json())