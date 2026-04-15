"""Test Post to Facebook Page"""
import requests

token = "EAAUZBv6q4KiMBRFIzHnN8fm65ZCQn1TZAd8D8WLNr4p2w5fXLMrrgIJ18KpT6Y5z1B6NMS0GFHdfWhZB0mAzWfXV8TaIbDzZAQZCq4pGcbQFF3VAeqCn1ZB16hCdnpNEZApyxNqYCJ0LgDhv10lg8ehNKq2Tpew1o0ZBcTzKZC7x2iO0dTZCn1fteC7TxoAcO9kcjyf7eqLSlMoBm0GvUsamhY409XBOxPrLFRVdZCpYRi4ZD"
page_id = "1057511554106342"

print(f"=== Testing Post to Page: {page_id} ===\n")

# Test 1: Access the page
print("1. Accessing page...")
url = f'https://graph.facebook.com/v19.0/{page_id}?access_token={token}'
response = requests.get(url)
result = response.json()
print(f"   Response: {result}\n")

if 'id' not in result:
    print("❌ Cannot access page - token issue")
else:
    print("✅ Page accessible!")
    
    # Test 2: Post to page
    print("\n2. Posting to page...")
    url = f'https://graph.facebook.com/v19.0/{page_id}/published_posts'
    params = {
        'access_token': token,
        'message': '🎉 Gold Tier Complete! AI Employee is working! 🚀 #AI #Automation'
    }
    response = requests.post(url, params=params)
    result = response.json()
    
    if 'id' in result:
        print(f"✅ SUCCESS! Post created!")
        print(f"   Post ID: {result['id']}")
        print(f"   View: https://facebook.com/{result['id']}")
    else:
        print(f"❌ Error: {result.get('error', {}).get('message', 'Unknown')}")
