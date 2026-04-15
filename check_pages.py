"""Check Available Pages"""
import requests

token = "EAAUZBv6q4KiMBRNZBaDemvX0ixTozjKMxxewJZCEvLZAbpvfTbxfGkrNR3qmU2jgnyTQwaWZBVQWSdwz6oYOkIv7R5u2DTnVpiwYKd7UdxjZCwlNHQOQzJZAxpqeXs9KxTsP144Q8WcqVGEGZB1NFhwnttIMB21BM2fFP3XpLhmKEZATlpCwUUtfF7xwg1hpUZChW3Aavnq0ak0l23MUZAhFZAqQ1OVyoJJTjlht9OV0Mt45aP1kkbaCrSccj8iQzqSYQPg5Jt2Ce5vFuZALcEn7KEVX0QwZDZD"

print("=== Checking Your Facebook Pages ===\n")

# Get all pages
url = f'https://graph.facebook.com/v19.0/me/accounts?access_token={token}'
response = requests.get(url)
result = response.json()

if 'data' in result and len(result['data']) > 0:
    print(f"✅ Found {len(result['data'])} Page(s):\n")
    for page in result['data']:
        print(f"Page Name: {page.get('name', 'Unknown')}")
        print(f"Page ID: {page.get('id', 'Unknown')}")
        print(f"Access Token: {page.get('access_token', '')[:50]}...")
        print()
        print(f"Use this Page ID: {page.get('id')}")
        print(f"Use this Page Token: {page.get('access_token')}")
        print("\n" + "="*60 + "\n")
else:
    print("❌ No Pages found!")
    print("\nThis means:")
    print("1. You don't have any Facebook Pages")
    print("2. OR the token doesn't have page permissions")
    print("\nTry:")
    print("1. Go to facebook.com/pages/manage/")
    print("2. Create a new Page")
    print("3. Or use an existing Page")
