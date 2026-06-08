# 🚀 DEPLOYMENT GUIDE - Maruvaalvu AI Chatbot

## Quick Start (5 minutes)

### Option 1: Local Testing (Recommended First)
```bash
# 1. Navigate to project folder
cd "c:\Users\lokes\Downloads\PSG_Maruvalavu Nursing website"

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start the Flask server
python app.py

# 4. Open in browser
# Go to: http://localhost:5000
```

**Output when successful:**
```
* Running on http://localhost:5000
* WARNING: This is a development server. Do not use it in production.
```

---

## Deploy to Production

### Option A: Windows Server / Self-Hosted

#### **Step 1: Prepare Requirements**
```bash
# Install Python 3.8+ (if not already installed)
# Download from: https://www.python.org/downloads/

# Verify Python installation
python --version

# Install required packages
pip install -r requirements.txt
```

#### **Step 2: Configure API Keys**
Create a `.env` file in the project root:
```
OPENROUTER_API_KEY=your_api_key_here
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
MODEL=openai/gpt-3.5-turbo
```

Or set environment variables:
```bash
# Windows PowerShell
$env:OPENROUTER_API_KEY="your_api_key_here"
$env:OPENROUTER_BASE_URL="https://openrouter.ai/api/v1"
$env:MODEL="openai/gpt-3.5-turbo"

# Then run
python app.py
```

#### **Step 3: Use Production Server (Gunicorn)**
```bash
# Install gunicorn
pip install gunicorn

# Run Flask app with gunicorn
gunicorn --workers 4 --bind 0.0.0.0:5000 app:app
```

This will:
- Run on all network interfaces (0.0.0.0:5000)
- Use 4 worker processes
- Handle multiple concurrent users

#### **Step 4: Use Nginx as Reverse Proxy (Optional)**
Create `nginx.conf`:
```nginx
upstream flask_app {
    server localhost:5000;
}

server {
    listen 80;
    server_name your_domain.com;

    location / {
        proxy_pass http://flask_app;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

### Option B: Cloud Deployment

#### **1. Heroku Deployment**

**Step 1: Create Procfile**
```
web: gunicorn app:app
```

**Step 2: Create requirements.txt** (already exists)

**Step 3: Deploy**
```bash
# Install Heroku CLI
# Download from: https://devcenter.heroku.com/articles/heroku-cli

# Login to Heroku
heroku login

# Create Heroku app
heroku create your-app-name

# Set environment variables
heroku config:set OPENROUTER_API_KEY=your_api_key_here

# Deploy
git push heroku main

# View logs
heroku logs --tail
```

**Access:** `https://your-app-name.herokuapp.com`

---

#### **2. AWS Deployment (EC2)**

**Step 1: Launch EC2 Instance**
- Instance Type: t2.micro (free tier eligible)
- OS: Ubuntu 20.04 LTS
- Security Group: Allow ports 80, 443, 22

**Step 2: Connect and Setup**
```bash
# SSH into instance
ssh -i your-key.pem ubuntu@your-instance-ip

# Update Ubuntu
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install python3-pip python3-venv nginx

# Clone or upload project
git clone your-repo-url
cd your-project

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install Python packages
pip install -r requirements.txt
pip install gunicorn

# Set environment variables
export OPENROUTER_API_KEY="your_api_key"
export OPENROUTER_BASE_URL="https://openrouter.ai/api/v1"
export MODEL="openai/gpt-3.5-turbo"
```

**Step 3: Create Systemd Service**
Create `/etc/systemd/system/maruvaalvu.service`:
```ini
[Unit]
Description=Maruvaalvu AI Chatbot
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/your-project
Environment="OPENROUTER_API_KEY=your_api_key"
ExecStart=/home/ubuntu/your-project/venv/bin/gunicorn --workers 4 --bind 127.0.0.1:5000 app:app

[Install]
WantedBy=multi-user.target
```

**Step 4: Enable and Start Service**
```bash
sudo systemctl daemon-reload
sudo systemctl enable maruvaalvu
sudo systemctl start maruvaalvu
sudo systemctl status maruvaalvu
```

