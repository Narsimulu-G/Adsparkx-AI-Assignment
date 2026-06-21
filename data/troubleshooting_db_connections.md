# Database Connection Troubleshooting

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
