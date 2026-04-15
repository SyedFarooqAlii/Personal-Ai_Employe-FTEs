# Social Media MCP Server - Gold Tier (API-Based)

Model Context Protocol server for Facebook and Instagram integration using **official Meta Graph API**.

## Features

- ✅ Post to Facebook Pages via Graph API
- ✅ Post to Instagram Business via Graph API
- ✅ Get engagement metrics and insights
- ✅ Generate content suggestions
- ✅ No browser automation - uses official APIs

## Prerequisites

### 1. Create Meta Developer App

1. Go to [Meta for Developers](https://developers.facebook.com)
2. Click **My Apps** → **Create App**
3. Select **Business** as app type
4. Fill in app details

### 2. Configure Facebook Login

1. In your app dashboard, click **Add Product** → **Facebook Login**
2. Configure settings:
   - Valid OAuth Redirect URIs: `https://localhost`
   - App Domain: `localhost` (for development)

### 3. Get Page Access Token

1. Go to [Graph API Explorer](https://developers.facebook.com/tools/explorer/)
2. Select your app
3. Click **Generate Access Token**
4. Grant permissions:
   - `pages_manage_posts`
   - `pages_read_engagement`
   - `pages_show_list`
   - `instagram_basic`
   - `instagram_content_publish`
   - `instagram_manage_insights`

5. Select your Page and generate **Page Access Token**

### 4. Connect Instagram Business Account

1. Your Instagram account must be a **Business** or **Creator** account
2. Connect Instagram to your Facebook Page:
   - Go to your Facebook Page Settings
   - Click **Linked Accounts** → **Instagram**
   - Connect your Instagram account

3. Get Instagram Business Account ID:
   ```
   GET https://graph.facebook.com/v19.0/{page-id}?fields=instagram_business_account&access_token={access-token}
   ```

## Configuration

Create `.env` file in project root:

```bash
# .env - NEVER commit this file

# Facebook Configuration
FACEBOOK_PAGE_ACCESS_TOKEN=your-page-access-token-here
FACEBOOK_PAGE_ID=your-page-id-here
FACEBOOK_APP_SECRET=your-app-secret-here

# Instagram Configuration
INSTAGRAM_BUSINESS_ACCOUNT_ID=your-ig-business-account-id-here

# Optional: For Twitter/X integration
TWITTER_USERNAME=your-twitter-username
TWITTER_PASSWORD=your-twitter-password
```

## Usage

### Post to Facebook

```bash
# Status post
python mcp-servers/social-mcp/social_mcp_server.py post_facebook \
  --message "Exciting news from our company! #growth #innovation" \
  --page-id "123456789"

# Link post
python mcp-servers/social-mcp/social_mcp_server.py post_facebook \
  --message "Check out our latest blog post!" \
  --link "https://example.com/blog/latest" \
  --page-id "123456789"

# Photo post
python mcp-servers/social-mcp/social_mcp_server.py post_facebook \
  --message "Behind the scenes at our office" \
  --photo-url "https://example.com/images/office.jpg" \
  --page-id "123456789"
```

### Post to Instagram

```bash
python mcp-servers/social-mcp/social_mcp_server.py post_instagram \
  --message "Beautiful day at the office!" \
  --image-url "https://example.com/images/office.jpg" \
  --hashtags "office,work,team,business"
```

**Note:** Image URL must be publicly accessible (Instagram downloads the image).

### Get Engagement Summary

```bash
# Get last 7 days
python mcp-servers/social-mcp/social_mcp_server.py get_summary --days 7

# Get last 30 days
python mcp-servers/social-mcp/social_mcp_server.py get_summary --days 30
```

### Generate Content Ideas

```bash
python mcp-servers/social-mcp/social_mcp_server.py generate_suggestions \
  --topic "AI Automation"
```

## HITL Workflow Integration

For the AI Employee system, all social media posts go through approval:

1. **AI creates approval request** in `Vault/Pending_Approval/`
2. **Human reviews** and moves to `Approved/`
3. **Orchestrator executes** via MCP server
4. **Result logged** to `Vault/Done/`

Example approval file:

```markdown
---
type: approval_request
action: post_facebook
page_id: "123456789"
message: "Exciting product launch! #innovation"
created: 2026-03-19T14:00:00
status: pending
---

# Approval Request: Facebook Post

## Details
- **Page:** Company Page
- **Message:** Exciting product launch! #innovation
- **Scheduled:** Immediate

## To Approve
Move this file to `/Approved` folder.

## To Reject
Move this file to `/Rejected` folder.
```

## Troubleshooting

### "Page Access Token expired"

- Page tokens don't expire if generated correctly
- Regenerate token with `pages_manage_posts` permission

### "Instagram Business Account not found"

- Ensure Instagram account is Business/Creator type
- Ensure Instagram is linked to Facebook Page
- Get correct Business Account ID via Graph API

### "Image URL not accessible"

- Image must be publicly accessible (no auth required)
- Use HTTPS URLs
- Ensure image is proper format (JPG, PNG)

### "Permissions error"

- Check all required permissions are granted
- Re-generate access token with all permissions

## API Reference

### Facebook Graph API Endpoints

- **Post to Page:** `POST /{page-id}/feed`
- **Post Photo:** `POST /{page-id}/photos`
- **Get Insights:** `GET /{page-id}/insights`

### Instagram Graph API Endpoints

- **Create Container:** `POST /{ig-account-id}/media`
- **Publish Media:** `POST /{ig-account-id}/media_publish`
- **Get Insights:** `GET /{ig-account-id}/insights`

## Resources

- [Meta Graph API Documentation](https://developers.facebook.com/docs/graph-api)
- [Instagram Graph API](https://developers.facebook.com/docs/instagram-api)
- [Facebook Login Review](https://developers.facebook.com/docs/facebook-login/review/)
- [Graph API Explorer](https://developers.facebook.com/tools/explorer/)

---

*Gold Tier - API-Based Social Media Integration*