**Step 5: Configure Nginx**
Create `/etc/nginx/sites-available/default`:
```nginx
server {
    listen 80 default_server;
    listen [::]:80 default_server;

    server_name _;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Restart Nginx:
```bash
sudo systemctl restart nginx
```

---

#### **3. DigitalOcean App Platform (Easiest)**

**Step 1: Connect GitHub Repository**
- Sign up at digitalocean.com
- Go to App Platform
- Connect your GitHub repo

**Step 2: Configure App Spec**
```yaml
name: maruvaalvu-chatbot
services:
- name: web
  github:
    repo: your-username/your-repo
    branch: main
  build_command: pip install -r requirements.txt
  run_command: gunicorn --workers 4 --bind 0.0.0.0:8080 app:app
  http_port: 8080
  envs:
  - key: OPENROUTER_API_KEY
    scope: RUN_AND_BUILD_TIME
    value: ${OPENROUTER_API_KEY}
```

**Step 3: Deploy**
- Set environment variables in DigitalOcean dashboard
- Click "Deploy" button
- Done!

---

#### **4. Google Cloud Run (Serverless)**

**Step 1: Create Dockerfile**
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt requirements.txt
RUN pip install -r requirements.txt

COPY . .

ENV OPENROUTER_API_KEY=${OPENROUTER_API_KEY}
ENV PORT=8080

CMD exec gunicorn --bind :$PORT --workers 1 --threads 8 app:app
```

**Step 2: Build and Deploy**
```bash
# Install Google Cloud CLI
# Download from: https://cloud.google.com/sdk/docs/install

# Login
gcloud auth login

# Create a project
gcloud projects create maruvaalvu-chatbot

# Build Docker image
gcloud builds submit --tag gcr.io/maruvaalvu-chatbot/chatbot

# Deploy to Cloud Run
gcloud run deploy maruvaalvu \
  --image gcr.io/maruvaalvu-chatbot/chatbot \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars OPENROUTER_API_KEY=your_api_key
```

---

## Deployment Checklist

### Pre-Deployment
- [ ] Test locally: `python app.py`
- [ ] Verify API key works
- [ ] Test all conversation flows:
  - [ ] Introduction (3 lines)
  - [ ] Alcohol questions (6 questions)
  - [ ] Smoking questions (6 questions)
  - [ ] Substance questions (6 questions)
  - [ ] Tips delivery with helpline
  - [ ] Support phase questions
- [ ] Check bilingual responses (English + Tamil)
- [ ] Verify button UI (circular, blue, professional icon)

### During Deployment
- [ ] Set OPENROUTER_API_KEY environment variable
- [ ] Configure BASE_URL and MODEL if needed
- [ ] Test API endpoints:
  ```bash
  # Initial message
  curl http://your-domain/api/initial-message
  
  # Chat endpoint
  curl -X POST http://your-domain/api/chat \
    -H "Content-Type: application/json" \
    -d '{"message":"Hello","conversation_id":"test123"}'
  ```
- [ ] Verify HTTPS/SSL certificate (production)
- [ ] Test chat widget loads properly
- [ ] Test on mobile devices

### Post-Deployment
- [ ] Monitor error logs
- [ ] Check API usage/costs
- [ ] Set up automated backups (if needed)
- [ ] Configure monitoring/alerts
- [ ] Document support contact info

---

## Environment Variables

### Required
```
OPENROUTER_API_KEY    # Your API key from openrouter.ai
OPENROUTER_BASE_URL   # https://openrouter.ai/api/v1
MODEL                 # openai/gpt-3.5-turbo (or other model)
```

### Optional
```
DEBUG                 # Set to True for development
FLASK_ENV             # development or production
```

### How to Set

**Windows (Permanent):**
```
System Properties → Environment Variables → New
```

**Windows (PowerShell Session):**
```powershell
$env:OPENROUTER_API_KEY = "your_key"
```

**Linux/Mac (Temporary):**
```bash
export OPENROUTER_API_KEY="your_key"
```

**Linux/Mac (.env file):**
Create `.env` in project root:
```
OPENROUTER_API_KEY=your_key
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
MODEL=openai/gpt-3.5-turbo
```

---

## Recommended Deployment Path

### Stage 1: Local Testing (You Are Here)
```bash
python app.py
# Visit: http://localhost:5000
```

### Stage 2: VPS/Self-Hosted (Recommended for Organizations)
```bash
# Use Gunicorn + Nginx on a cheap VPS ($5-10/month)
# - Full control
# - Better security
# - No vendor lock-in
```

