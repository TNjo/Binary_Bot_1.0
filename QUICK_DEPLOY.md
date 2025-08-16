# 🚀 Quick Cloud Deployment (5 Minutes)

Deploy your trading bot to the cloud in just 5 minutes! Choose your preferred platform:

## 🌟 Option 1: Railway (Recommended for Beginners)

**Why Railway**: Easiest deployment, automatic Git sync, $5/month

### Steps:
1. **Sign up**: Go to [railway.app](https://railway.app) → Sign in with GitHub
2. **Deploy**: Click "Deploy from GitHub repo" → Select your repo
3. **Configure**:
   ```
   DERIV_API_TOKEN → your_token_here
   DRY_RUN → true
   STAKE → 1
   MARKET_SYMBOL → R_100
   ```
4. **Deploy**: Click "Deploy" → Done! ✅

**Cost**: ~$5/month • **Setup time**: 2 minutes

---

## 🎨 Option 2: Render (Free Option)

**Why Render**: Free tier available, good for testing

### Steps:
1. **Sign up**: Go to [render.com](https://render.com) → Connect GitHub
2. **Create Service**: "Web Service" → Import your repo
3. **Settings**:
   - **Start Command**: `python deriv_digit_bot_embedded.py`
   - **Environment**: Add your `DERIV_API_TOKEN`
4. **Deploy**: Click "Create Web Service" → Done! ✅

**Cost**: Free (750 hours/month) • **Setup time**: 3 minutes

---

## ⚡ Option 3: DigitalOcean Apps (Professional)

**Why DO**: Reliable, professional, great performance

### Steps:
1. **Sign up**: [digitalocean.com](https://digitalocean.com) → Create account
2. **Create App**: Apps → "Create App" → GitHub → Select repo
3. **Plan**: Basic ($5/month)
4. **Environment Variables**: Add `DERIV_API_TOKEN`, `DRY_RUN=true`
5. **Deploy**: Click "Create Resources" → Done! ✅

**Cost**: $5/month • **Setup time**: 4 minutes

---

## 🏃‍♂️ Emergency 1-Click Deploy

**Don't have time? Use this template**:

1. Click: [![Deploy on Railway](https://railway.app/button.svg)](https://railway.app/new)
2. Add your `DERIV_API_TOKEN`
3. Done!

---

## 🔧 Configuration Checklist

Copy these environment variables to your chosen platform:

```bash
# Required
DERIV_API_TOKEN=your_token_from_deriv_app
DRY_RUN=true

# Trading Settings
STAKE=1
MARKET_SYMBOL=R_100
MAX_DAILY_LOSS=50

# Pattern Settings  
MIN_SUCCESS_COUNT=1
CSV_PATH=Ranked_100__Success_Patterns__All_Datasets_Combined_ (1).csv
```

---

## 🎯 First Time Setup Tips

### 1. Get Your API Token
- Go to [app.deriv.com/account/api-token](https://app.deriv.com/account/api-token)
- Create token with "Trading" permissions
- **Use Virtual Account first!**

### 2. Test Configuration
- Always start with `DRY_RUN=true`
- Use small stake amounts ($0.35-1)
- Monitor logs for first few hours

### 3. Go Live Checklist
- [ ] Virtual account tested ✅
- [ ] Small stake tested ✅  
- [ ] Monitoring setup ✅
- [ ] Daily loss limits set ✅

---

## 🔍 Monitoring Your Deployed Bot

### Railway
- Dashboard → Your App → "Logs" tab
- Real-time log streaming available

### Render  
- Dashboard → Your Service → "Logs" tab
- Email notifications for crashes

### DigitalOcean
- Apps → Your App → "Runtime Logs"
- Automatic restart on failures

---

## 🚨 Quick Troubleshooting

**Bot won't start?**
- ✅ Check `DERIV_API_TOKEN` is set
- ✅ Verify CSV files are uploaded
- ✅ Ensure `DRY_RUN=true` for testing

**No trades happening?**
- ✅ Check `MIN_SUCCESS_COUNT` (try 1)
- ✅ Verify market is active (`R_100` works 24/7)
- ✅ Monitor logs for pattern matches

**Connection issues?**
- ✅ Platform will auto-restart
- ✅ Check Deriv API status
- ✅ Verify internet connectivity

---

## 💡 Pro Tips

1. **Start Small**: Use `STAKE=0.35` for first live tests
2. **Monitor Daily**: Check logs and P&L regularly
3. **Scale Gradually**: Increase stake only after proven success
4. **Backup CSV**: Your patterns are valuable data!

---

## 📞 Quick Support

- **Platform Issues**: Check their status pages
- **Trading Issues**: Review bot logs
- **API Issues**: Visit [status.deriv.com](https://status.deriv.com)

---

**🎉 You're Ready!** Your bot will now run 24/7 in the cloud, automatically trading based on your patterns while you sleep!
