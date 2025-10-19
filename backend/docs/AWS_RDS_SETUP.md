# AWS RDS PostgreSQL Setup for HyperYield

## Complete Guide: AWS RDS → Dual-Write Price Storage

This guide walks you through setting up AWS RDS PostgreSQL and connecting it to your HyperYield backend with dual-write storage.

---

## Part 1: Create AWS RDS PostgreSQL Database

### Step 1: Login to AWS Console

1. Go to https://console.aws.amazon.com
2. Login with your AWS account
3. Search for "RDS" in the top search bar
4. Click **RDS** (Relational Database Service)

### Step 2: Create Database

1. Click **"Create database"** button (orange button)

2. **Choose database creation method**:
   - Select: ✅ **Standard create**

3. **Engine options**:
   - Engine type: ✅ **PostgreSQL**
   - Engine Version: ✅ **PostgreSQL 15.x** (latest stable)
   - Click **PostgreSQL** (not Aurora)

4. **Templates**:
   - For Production: ✅ **Production**
   - For Development/Testing: ✅ **Free tier** (if eligible)
   - For Cost-saving: ✅ **Dev/Test**

5. **Settings**:
   ```
   DB instance identifier: hyperyield-db
   Master username: hyperyield_admin
   Master password: [Choose a STRONG password]
   Confirm password: [Same password]
   ```

   **IMPORTANT**: Save these credentials securely! You'll need them.

6. **Instance configuration**:

   **For Production:**
   - DB instance class: ✅ **Burstable classes (db.t3.medium)**
   - Or: **General Purpose (db.m6g.large)** for high traffic

   **For Development:**
   - DB instance class: ✅ **Burstable classes (db.t3.micro)** or **db.t4g.micro** (Free tier eligible)

7. **Storage**:
   ```
   Storage type: General Purpose SSD (gp3)
   Allocated storage: 20 GB (minimum)
   ✅ Enable storage autoscaling
   Maximum storage threshold: 100 GB
   ```

8. **Connectivity**:

   **VPC**: Choose your default VPC or create new one

   **Public access**:
   - ✅ **Yes** (for development - allows connection from your laptop)
   - ❌ **No** (for production - only from EC2/ECS in same VPC)

   **VPC security group**:
   - ✅ Create new
   - Security group name: `hyperyield-db-sg`

   **Availability Zone**: No preference

   **Database port**: `5432` (default PostgreSQL port)

9. **Database authentication**:
   - ✅ **Password authentication**

10. **Monitoring**:
    - ✅ Enable Enhanced monitoring (recommended)
    - Granularity: 60 seconds

11. **Additional configuration** (Click to expand):

    **Initial database name**: `hyperyield`

    **DB parameter group**: default.postgres15

    **Backup**:
    - ✅ Enable automated backups
    - Backup retention period: 7 days (minimum)
    - Backup window: Choose off-peak hours

    **Encryption**:
    - ✅ Enable encryption (recommended for production)

    **Performance Insights**:
    - ✅ Enable Performance Insights (7 days free)

    **Maintenance**:
    - ✅ Enable auto minor version upgrade
    - Maintenance window: Choose off-peak hours

    **Deletion protection**:
    - ✅ Enable deletion protection (HIGHLY recommended for production)

12. **Estimated monthly costs**:
    - Review the cost estimate on the right side
    - Free tier (t3.micro): $0/month (first 12 months)
    - t3.medium: ~$60-80/month
    - m6g.large: ~$120-150/month

13. Click **"Create database"** (orange button at bottom)

### Step 3: Wait for Database Creation

- Status will show: "Creating..." (takes 5-10 minutes)
- Refresh the page periodically
- Wait until status shows: **"Available"** ✅

### Step 4: Configure Security Group (IMPORTANT!)

Your database needs to allow connections from your application server.

1. Click on your database name: `hyperyield-db`
2. Scroll to **"Connectivity & security"** section
3. Under **"Security"**, click on the security group (e.g., `hyperyield-db-sg`)
4. This opens the Security Group page in EC2

**Configure Inbound Rules:**

1. Click **"Edit inbound rules"**
2. Click **"Add rule"**
3. Configure:
   ```
   Type: PostgreSQL
   Protocol: TCP
   Port range: 5432
   Source: Custom
   ```

**Choose Source Based on Your Setup:**

**Option A: Development (Access from your laptop)**
```
Source: My IP
Description: My laptop for development
```
Click "Save rules"

**Option B: Production (Access from EC2/ECS in AWS)**
```
Source: Security group of your EC2/ECS instances
Description: Application servers
```

