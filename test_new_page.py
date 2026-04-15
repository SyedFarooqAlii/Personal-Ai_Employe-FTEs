"""Test New Page ID"""
import requests

token = "EAANRGNqiNDwBRNPOOioiGBX5kwVGl20YAXkchZCxVC968KMXaitALf2wdd5PsNnNkuieEb899kBhDF6e860lBbovP43zAZAV3bxFJvFLPPtVzzOq6wcFleZA0pkKkDYnvdX5jsKIndw8UrMu6DkkxNRP9LYOUumFCla3eFSb4KH0szSXHY6BYtXFGZBWXSS6y5lz3TjWRaTGhgahhq5Rh9fDQGBuq8646tD37dk054ZC4pTr2CgTeOLpqIPvzKopV4mlckB622S4aLESW4sPpPwZDZD"
page_id = "61580733495419"

print(f"=== Testing Page ID: {page_id} ===\n")

# Test 1: Access the page
print("1. Accessing page...")
url = f'https://graph.facebook.com/v19.0/{page_id}?access_token={token}'
response = requests.get(url)
result = response.json()
print(f"   Response: {result}\n")

# Test 2: Try to post
print("2. Trying to post...")
url = f'https://graph.facebook.com/v19.0/{page_id}/published_posts'
params = {
    'access_token': token,
    'message': 'Test post from AI Employee'
}
response = requests.post(url, params=params)
result = response.json()
print(f"   Response: {result}\n")

if 'id' in result:
    print("✅ SUCCESS! Page posting works!")
    print(f"   Post ID: {result['id']}")
else:
    print("❌ Error posting")
    if 'error' in result:
        print(f"   Error: {result['error'].get('message', 'Unknown')}")
