# Cloud Deployment Guide - AI Employee FTE (Optional Extension)

This guide covers deploying the AI Employee to cloud infrastructure for 24/7 operation.

**Note:** Cloud deployment is an optional extension beyond Gold Tier. The core AI Employee runs locally on your machine.

## Table of Contents

1. [Oracle Cloud Free Tier](#oracle-cloud-free-tier)
2. [AWS EC2](#aws-ec2)
3. [Docker Deployment](#docker-deployment)
4. [Vault Synchronization](#vault-synchronization)
5. [Health Monitoring](#health-monitoring)

---

## Oracle Cloud Free Tier

Oracle Cloud offers generous free tier resources suitable for running the AI Employee 24/7.

### Prerequisites

- Oracle Cloud account (free tier available)
- SSH key pair
- Basic Linux knowledge

### Step 1: Create VM Instance

1. Go to Oracle Cloud Console → Compute → Instances
2. Click "Create Instance"
3. Configure:
   - **Name**: `ai-employee-fte`
   - **Image**: Ubuntu 22.04 or 24.04
   - **Shape**: VM.Standard.E2.1.Micro (Free tier - 1 OCPU, 1GB RAM)
   - **SSH Keys**: Upload your public key
4. Click "Create"

### Step 2: Configure Security List

1. Go to Networking → Virtual Cloud Networks
2. Click your VCN → Security Lists → Default Security List
3. Add Ingress Rules:
   - **Port 22**: SSH (for management)
   - **Port 80**: HTTP (optional, for web dashboard)
   - **Port 443**: HTTPS (optional, for web dashboard)
   - **Port 8069**: Odoo (if running locally)

### Step 3: Connect and Setup

```bash
# SSH into the VM
ssh -i ~/.ssh/your_key ubuntu@<your-vm-ip>

# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Verify installation
docker --version
docker-compose --version
```

### Step 4: Deploy AI Employee

```bash
# Clone repository
git clone <your-repo-url>
cd Personal-Employee-FTE

# Copy environment file
cp .env.example .env

# Edit .env with your credentials
nano .env

# Deploy with Docker Compose
cd deployments/docker
docker-compose up -d

# Check status
docker-compose ps
docker-compose logs -f
```

### Step 5: Setup Auto-Start

```bash
# Enable Docker service
sudo systemctl enable docker
sudo systemctl start docker

# Create systemd service for AI Employee
sudo nano /etc/systemd/system/ai-employee.service
```

Add this content:

```ini
[Unit]
Description=AI Employee FTE
Requires=docker.service
After=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/home/ubuntu/Personal-Employee-FTE/deployments/docker
ExecStart=/usr/local/bin/docker-compose up -d
ExecStop=/usr/local/bin/docker-compose down
TimeoutStartSec=0

[Install]
WantedBy=multi-user.target
```

```bash
# Enable and start service
sudo systemctl daemon-reload
sudo systemctl enable ai-employee
sudo systemctl start ai-employee
sudo systemctl status ai-employee
```

---

## AWS EC2

### Prerequisites

- AWS account
- EC2 access
- Basic AWS knowledge

### Step 1: Launch EC2 Instance

1. Go to EC2 Console → Launch Instance
2. Configure:
   - **Name**: `ai-employee-fte`
   - **AMI**: Ubuntu Server 22.04 LTS
   - **Instance Type**: t2.micro (Free tier) or t3.small (recommended)
   - **Key Pair**: Select or create key pair
   - **Security Group**:
     - SSH (22) from your IP
     - HTTP (80) from anywhere (optional)
     - HTTPS (443) from anywhere (optional)
3. Launch Instance

### Step 2: Connect and Setup

```bash
# SSH into EC2
ssh -i your-key.pem ubuntu@<ec2-public-ip>

# Update and install Docker
sudo apt update && sudo apt upgrade -y
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

### Step 3: Deploy

Same as Oracle Cloud steps above.

---

## Docker Deployment (Local/Any Cloud)

### Quick Start

```bash
# Navigate to deployment directory
cd deployments/docker

# Copy environment file
cp ../../.env.example .env

# Edit environment variables
nano .env

# Build and start
docker-compose up -d --build

# View logs
docker-compose logs -f ai-employee

# Check health
docker-compose ps
```

### Environment Variables

Create a `.env` file with:

```bash
# Gmail API
GMAIL_CLIENT_ID=your_client_id
GMAIL_CLIENT_SECRET=your_client_secret
GMAIL_REFRESH_TOKEN=your_refresh_token

# Facebook Graph API
FACEBOOK_APP_ID=your_app_id
FACEBOOK_APP_SECRET=your_app_secret
FACEBOOK_PAGE_ID=your_page_id
FACEBOOK_ACCESS_TOKEN=your_access_token

# Odoo (if using external)
ODOO_URL=http://your-odoo-instance:8069
ODOO_DB=your_database
ODOO_USERNAME=admin@example.com
ODOO_PASSWORD=your_password

# Odoo Database Password (for local Odoo)
ODOO_DB_PASSWORD=secure_password_2026
```

---

## Vault Synchronization (Optional)

For advanced setups with cloud + local deployment, implement vault sync:

### Option 1: Git-based Sync

```bash
# On cloud VM - setup bare repo
mkdir -p /home/ubuntu/ai-employee-vault.git
cd /home/ubuntu/ai-employee-vault.git
git init --bare

# On local machine
cd /path/to/AI_Employee_Vault
git init
git remote add cloud ubuntu@<cloud-ip>:/home/ubuntu/ai-employee-vault.git

# Create .gitignore (already in project root)
# Push initial commit
git add .
git commit -m "Initial vault"
git push cloud main

# Setup auto-sync cron job
crontab -e
# Add: */5 * * * * cd /path/to/vault && git pull cloud main --rebase
```

### Option 2: Syncthing

```bash
# Install Syncthing on both machines
curl -s https://syncthing.net/install.sh | sh

# Start Syncthing
syncthing

# Access web UI: http://localhost:8384
# Add cloud device and share vault folder
```

### Option 3: Resilio Sync

```bash
# Install Resilio Sync
# Follow setup at: https://www.resilio.com/individuals/
# Share vault folder between devices
```

---

## Health Monitoring

### Built-in Health Checks

The Watchdog process provides health monitoring:

```bash
# Check health status
docker-compose exec ai-employee python orchestrator/watchdog.py /app/AI_Employee_Vault --report

# View health log
docker-compose logs ai-employee | grep -i health
```

### External Monitoring (Uptime Kuma)

```yaml
# Add to docker-compose.yml
services:
  uptime-kuma:
    image: louislam/uptime-kuma:1
    container_name: uptime_kuma
    restart: unless-stopped
    volumes:
      - kuma_data:/app
    ports:
      - "3001:3001"
    networks:
      - ai_employee_network

volumes:
  kuma_data:
```

Access at: `http://<your-ip>:3001`

### Prometheus + Grafana (Advanced)

```yaml
# Add to docker-compose.yml
services:
  prometheus:
    image: prom/prometheus:latest
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus_data:/prometheus
    ports:
      - "9090:9090"

  grafana:
    image: grafana/grafana:latest
    volumes:
      - grafana_data:/var/lib/grafana
    ports:
      - "3000:3000"
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
    depends_on:
      - prometheus
```

---

## Troubleshooting

### Container Won't Start

```bash
# Check logs
docker-compose logs ai-employee

# Check resource usage
docker stats

# Restart services
docker-compose restart
```

### Vault Sync Issues

```bash
# Force git sync
cd /path/to/vault
git fetch --all
git reset --hard origin/main
```

### High Memory Usage

```bash
# Check memory
docker stats

# Reduce max iterations
# Edit .env: RALPH_MAX_ITERATIONS=5
docker-compose restart
```

---

## Cost Estimates

| Provider | Instance | Monthly Cost |
|----------|----------|--------------|
| Oracle Cloud | VM.Standard.E2.1.Micro | FREE |
| AWS | t2.micro | FREE (12 months) |
| AWS | t3.small | ~$15/month |
| DigitalOcean | Basic Droplet | ~$6/month |
| Linode | Nanode | ~$5/month |

---

## Security Best Practices

1. **Never commit .env files**
2. **Use SSH keys, not passwords**
3. **Enable firewall (ufw)**
4. **Regular security updates**
5. **Use HTTPS for web access**
6. **Rotate credentials monthly**
7. **Monitor access logs**
8. **Backup vault regularly**

```bash
# Enable firewall
sudo ufw enable
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# Setup automatic security updates
sudo apt install unattended-upgrades
sudo dpkg-reconfigure --priority=low unattended-upgrades
```

---

## Next Steps

1. ✅ Deploy to cloud VM
2. ✅ Configure vault synchronization
3. ✅ Setup health monitoring
4. ✅ Configure alerts (email/SMS)
5. ✅ Setup backup strategy
6. ✅ Document runbook for operations

---

*For support, refer to the main README.md or hackathon documentation.*