**Option C: Both Development + Production**
Add TWO rules:
1. Rule 1: My IP (your laptop)
2. Rule 2: EC2/ECS security group

4. Click **"Save rules"**

### Step 5: Get Connection Details

1. Go back to RDS Console → Databases
2. Click your database: `hyperyield-db`
3. Find **"Connectivity & security"** section
4. Copy these values:

```
Endpoint: hyperyield-db.xxxxxxxxxxxxx.us-east-1.rds.amazonaws.com
Port: 5432
Database name: hyperyield (or your chosen name)
Master username: hyperyield_admin
Master password: [Your password from Step 2]
```

**Save these! You'll need them for the backend connection.**

---

## Part 2: Connect Backend to AWS RDS

### Step 1: Update Environment Variables

Open your `.env` file and update the database connection:

```bash
# OLD (local PostgreSQL):
# DATABASE_URL=postgresql://localhost:5432/hyperyield

# NEW (AWS RDS):
DATABASE_URL=postgresql://hyperyield_admin:YOUR_PASSWORD@hyperyield-db.xxxxxxxxxxxxx.us-east-1.rds.amazonaws.com:5432/hyperyield

# Replace:
# - YOUR_PASSWORD with your actual password from AWS
# - hyperyield-db.xxxxxxxxxxxxx.us-east-1.rds.amazonaws.com with your actual endpoint
# - hyperyield with your actual database name
```

**Example (FULL URL):**
```bash
DATABASE_URL=postgresql://hyperyield_admin:MySecurePass123!@hyperyield-db.cq6abc123xyz.us-east-1.rds.amazonaws.com:5432/hyperyield
```

**Security Best Practice:**
Never commit `.env` file to git! Add to `.gitignore`:
```bash
echo ".env" >> .gitignore
```

### Step 2: Test Connection

Test if you can connect to RDS from your laptop:

```bash
# Install PostgreSQL client if not installed
# Mac:
brew install postgresql

# Ubuntu/Debian:
sudo apt-get install postgresql-client

# Test connection:
psql "postgresql://hyperyield_admin:YOUR_PASSWORD@hyperyield-db.xxxxxxxxxxxxx.us-east-1.rds.amazonaws.com:5432/hyperyield"
```

**If connection succeeds**, you'll see:
```
psql (15.x)
SSL connection (protocol: TLSv1.3, cipher: TLS_AES_256_GCM_SHA384, bits: 256, compression: off)
Type "help" for help.

hyperyield=>
```

**If connection fails**, check:
1. Security group allows your IP
2. Public access is enabled (for development)
3. Endpoint, username, password are correct
4. Database status is "Available" in AWS Console

Type `\q` to exit psql.

### Step 3: Initialize Database Tables

Run the initialization script on your AWS RDS database:

```bash
# From your backend directory
psql "postgresql://hyperyield_admin:YOUR_PASSWORD@hyperyield-db.xxxxxxxxxxxxx.us-east-1.rds.amazonaws.com:5432/hyperyield" -f scripts/init_price_history.sql
```

You should see output like:
```
CREATE TABLE
CREATE INDEX
CREATE INDEX
...
NOTICE: ============================================
NOTICE: Price History Tables Created Successfully!
NOTICE: ============================================
```

### Step 4: Verify Tables Created

```bash
# Connect to database
psql "postgresql://hyperyield_admin:YOUR_PASSWORD@[YOUR_ENDPOINT]:5432/hyperyield"

# List tables
\dt

# Should show:
#  Schema |         Name          | Type  |      Owner
# --------+-----------------------+-------+------------------
#  public | token_price_history   | table | hyperyield_admin
#  public | pair_price_history    | table | hyperyield_admin

# Check indexes
\di

# Exit
\q
```

---

## Part 3: Enable Dual-Write Collector

### Step 1: Update main.py

Open `src/main.py` and make these changes:

```python
# At the top, replace the import:

# OLD - Remove this line:
from src.services.price_collector_memory import memory_price_collector

# NEW - Add this line:
from src.services.price_collector_dual import dual_collector

# Then update the lifespan function:

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle management."""
    logger.info("Starting HyperYield API...")

    try:
        # OLD - Remove:
        # await memory_price_collector.start()

        # NEW - Add:
        await dual_collector.start()
        logger.info("Dual-write collector started - writing to memory + AWS RDS")

        yield

    finally:
        # Cleanup
        # OLD - Remove:
        # await memory_price_collector.stop()

        # NEW - Add:
        await dual_collector.stop()
        logger.info("Dual-write collector stopped")
```

