# Custom Domain Mapping and SSL Certificates

Configure custom domains and automate SSL certificate renewals for your applications hosted on CloudScale.

1. **DNS Configuration**
   To point your custom domain (e.g., `www.mycompany.com`) to CloudScale, add the following CNAME record in your domain registrar's DNS settings:
   - **Type**: CNAME
   - **Name**: `www` (or your subdomain)
   - **Value**: `cname.cloudscale.com`
   - **TTL**: Auto or 3600

   For apex domains (e.g., `mycompany.com`), configure an ALIAS/ANAME record pointing to `dns.cloudscale.com`. If your registrar does not support ALIAS records, you must map it using our standard A records:
   - **A Record**: IP `203.0.113.10` and `203.0.113.11`

2. **Adding the Domain in CloudScale**
   - Go to **Hosting > Domains** in the Console.
   - Click **Add Custom Domain**.
   - Enter your domain and click **Verify DNS**. The system will verify the DNS propagation.

3. **SSL/TLS Certificates**
   Once your domain DNS propagates and is verified, CloudScale automatically requests and installs a free Let's Encrypt SSL/TLS certificate.
   - Certificates are renewed automatically 30 days before expiration.
   - SSL certificates require TLS 1.2 or TLS 1.3. Older TLS versions are disabled by default for security compliance.
   
4. **Troubleshooting SSL Handshake Errors**
   - **SSL Handshake Failed**: This usually occurs if the DNS record was updated recently and has not propagated, or if CloudScale is still verifying the domain.
   - **Expired Certificate**: If automatic renewal fails, check if your DNS records were modified or if a security firewall (like Cloudflare) is blocking the Let's Encrypt validation challenge (`.well-known/acme-challenge/`).
