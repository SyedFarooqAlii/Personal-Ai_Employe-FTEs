"""Check Token Permissions"""
import requests

token = "EAAUZBv6q4KiMBRFIzHnN8fm65ZCQn1TZAd8D8WLNr4p2w5fXLMrrgIJ18KpT6Y5z1B6NMS0GFHdfWhZB0mAzWfXV8TaIbDzZAQZCq4pGcbQFF3VAeqCn1ZB16hCdnpNEZApyxNqYCJ0LgDhv10lg8ehNKq2Tpew1o0ZBcTzKZC7x2iO0dTZCn1fteC7TxoAcO9kcjyf7eqLSlMoBm0GvUsamhY409XBOxPrLFRVdZCpYRi4ZD"

print("=== Checking Token Permissions ===\n")

# Check permissions
url = f'https://graph.facebook.com/v19.0/me/permissions?access_token={token}'
response = requests.get(url)
result = response.json()

print("Your permissions:")
if 'data' in result:
    for perm in result['data']:
        status = "✅" if perm.get('status') == 'granted' else "❌"
        print(f"   {status} {perm.get('permission')}: {perm.get('status')}")
else:
    print(f"Error: {result}")

print("\n" + "="*60)
print("\nRequired for posting:")
print("   ✅ pages_manage_posts")
print("   ✅ pages_read_engagement")
