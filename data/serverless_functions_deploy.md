# Serverless Functions Deployment and Troubleshooting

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
