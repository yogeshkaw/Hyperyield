# AWS RDS Setup Checklist

## Pre-Setup Information

- [ ] AWS Account logged in
- [ ] Region selected: ________________
- [ ] Tier chosen: [ ] Free tier (t3.micro) [ ] Production (t3.medium)

## Step 1: Create Database

- [ ] Navigated to RDS Console
- [ ] Clicked "Create database"
- [ ] Selected Standard create
- [ ] Engine: PostgreSQL 15.x
- [ ] Template chosen
- [ ] Settings configured:
  - DB identifier: `hyperyield-db`
  - Master username: `hyperyield_admin`
  - Master password: ________________ (SAVE THIS!)
- [ ] Instance size selected
- [ ] Storage: 20 GB, autoscaling enabled
- [ ] Public access: **Yes** (for development)
- [ ] Database name: `hyperyield`
- [ ] Backup enabled: 7 days
- [ ] Encryption enabled
- [ ] Deletion protection enabled
- [ ] Clicked "Create database"
- [ ] Waited for "Available" status (~10 mins)

## Step 2: Get Connection Details

From RDS Console → Databases → hyperyield-db:

- [ ] Endpoint copied: ________________________________
- [ ] Port noted: 5432
- [ ] Master username: hyperyield_admin
- [ ] Master password: (from Step 1)

## Step 3: Configure Security Group

- [ ] Clicked on VPC security group
- [ ] Clicked "Edit inbound rules"
- [ ] Added rule:
  - Type: PostgreSQL
  - Port: 5432
  - Source: My IP (or custom IP)
  - Description: Development access
- [ ] Clicked "Save rules"

## Step 4: Test Connection

```bash
# Replace with your actual values
psql "postgresql://hyperyield_admin:PASSWORD@ENDPOINT:5432/hyperyield"
```

- [ ] Connection successful
- [ ] Typed `\q` to exit

## Step 5: Update .env File

```bash
DATABASE_URL=postgresql://hyperyield_admin:PASSWORD@ENDPOINT:5432/hyperyield
```

- [ ] Updated .env file
- [ ] Verified no spaces/typos
- [ ] File saved

## Step 6: Initialize Database

```bash
psql "postgresql://hyperyield_admin:PASSWORD@ENDPOINT:5432/hyperyield" -f scripts/init_price_history.sql
```

- [ ] Script ran successfully
- [ ] Saw "Price History Tables Created Successfully!"
- [ ] No errors shown

## Step 7: Restart Application

```bash
source venv/bin/activate
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

- [ ] Application started
- [ ] Saw "Dual-write price collector started"
- [ ] No database connection errors

## Step 8: Verify Everything Works

```bash
curl http://localhost:8000/api/xexchange/collector/status
```

- [ ] Response shows dual-write mode
- [ ] Database success_rate: "100.0%"
- [ ] writes_failed: 0

```bash
# After 2-3 minutes
psql "postgresql://..." -c "SELECT COUNT(*) FROM token_price_history;"
```

- [ ] COUNT > 0 (has data!)

## Success! 🎉

- [ ] Data collecting every 60 seconds
- [ ] Writing to memory + AWS RDS
- [ ] 100% data safety achieved
- [ ] Production-ready setup complete

## Notes & Credentials

**SAVE THESE SECURELY:**

```
AWS Region: ________________
RDS Endpoint: ________________________________
Database Name: hyperyield
Username: hyperyield_admin
Password: ________________
Security Group ID: ________________
```

**Cost Estimate:**
- Free tier (t3.micro): $0/month (first 12 months)
- Production (t3.medium): ~$60-80/month

**Next Steps:**
- Monitor for 24 hours
- Set up CloudWatch alarms
- Review AWS billing dashboard
- Add more tokens to track
