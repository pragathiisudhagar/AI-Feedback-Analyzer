# Quick Deployment Checklist

## Before Deploying to Render

### 1. Prepare Local Code
- [ ] All files committed to git
- [ ] `.env` file NOT committed (check `.gitignore`)
- [ ] `render.yaml` created
- [ ] `gunicorn` added to `requirements.txt`

### 2. Get API Keys
- [ ] Create OpenAI API key at https://platform.openai.com/api-keys
- [ ] Copy the key (starts with `sk-proj-`)

### 3. Set Up GitHub
```bash
# Initialize git (run once)
git init
git add .
git commit -m "Initial commit: AI Feedback Analyzer"

# Create repo on GitHub, then:
git remote add origin https://github.com/YOUR_USERNAME/ai-feedback-analyzer.git
git branch -M main
git push -u origin main
```

## Render Deployment Steps

### Step 1: Create Render Account
- Go to https://render.com
- Click "Sign up with GitHub" (easiest)
- Authorize GitHub access

### Step 2: Deploy Web Service
1. Click **"New +"** → **"Web Service"**
2. Connect your GitHub repo
3. Fill in:
   - **Name**: `ai-feedback-analyzer`
   - **Build Command**: `pip install -r requirements.txt && flask db upgrade`
   - **Start Command**: `gunicorn run:app`
   - **Instance Type**: Free

### Step 3: Add Environment Variables
In Render Web Service settings, add:
```
FLASK_ENV=production
OPENAI_API_KEY=sk-proj-xxxx...
AI_PROVIDER=openai
```
(Leave `DATABASE_URL` for PostgreSQL step)

### Step 4: Create PostgreSQL Database
1. Click **"New +"** → **"PostgreSQL"**
2. **Name**: `feedback-db`
3. **Plan**: Free tier
4. Copy the **Internal Database URL**
5. Add to Web Service environment:
   ```
   DATABASE_URL=<paste-internal-url>
   ```

### Step 5: Trigger Deployment
- Click **"Deploy"** on Web Service
- Wait 5-10 minutes
- Check logs for errors

### Step 6: Test Deployment
- Visit: `https://ai-feedback-analyzer.onrender.com`
- Register a test account
- Submit feedback
- Access `/admin` (create admin user in Render shell if needed)

## If Deployment Fails

### Check Logs
- In Render Dashboard → Web Service → Logs
- Look for specific error messages

### Common Issues
| Problem | Solution |
|---------|----------|
| "Build failed" | Check Python version, missing dependencies |
| "Database connection error" | Verify DATABASE_URL is set correctly |
| "ModuleNotFoundError" | Clear build cache in Render settings |
| "Port error" | Ensure start command is `gunicorn run:app` |

### Rebuild
- Settings → Clear Build Cache → Deploy

## Post-Deployment

### Enable Auto-Deploy
1. Web Service Settings → Auto-Deploy: `Yes`
2. Now any GitHub push triggers automatic deployment

### Monitor
- Check logs regularly
- Monitor API usage at OpenAI dashboard
- Set up email notifications in Render

### Custom Domain (Optional)
1. Add custom domain in Render Web Service settings
2. Update DNS records at your domain registrar

## Support
- Render Docs: https://render.com/docs
- Flask Docs: https://flask.palletsprojects.com
- GitHub Issues: Create issue in your repo

---

**Estimated Cost**: $0/month (free tier) or ~$7-15/month (paid tier for always-on)
