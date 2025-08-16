# 🚀 Cloud Deployment Guide for Deriv Trading Bot

This guide shows you how to deploy your trading bot to various cloud platforms for 24/7 operation.

## 📋 Prerequisites

1. **API Token**: Get your Deriv API token from [https://app.deriv.com/account/api-token](https://app.deriv.com/account/api-token)
2. **Virtual Account**: Strongly recommended for testing - create one at [https://app.deriv.com](https://app.deriv.com)
3. **Your CSV Files**: The pattern files need to be included in deployment

## 🐳 Option 1: Docker (Any Cloud Provider)

### Quick Start with Docker Compose

1. **Clone your project** to your local machine
2. **Copy environment template**:
   ```bash
   cp env.example .env
   ```
3. **Edit `.env` file** with your settings:
   ```bash
   DERIV_API_TOKEN=your_actual_token_here
   DRY_RUN=true  # Set to false for live trading
   STAKE=1
   ```
4. **Run locally first** (for testing):
   ```bash
   docker-compose up --build
   ```
5. **Deploy to cloud** using your provider's Docker support

### Build and Push to Docker Hub

```bash
# Build the image
docker build -t your-username/deriv-bot .

# Push to Docker Hub
docker login
docker push your-username/deriv-bot
```

## ☁️ Option 2: Railway (Easiest)

Railway is perfect for beginners - automatic deployments from Git!

### Steps:

1. **Sign up** at [railway.app](https://railway.app)
2. **Connect your GitHub** repository
3. **Add environment variables**:
   ```
   DERIV_API_TOKEN=your_token_here
   DRY_RUN=true
   STAKE=1
   MARKET_SYMBOL=R_100
   ```
4. **Deploy**: Railway automatically builds and deploys!

### Cost: ~$5/month for basic usage

## 🎨 Option 3: Render (Free Tier Available)

Great free option with automatic deployments.

### Steps:

1. **Sign up** at [render.com](https://render.com)
2. **Create Web Service** from GitHub repo
3. **Build settings**:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `python deriv_digit_bot_embedded.py`
4. **Add environment variables** in Render dashboard
5. **Deploy**

### Cost: Free for 750 hours/month

## ⚡ Option 4: DigitalOcean App Platform

Professional platform with great performance.

### Steps:

1. **Sign up** at [digitalocean.com](https://digitalocean.com)
2. **Create App** → Import from GitHub
3. **Configure**:
   - Instance Size: Basic ($5/month)
   - Environment Variables: Add your tokens
4. **Deploy**

### Cost: Starting at $5/month

## 🏗️ Option 5: Google Cloud Run

Pay-per-use serverless platform.

### Steps:

1. **Build container**:
   ```bash
   gcloud builds submit --tag gcr.io/YOUR-PROJECT/deriv-bot
   ```
2. **Deploy**:
   ```bash
   gcloud run deploy --image gcr.io/YOUR-PROJECT/deriv-bot \
     --platform managed --region us-central1 \
     --set-env-vars DERIV_API_TOKEN=your_token
   ```

### Cost: Pay only when running (~$1-5/month typical usage)

## 🔧 Option 6: AWS ECS Fargate

Enterprise-grade container service.

### Steps:

1. **Push to ECR**: Upload Docker image to AWS ECR
2. **Create ECS Service**: Configure container with environment variables
3. **Set up CloudWatch**: For logging and monitoring

### Cost: ~$15-30/month depending on usage

## 🔒 Security Best Practices

### Environment Variables Setup

**Never hard-code secrets!** Always use environment variables:

```bash
# Required
DERIV_API_TOKEN=your_actual_token_here

# Recommended Settings
DRY_RUN=true           # Start with simulation
MARKET_SYMBOL=R_100    # Synthetic market
STAKE=1               # Small stake for testing
MAX_DAILY_LOSS=50     # Conservative loss limit
```

### API Token Security

1. **Use Virtual Account** tokens for testing
2. **Set token permissions** to minimum required
3. **Rotate tokens** regularly
4. **Monitor usage** in Deriv dashboard

## 📊 Monitoring Your Bot

### Logs Access

- **Railway**: View logs in dashboard
- **Render**: Logs tab in service dashboard  
- **DigitalOcean**: Runtime logs section
- **Docker**: `docker logs container-name`

### Health Monitoring

The bot includes automatic health checks and will restart on failures.

### Key Metrics to Monitor

- **Daily P&L**: Track profit/loss
- **Pattern Performance**: Which patterns work best
- **Error Rates**: Connection issues, API errors
- **Resource Usage**: Memory and CPU

## 🚨 Troubleshooting

### Common Issues

1. **"API Token Required"**: Set `DERIV_API_TOKEN` environment variable
2. **"CSV File Not Found"**: Ensure CSV files are included in deployment
3. **Connection Errors**: Check internet connectivity and Deriv API status
4. **Memory Issues**: Increase container memory limits

### Getting Help

1. **Check logs** first for error messages
2. **Verify environment variables** are set correctly
3. **Test locally** with Docker Compose before deploying
4. **Monitor Deriv API status**: [status.deriv.com](https://status.deriv.com)

## 💡 Recommended Setup for Beginners

1. **Start with Railway** (easiest deployment)
2. **Use Virtual Account** for testing
3. **Set DRY_RUN=true** initially
4. **Low stake** for first live tests ($0.35-1)
5. **Monitor closely** for first few days

## 🎯 Production Checklist

- [ ] Virtual account tested successfully  
- [ ] Environment variables configured
- [ ] Monitoring/alerting set up
- [ ] Backup strategy for CSV files
- [ ] Daily loss limits configured
- [ ] API token permissions verified
- [ ] Health checks working

## 📈 Scaling Up

Once comfortable:
- Increase stake size gradually
- Add multiple market symbols
- Implement advanced monitoring
- Consider load balancing for multiple bots

---

**⚠️ Important**: Always test with a virtual account first! Start with small stakes and monitor closely.

**🔥 Pro Tip**: Use Railway for beginners, DigitalOcean for more control, Google Cloud Run for cost optimization.