### Step 2: Update API Endpoints

Update `src/api/xexchange.py` to use dual collector:

```python
# At the top, replace the import:

# OLD - Remove this line:
from src.services.price_collector_memory import memory_price_collector

# NEW - Add this line:
from src.services.price_collector_dual import dual_collector

# Then update the collector status endpoint:

@router.get("/collector/status")
async def get_collector_status():
    """
    Get status of the dual-write price collector.

    Shows collection statistics including database write success rate.
    """
    stats = dual_collector.get_stats()

    return {
        "mode": stats["mode"],
        "is_collecting": stats["is_running"],
        "tokens_tracked": stats["tokens_tracked"],
        "memory": stats["memory"],
        "database": stats["database"],
        "data_safety": stats["data_safety"],
        "collection_interval_seconds": stats["collection_interval_seconds"],
        "storage_location": "AWS RDS PostgreSQL"
    }
```

### Step 3: Restart Application

```bash
# Make sure you're in the backend directory and venv is activated
source venv/bin/activate

# Start the server
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

Watch the startup logs - you should see:
```
INFO: Starting HyperYield API...
INFO: Starting DUAL-WRITE price collection interval=60 tokens=6 mode=memory + database
INFO: Dual-write collector started successfully
INFO: Application startup complete.
```

---

## Part 4: Verify Everything Works

### Test 1: Check Collection Status (after 1-2 minutes)

```bash
curl http://localhost:8000/api/xexchange/collector/status
```

Expected response:
```json
{
  "mode": "dual-write (memory + database)",
  "is_collecting": true,
  "tokens_tracked": 6,
  "memory": {
    "data_points": {
      "EGLD-000000": 2,
      "MEX-455c57": 2,
      "USDC-c76f1f": 2,
      "WEGLD-bd4d79": 2,
      "RIDE-7d18e9": 2,
      "UTK-2f80e9": 2
    },
    "total_points": 12
  },
  "database": {
    "writes_attempted": 12,
    "writes_successful": 12,
    "writes_failed": 0,
    "success_rate": "100.0%"
  },
  "data_safety": "100% (writes to both sources)",
  "collection_interval_seconds": 60,
  "storage_location": "AWS RDS PostgreSQL"
}
```

✅ **Success indicators:**
- `is_collecting: true`
- `success_rate: "100.0%"`
- `writes_failed: 0`

### Test 2: Check Database Has Data

```bash
# Connect to AWS RDS
psql "postgresql://hyperyield_admin:YOUR_PASSWORD@[YOUR_ENDPOINT]:5432/hyperyield"

# Check latest data
SELECT
    token_id,
    price_usd,
    timestamp,
    source
FROM token_price_history
ORDER BY timestamp DESC
LIMIT 20;
```

You should see recent price data! Example:
```
   token_id    | price_usd |       timestamp        |  source
---------------+-----------+------------------------+-----------
 EGLD-000000   |  62.45000 | 2025-01-18 15:30:00    | xExchange
 MEX-455c57    |   0.00003 | 2025-01-18 15:30:00    | xExchange
 USDC-c76f1f   |   1.00000 | 2025-01-18 15:30:00    | xExchange
