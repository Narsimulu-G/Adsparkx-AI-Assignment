# Troubleshooting 502 Bad Gateway Errors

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