### Stage 3: Cloud Platform (Recommended for Scale)
```bash
# DigitalOcean App Platform or AWS
# - Automatic scaling
# - Built-in monitoring
# - Easy SSL/HTTPS
```

---

## Monitoring & Maintenance

### View Logs
```bash
# Local
tail -f ./logs/app.log

# Heroku
heroku logs --tail

# DigitalOcean
doctl apps logs your-app-id

# AWS EC2
sudo journalctl -u maruvaalvu -f
```

### Monitor API Usage
```bash
# Check OpenRouter dashboard at https://openrouter.ai/
# Monitor token usage
# Set budget limits if needed
```

### Uptime Monitoring
Use services like:
- **Uptime Robot** (free): Monitors site uptime every 5 minutes
- **Pingdom**: Advanced monitoring
- **NewRelic**: Full application monitoring

---

## Troubleshooting

### Port Already in Use
```bash
# Find process using port 5000
netstat -ano | findstr :5000

# Kill process
taskkill /PID <PID> /F

# Or use different port
python app.py --port 8000
```

### API Key Invalid
```bash
# Verify key is set
echo %OPENROUTER_API_KEY%  # Windows
echo $OPENROUTER_API_KEY   # Linux/Mac

# Test API
curl -X POST https://openrouter.ai/api/v1/chat/completions \
  -H "Authorization: Bearer YOUR_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"openai/gpt-3.5-turbo","messages":[{"role":"user","content":"test"}]}'
```

### CORS Errors
- Add proper CORS headers (already done in app.py)
- Check frontend URL matches backend configuration

### Chat Not Working
1. Check browser console (F12)
2. Check Flask logs
3. Verify API connection
4. Test API endpoint directly with curl

---

## Security Best Practices

1. **Never commit API keys**
   ```bash
   # Add to .gitignore
   echo ".env" >> .gitignore
   ```

2. **Use HTTPS in production**
   ```bash
   # Use Let's Encrypt for free SSL
   # Or configure in DigitalOcean/AWS
   ```

3. **Rate limiting**
   ```python
   # Add to app.py if needed
   from flask_limiter import Limiter
   limiter = Limiter(app, key_func=lambda: request.remote_addr)
   ```

4. **Update dependencies regularly**
   ```bash
   pip install --upgrade -r requirements.txt
   ```

5. **Monitor logs for suspicious activity**

---

## Cost Estimation

| Platform | Monthly Cost | Notes |
|----------|-------------|-------|
| Local/Self-Hosted | $0 | Your own computer |
| AWS EC2 t2.micro | $0-10 | Free tier + overages |
| DigitalOcean Droplet | $5+ | Cheapest option |
| Heroku | $7+ | Simplest deployment |
| AWS | Variable | Scales automatically |
| Google Cloud Run | Pay-per-use | Cheapest for low traffic |

---

## Next Steps

1. **Immediate (Now):**
   - [ ] Test locally: `python app.py`
   - [ ] Verify chatbot works
   - [ ] Check API key validity

2. **Short Term (This Week):**
   - [ ] Choose deployment platform
   - [ ] Set up environment variables
   - [ ] Deploy to staging
   - [ ] Test all features

3. **Medium Term (This Month):**
   - [ ] Monitor performance
   - [ ] Gather feedback
   - [ ] Optimize if needed
   - [ ] Deploy to production

4. **Long Term (Monthly):**
   - [ ] Regular backups
   - [ ] Security updates
   - [ ] Performance monitoring
   - [ ] User analytics

---

## Support & Resources

- **OpenRouter Docs:** https://openrouter.ai/docs
- **Flask Documentation:** https://flask.palletsprojects.com/
- **Deployment Guides:**
  - Heroku: https://devcenter.heroku.com/
  - AWS: https://aws.amazon.com/getting-started/
  - DigitalOcean: https://docs.digitalocean.com/

---

## Quick Links

- 📍 **Local:** http://localhost:5000
- 🔑 **Get API Key:** https://openrouter.ai/keys
- 📊 **OpenRouter Dashboard:** https://openrouter.ai/
- 🏥 **Hospital Helpline:** +91-422-4367000

---

*Deployment Guide - Maruvaalvu AI Chatbot*
*Version: 2.0*
*Last Updated: February 15, 2026*
