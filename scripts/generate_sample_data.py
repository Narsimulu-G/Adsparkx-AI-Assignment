import os
import sys

def generate_markdown_files(data_dir):
    documents = {
        "faq_billing.md": """# Billing and Subscription FAQ

Welcome to the CloudScale Billing Guide. Here are answers to the most common billing questions:

1. **How does billing work?**
   CloudScale services are billed monthly. Your invoice is calculated based on your base plan (Hobby, Professional, or Enterprise) plus any usage overages (compute hours, outbound bandwidth, and database storage).

2. **What payment methods are supported?**
   We support all major credit cards (Visa, MasterCard, American Express), PayPal, and wire transfers for Enterprise customers.

3. **How do I upgrade or downgrade my plan?**
   You can change your plan at any time through the Billing Dashboard at `https://console.cloudscale.com/billing`. Upgrades take effect immediately (pro-rated), while downgrades take effect at the end of the current billing cycle.

4. **Where can I download my invoices?**
   Invoices are sent to the billing email on file. You can also view and download past invoices from the 'Invoices' tab on the Billing page.
""",

        "faq_refund_policy.md": """# Refund and Cancellation Policy

We want you to be completely satisfied with CloudScale. Here is our official refund policy:

1. **14-Day Money-Back Guarantee**
   If you subscribe to any of our paid plans (Professional or Team) and decide it's not the right fit, you can request a full refund within **14 days** of your initial signup. No questions asked.
   *Note: This guarantee does not apply to Enterprise plans, which are governed by custom SLA terms.*

2. **How to Request a Refund**
   To request a refund within the 14-day window, please contact support via the Help Center or send an email to `billing@cloudscale.com`. We will process your refund within 3-5 business days.

3. **No Refunds After 14 Days**
   We do not offer refunds or pro-rated credits for cancellations made after the 14-day window. If you cancel mid-month, you will retain access to your plan until the end of your billing cycle, and no further charges will apply.

4. **SLA Violations**
   If we fail to meet our monthly SLA uptime commitment (99.99%), you may be eligible for Service Credits. Please refer to our SLA document for instructions on filing SLA claims.
""",

        "api_auth_guide.md": """# API Authentication and Token Management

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
""",

        "database_backup_restore.md": """# Database Backup and Restore Guide

This guide explains how to configure automated backups, create manual snapshots, and restore databases on the CloudScale Database service.

1. **Automated Backups**
   CloudScale automatically takes full backups of all databases once every 24 hours during your configured maintenance window. These backups are retained for:
   - Hobby Tier: 7 days
   - Professional Tier: 30 days
   - Enterprise Tier: 90 days
   All backups are encrypted at rest using AES-256 and stored across multiple geographic regions for high availability.

2. **Creating a Manual Snapshot**
   You can capture a manual backup (snapshot) at any time:
   - Go to **Databases** in the CloudScale Console.
   - Select your database cluster.
   - Click on the **Backups** tab.
   - Click **Create Snapshot**, enter a description, and confirm.
   *Note: Manual snapshots do not expire and count towards your storage allocation limits.*

3. **Restoring a Database**
   To restore a database to a previous state:
   - In the **Backups** tab, find the automated backup or manual snapshot you want to restore.
   - Click the **Restore** button.
   - Choose whether to restore to a **New Database Cluster** (recommended, to prevent overwriting live data) or to overwrite the **Existing Cluster** (dangerous, requires MFA verification).
   - Click **Start Restore**. Restoring can take from 5 minutes to several hours depending on database size.
""",

        "domain_mapping_ssl.md": """# Custom Domain Mapping and SSL Certificates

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
""",

        "serverless_functions_deploy.md": """# Serverless Functions Deployment and Troubleshooting

Deploy, manage, and scale serverless functions on CloudScale Functions.

1. **Supported Runtimes**
   We currently support the following runtimes:
   - Node.js 18 & 20
   - Python 3.10 & 3.11
   - Go 1.20 & 1.21
   - Java 17

2. **How to Deploy**
   Ensure you have the CloudScale CLI installed (`npm install -g @cloudscale/cli`).
   - Run `cloudscale login` to authorize.
   - Navigate to your project directory.
   - Run `cloudscale deploy`. The CLI reads configuration from `cloudscale.json` and zips up code for deployment.

3. **Cold Starts**
   Cold starts occur when a serverless function is invoked after being idle for more than 15 minutes. 
   - Hobby Tier cold starts range from 1.5 to 3.0 seconds.
   - Professional Tier keeps instances warm, reducing cold start times to <300ms.
   - Enterprise tier offers provisioned concurrency to eliminate cold starts entirely.

4. **Environment Variables**
   Set environment variables in the console under **Functions > [Function Name] > Settings > Environment Variables**, or define them in your deployment command:
   `cloudscale deploy --env KEY=value`
   *Never hardcode secrets (API keys, DB credentials) in your function code.*
""",

        "troubleshooting_502_bad_gateway.md": """# Troubleshooting 502 Bad Gateway Errors

A `502 Bad Gateway` error indicates that the CloudScale edge proxy server was unable to communicate with your application or serverless function container.

### Common Causes & Resolutions:

1. **Application Crash or Start Failures**
   The application container crashed during startup or is failing to boot.
   - **Fix**: Check application startup logs using:
     `cloudscale logs --app [app-name]`
   - Verify that your application server is listening on port `8080` (or the port specified in the `$PORT` environment variable).

2. **Timeout Issues**
   The application was contacted but took too long to return a response.
   - **Fix**: The default request timeout limit is **30 seconds** on Hobby plans, and **120 seconds** on Professional plans. Optimise your code's response speed or use an asynchronous background queue for long tasks.

3. **Unhandled Exceptions in Code**
   An unhandled error crashed the server process handling the request.
   - **Fix**: Review code exceptions in the dashboard log viewer or hook up an error tracking library like Sentry. Ensure you run your app node/python processes with auto-restart managers (like PM2 or systemd).
""",

        "troubleshooting_db_connections.md": """# Database Connection Troubleshooting

Having trouble connecting your application to your CloudScale Postgres or Redis database? Follow these troubleshooting steps:

### 1. Verify Connection Strings
Ensure your connection URI follows the correct format:
- **PostgreSQL**: `postgresql://[user]:[password]@[host].db.cloudscale.com:5432/[database]?sslmode=require`
- **Redis**: `rediss://:[password]@[host].db.cloudscale.com:6379`
*Note the double 's' in `rediss://` which enforces SSL/TLS encryption, required for all CloudScale databases.*

### 2. Configure Firewall/IP Whitelisting
By default, databases block all incoming network traffic.
- Navigate to **Databases > [DB Cluster] > Firewall Settings** in the Console.
- Click **Add My Current IP** to whitelist your local development computer.
- For applications hosted on CloudScale, check 'Allow CloudScale Internal Web Apps' to permit communication.

### 3. Connection Pool Exhaustion
If you receive error messages such as `Too many connections` or `FATAL: remaining connection slots are reserved`:
- Your application is spawning too many DB client instances without closing them.
- **Fix**: Configure a connection pooler. CloudScale provides a built-in PgBouncer pooler. Change the port in your connection string from `5432` to `6543` to use PgBouncer in transaction mode.
""",

        "terms_of_service.md": """# CloudScale Terms of Service (TOS)

This document is the legal agreement governing your use of CloudScale services.

### 1. Account Security and Access
You are responsible for safeguarding your login credentials and API tokens. CloudScale cannot and will not be liable for any loss or damage arising from your failure to comply with this security obligation.

### 2. Acceptable Use Policy (AUP)
You agree NOT to use the service to:
- Conduct any illegal activities or distribute malicious software.
- Run cryptocurrency miners, bots, or automated scraping scripts that overload infrastructure.
- Infringe on copyright or trademark laws.
*Violating the AUP will result in immediate suspension of services without warning or refund.*

### 3. Account Suspension and Termination
CloudScale reserves the right to suspend or terminate your account if billing disputes or unpaid invoices exceed 30 days. We also reserve the right to terminate accounts that violate our security policies or trigger multiple fraud detection flags.
""",

        "privacy_policy.md": """# CloudScale Privacy Policy

We value your privacy. This policy describes how we collect, use, and protect your information.

### 1. Data Collection and Usage
We collect information required to establish your account (name, billing details, email) and metadata related to your service usage (request logs, resource consumption, IP addresses). This data is strictly used to provide services, prevent abuse, and compute billing.

### 2. Data Sub-processors
CloudScale uses reliable third-party infrastructure sub-processors (such as Stripe for payments, and AWS/GCP for backup redundancy). All sub-processors are vetted and comply with strict data security standards.

### 3. GDPR and CCPA Compliance
Customers in the EU and California have rights under privacy laws, including the right to access, delete, or export their personal data.
- **Data Deletion Request**: To permanently delete your account and all associated backups, send a signed written request to `privacy@cloudscale.com`. We will process valid deletion requests within 30 days.
- **Data Encryption**: All customer database files, environment variables, and storage buckets are encrypted at rest using AES-256.
"""
    }

    os.makedirs(data_dir, exist_ok=True)
    for filename, content in documents.items():
        filepath = os.path.join(data_dir, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Created Markdown document: {filepath}")

def generate_pdf_file(data_dir):
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib import colors
    except ImportError:
        print("Error: reportlab is not installed. Installing reportlab first...")
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "reportlab"])
        from reportlab.lib.pagesizes import letter
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib import colors

    pdf_path = os.path.join(data_dir, "enterprise_sla_support.pdf")
    doc = SimpleDocTemplate(pdf_path, pagesize=letter,
                            rightMargin=54, leftMargin=54, topMargin=54, bottomMargin=54)
    
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=22,
        leading=26,
        textColor=colors.HexColor('#0F172A'),
        spaceAfter=15
    )
    
    h2_style = ParagraphStyle(
        'Heading2Style',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=colors.HexColor('#1E293B'),
        spaceBefore=12,
        spaceAfter=6
    )

    body_style = ParagraphStyle(
        'BodyStyle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#334155'),
        spaceAfter=8
    )

    bullet_style = ParagraphStyle(
        'BulletStyle',
        parent=body_style,
        leftIndent=20,
        spaceAfter=4
    )

    story = []
    
    story.append(Paragraph("CloudScale Enterprise SLA & Support Agreement", title_style))
    story.append(Spacer(1, 10))
    story.append(Paragraph("<b>Document ID:</b> CS-SLA-2026-V3 | <b>Published:</b> January 2026 | <b>Author:</b> Customer Operations", body_style))
    story.append(Spacer(1, 15))
    
    story.append(Paragraph("1. Monthly Uptime SLA Commitment", h2_style))
    story.append(Paragraph("CloudScale guarantees a monthly uptime service commitment of **99.99%** for production database clusters and web hosting containers deployed on Enterprise plans. If CloudScale fails to meet this uptime, customers are eligible to receive Service Credits applied to their next invoice.", body_style))
    
    story.append(Paragraph("2. Service Credit Schedule", h2_style))
    story.append(Paragraph("Service Credits are calculated as a percentage of the monthly subscription fee paid for the affected cluster, based on the actual monthly uptime percentage:", body_style))
    
    data = [
        ['Monthly Uptime Percentage', 'Service Credit Percentage'],
        ['99.9% to < 99.99%', '10%'],
        ['99.0% to < 99.9%', '25%'],
        ['< 99.0%', '50%']
    ]
    t = Table(data, colWidths=[250, 200])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#E2E8F0')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.HexColor('#0F172A')),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,0), 6),
        ('GRID', (0,0), (-1,-1), 1, colors.HexColor('#CBD5E1')),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('FONTNAME', (0,1), (-1,-1), 'Helvetica'),
        ('FONTSIZE', (0,0), (-1,-1), 9),
    ]))
    story.append(t)
    story.append(Spacer(1, 10))
    
    story.append(Paragraph("3. Technical Support Severity Levels and Response Times", h2_style))
    story.append(Paragraph("Technical Support response times depend on the assigned Severity Level. Severity levels are determined by the customer and validated by CloudScale support specialists:", body_style))
    
    story.append(Paragraph("• <b>Severity 1 (Critical)</b>: The production system is completely down. No workaround is available. Core features are non-functional. Target Response Time: <b>15 Minutes</b> (24/7/365).", bullet_style))
    story.append(Paragraph("• <b>Severity 2 (High)</b>: System operations are severely degraded, or critical business processes are blocked. A temporary workaround exists but is unsustainable. Target Response Time: <b>1 Hour</b>.", bullet_style))
    story.append(Paragraph("• <b>Severity 3 (Medium)</b>: Non-critical operations are impacted. System is functional, but minor features are throwing errors. Target Response Time: <b>4 Hours</b>.", bullet_style))
    story.append(Paragraph("• <b>Severity 4 (Low)</b>: General questions, documentation issues, billing inquiries, or feature requests. System is fully operational. Target Response Time: <b>24 Hours</b>.", bullet_style))
    
    story.append(Paragraph("4. Escalation Path and Channels", h2_style))
    story.append(Paragraph("Enterprise customers have a dedicated support phone line and a slack channel. If a Severity 1 or 2 issue is not resolved within the target window, the customer may trigger the following escalation chain:", body_style))
    story.append(Paragraph("1. <b>Level 1 Support Specialist</b> (First contact/triage)", bullet_style))
    story.append(Paragraph("2. <b>Tier 2 Senior Engineering Support</b> (Escalates in 1 hour if unresolved)", bullet_style))
    story.append(Paragraph("3. <b>Support Manager / VP of Engineering</b> (Escalates in 4 hours if unresolved)", bullet_style))
    story.append(Paragraph("4. <b>Chief Technology Officer (CTO)</b> (Escalates in 24 hours if unresolved)", bullet_style))
    
    doc.build(story)
    print(f"Created PDF document: {pdf_path}")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        target_dir = sys.argv[1]
    else:
        target_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
        
    generate_markdown_files(target_dir)
    generate_pdf_file(target_dir)
    print("Sample knowledge base generated successfully!")
