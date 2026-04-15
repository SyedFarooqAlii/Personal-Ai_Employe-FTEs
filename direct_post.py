"""Direct Facebook Post"""
import requests

# The EXACT token from your response above
token = "EAAUZBv6q4KiMBRKZCZBy7iJNvqaS9zX5UcZClu2OATnY9CI8yfi9wBepcvia1Y20ws8BUEsqIJIOGvdTvz3Ot26FNhuBdlNHIZCzz1z9KEQdiZAHequtsyTmjWc4ihuLZAWDXLz9yBdKEirwLYJXq0AveGAZCF02cEpHUFb0LtpYL9opzX1bXaTZAzY244TIpsn8KB7RPX1PrwFxqhRdROyR20yGvZBj77UcwzVQWZCGQYZD"
page_id = "1057511554106342"

print("=== Posting to Facebook Page ===\n")

# Post to page
url = f'https://graph.facebook.com/v19.0/{page_id}/feed'
params = {
    'access_token': token,
    'message': '🎉 GOLD TIER COMPLETE! AI Employee is now fully operational! 🚀\n\n#AI #Automation #GoldTier #PersonalAIEmployee #MetaAI #FacebookAPI'
}

print(f"Posting to Page: {page_id}")
print(f"Message: 🎉 GOLD TIER COMPLETE! AI Employee is now fully operational! 🚀\n")

response = requests.post(url, params=params)
result = response.json()

if 'id' in result:
    print(f"\n✅ SUCCESS! Post created!")
    print(f"   Post ID: {result['id']}")
    print(f"   View Post: https://facebook.com/{result['id']}")
else:
    print(f"\n❌ Error: {result}")