...
```

### Test 3: Check Price History API

```bash
# Wait 5-10 minutes for some data to collect, then:
curl "http://localhost:8000/api/xexchange/history/EGLD-000000?interval=1m&limit=10"
```

Should return real collected data!

### Test 4: Monitor Logs

```bash
tail -f logs/hyperyield.log | grep -i "dual-write\|database"
```

You should see messages like:
```
Price collected (dual-write) token=EGLD-000000 price=62.45 memory_ok=True db_ok=True
Price collected (dual-write) token=MEX-455c57 price=0.000034 memory_ok=True db_ok=True
```

---

## Part 5: AWS RDS Best Practices

### Security

1. **Use Secrets Manager** (Production):
   - Store database password in AWS Secrets Manager
   - Rotate passwords regularly
   - Never hardcode passwords

2. **Enable SSL/TLS**:
   Update connection string:
   ```bash
   DATABASE_URL=postgresql://hyperyield_admin:PASSWORD@ENDPOINT:5432/hyperyield?sslmode=require
   ```

3. **Restrict Security Group**:
   - Only allow necessary IPs
   - Use VPC for production
   - Never use 0.0.0.0/0 (public internet)

### Monitoring

1. **Enable CloudWatch Alarms**:
   - CPU Utilization > 80%
   - Free Storage Space < 10%
   - Database Connections > 80%

2. **Enable RDS Enhanced Monitoring**:
   - Already enabled in our setup
   - View in CloudWatch or RDS Console

3. **Enable Performance Insights**:
   - Identify slow queries
   - Optimize database performance

### Backups

1. **Automated Backups** (Already enabled):
   - Retention: 7 days minimum
   - Point-in-time recovery available

2. **Manual Snapshots**:
   - Before major updates
   - Keep important milestones
   - Can copy to other regions

3. **Test Restore**:
   - Periodically test backup restoration
   - Ensure backups are working

### Cost Optimization

1. **Right-size Instance**:
   - Start with t3.micro (free tier)
   - Monitor CloudWatch metrics
   - Scale up only if needed

2. **Stop Dev Databases**:
   - Stop RDS when not in use
   - Saves ~90% of costs
   - Can stop for up to 7 days

3. **Use Reserved Instances**:
   - Save up to 70% for production
   - Commit to 1 or 3 years

### Scaling

1. **Vertical Scaling** (Bigger instance):
   ```
   t3.micro → t3.small → t3.medium → m6g.large
   ```
   Can be done with minimal downtime

2. **Storage Autoscaling**:
   - Already enabled in our setup
   - Automatically grows when needed

3. **Read Replicas**:
   - For high read traffic
   - Create replicas in different regions
   - Offload read queries

---

## Troubleshooting

### Problem: Cannot connect to RDS

**Error**: `connection refused` or `timeout`

**Solutions:**
1. Check security group allows your IP
2. Check public access is enabled (development)
3. Verify endpoint is correct
4. Ensure RDS status is "Available"
5. Check your firewall/VPN isn't blocking port 5432

### Problem: "Password authentication failed"

**Solutions:**
1. Double-check password (no typos)
2. Ensure username is `hyperyield_admin` (or your chosen name)
3. Special characters in password need URL encoding in connection string

### Problem: Database writes failing

**Check logs:**
```bash
grep "Database write failed" logs/hyperyield.log
```

**Common causes:**
1. Connection pool exhausted (increase `pool_size` in database.py)
2. Network issues between app and RDS
3. Insufficient database permissions
4. Disk full (check RDS storage)

**Solution:**
```python
# In src/services/database.py, increase pool size:
engine = create_async_engine(
    settings.database_url.replace("postgresql://", "postgresql+asyncpg://"),
    echo=settings.debug,
    pool_size=50,  # Increase from 20
    max_overflow=100,  # Increase from 40
)
```

### Problem: High costs

**Check costs:**
1. Go to AWS Cost Explorer
2. Filter by RDS service
3. Identify cost drivers

**Reduce costs:**
1. Downgrade instance size if utilization is low
2. Stop database during off-hours (development)
3. Reduce backup retention period
4. Delete old manual snapshots
5. Use Reserved Instances for production

---

## Summary Checklist

### AWS RDS Setup ✅
- [ ] Created RDS PostgreSQL database
- [ ] Configured security group (port 5432)
- [ ] Noted endpoint, username, password
- [ ] Enabled public access (if needed)
- [ ] Database status is "Available"

### Backend Configuration ✅
- [ ] Updated `.env` with RDS connection string
- [ ] Tested connection with `psql`
- [ ] Ran `init_price_history.sql` script
- [ ] Verified tables created
- [ ] Updated `main.py` to use `dual_collector`
- [ ] Updated `xexchange.py` endpoints
- [ ] Restarted application

### Verification ✅
- [ ] Collector status shows 100% success rate
- [ ] Database has price data
- [ ] Price history API returns data
- [ ] Logs show "dual-write" messages
- [ ] No error messages in logs

### Production Checklist ✅
- [ ] SSL/TLS enabled (`sslmode=require`)
- [ ] Secrets Manager for passwords
- [ ] CloudWatch alarms configured
- [ ] Backups enabled and tested
- [ ] Deletion protection enabled
- [ ] Security group restricted to app servers only
- [ ] Cost monitoring set up

---

## Next Steps

1. **Monitor for 24 hours**: Ensure collection runs smoothly
2. **Check costs**: Review AWS billing after first day
3. **Optimize if needed**: Adjust instance size based on metrics
4. **Set up alerts**: CloudWatch alarms for critical issues
5. **Document connection**: Save credentials securely (1Password, etc.)

Congratulations! You now have a production-grade dual-write price storage system running on AWS RDS! 🎉

Every price collected is instantly saved to both memory (fast queries) and AWS RDS (permanent storage).
