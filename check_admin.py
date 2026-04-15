"""Check Page Admin Status"""
import requests

token = "EAAUZBv6q4KiMBRLHYYdo5PoOPw2szY6DvnqIZA91acLrGMx4nsxjrgChfdQtcTD6La0qQ4BBC2qZAHVtvKkEXPT44AHsITAae9bgWm0ZCCX3JddFy8uxm2zDZAEstDmzZC2JMmwySrbXMhvCAXzwA4180MKp3eIh72ZAzo52ZBbsfgBCRyME56AaCC3jSCAOqi61jCI3MMwZAWjXnpjALfn8kkZBj2Ia99oZCrN"
page_id = "1057511554106342"

print(f"=== Checking Page Admin Status ===\n")

# Check page access
url = f'https://graph.facebook.com/v19.0/{page_id}?access_token={token}&fields=name,can_post,global_brand_page_can_post,tasks'
response = requests.get(url)
result = response.json()

print(f"Page: {result.get('name', 'Unknown')}")
print(f"Can Post: {result.get('can_post', 'Unknown')}")
print(f"Tasks: {result.get('tasks', [])}")

if result.get('can_post') == True:
    print("\n✅ You have posting permission!")
else:
    print("\n❌ You DON'T have posting permission")
    print("\nFix:")
    print("1. Go to your Page: https://www.facebook.com/1057511554106342")
    print("2. Click Settings → Page Access")
    print("3. Add yourself (pnoob0217@gmail.com) as Admin with posting permission")
    print("4. Make sure 'Create Content' task is enabled")
