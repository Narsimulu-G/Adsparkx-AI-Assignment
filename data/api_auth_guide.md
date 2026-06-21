# API Authentication and Token Management

All requests to the CloudScale REST API must be authenticated. This guide outlines how to generate, use, and rotate your API tokens securely.

1. **Generating API Tokens**
   To generate an API key, log in to the CloudScale Console, navigate to **Settings > API Access**, and click **Create API Key**. Copy this key immediately; for security reasons, it will not be shown again.

2. **Using the Token**
   Include your API token in the HTTP headers of all API requests using the standard Bearer authentication scheme:
   ```http
   Authorization: Bearer CS_SEC_KEY_XXXXXXXXX
   ```

3. **Token Expiration and Rotation**
   We recommend rotating your API tokens every **90 days**. When creating a token, you can set an expiration date. 
   To rotate a token:
   - Create a new token in the console.
   - Deploy the new token to your application.
   - Verify the new token is being used in the request logs.
   - Revoke/delete the old token from the console.

4. **Troubleshooting Authentication Failures**
   - **401 Unauthorized**: Ensure the token is passed correctly and has not expired or been deleted.
   - **403 Forbidden**: Your token is valid, but the account does not have permissions for the requested resource (e.g., trying to modify a production DB on a read-only token).
