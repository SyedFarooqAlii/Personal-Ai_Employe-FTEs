"""Verify Facebook Page ID and Token"""
import requests
import os

page_access_token = os.getenv('FACEBOOK_PAGE_ACCESS_TOKEN', '')

# Get pages the user manages
url = 'https://graph.facebook.com/v19.0/me/accounts'
params = {'access_token': page_access_token}

response = requests.get(url, params=params)
result = response.json()

print("=== Facebook Pages You Manage ===\n")

if 'data' in result:
    for page in result['data']:
        print(f"Page Name: {page.get('name', 'Unknown')}")
        print(f"Page ID: {page.get('id', 'Unknown')}")
        print(f"Access Token: {page.get('access_token', '')[:50]}...")
        print(f"Permissions: {page.get('perms', [])}")
        print()
        
        # Test posting to this page
        test_url = f'https://graph.facebook.com/v19.0/{page["id"]}/published_posts'
        test_params = {
            'access_token': page.get('access_token', ''),
            'message': 'Test post'
        }
        test_response = requests.post(test_url, params=test_params)
        test_result = test_response.json()
        
        if 'id' in test_result:
            print(f"✅ SUCCESS! Can post to this page!")
            print(f"Post ID: {test_result['id']}")
        else:
            print(f"❌ Error: {test_result.get('error', {}).get('message', 'Unknown')}")
        print("\n" + "="*50 + "\n")
else:
    print(f"Error: {result}")
    print("\nMake sure your token has pages_manage_posts permission")
