"""Debug Facebook Token"""
import requests

# Your token from .env
token = "EAANRGNqiNDwBRCGjJjnA2tbumroZCZAZAKbCZC0vfFk7Vm29hjxxNWRpNVt1fsibNFiWrJs9ezYQp7bDRVDmh2vjhbswubwZAFvJs6SObxEWjkt7ZCC0w5aHSFDx75bIkflwUxzGwWmxvGh4KGbCi6GPKXZBxmytSlDAElFD2ZCeQdynpULyMg2cMCeCiKfHhLBM9onDeoXDhTAPiQoTXonZA9P1J9s2ALouDEyqAoUqdQewZAhdZALgF44PtKMoLVGGXy5cvgZBw6qWBfyRWZBnGQrZCc"

print("=== Testing Facebook Token ===\n")

# Test 1: Check token info
print("1. Checking token validity...")
url = f'https://graph.facebook.com/v19.0/me?access_token={token}'
response = requests.get(url)
result = response.json()
print(f"   Response: {result}\n")

# Test 2: Get pages
print("2. Getting pages...")
url = f'https://graph.facebook.com/v19.0/me/accounts?access_token={token}'
response = requests.get(url)
result = response.json()
print(f"   Response: {result}\n")

# Test 3: Try direct page access
print("3. Trying page ID 122103699351024449...")
url = f'https://graph.facebook.com/v19.0/122103699351024449?access_token={token}'
response = requests.get(url)
result = response.json()
print(f"   Response: {result}\n")
