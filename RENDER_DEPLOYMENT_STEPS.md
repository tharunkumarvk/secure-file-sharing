# 🚀 RENDER DEPLOYMENT GUIDE

## Complete Step-by-Step Instructions

### ✅ Prerequisites (Already Done!)
- ✅ Application is tested and working locally
- ✅ AWS credentials configured
- ✅ Git repository initialized

---

## 📋 WHAT YOU NEED TO DO:

### Step 1: Create GitHub Repository (5 minutes)

1. **Go to GitHub**: https://github.com
2. **Sign in** (or create free account if you don't have one)
3. **Create new repository**:
   - Click the `+` icon → "New repository"
   - Name: `secure-file-sharing` (or any name you like)
   - Description: "Cloud-based secure file sharing with encryption"
   - **Important**: Keep it **Private** (to protect your code)
   - **Don't** initialize with README (we already have files)
   - Click "Create repository"

4. **Copy the repository URL** - you'll see something like:
   ```
   https://github.com/YOUR_USERNAME/secure-file-sharing.git
   ```

**What I need from you**: Your GitHub repository URL

---

### Step 2: Push Code to GitHub (2 minutes)

After you give me your GitHub URL, I'll help you push the code. Or you can run:

```powershell
# I'll provide the exact commands once you give me your GitHub URL
git add .
git commit -m "Initial commit - Secure file sharing system"
git branch -M main
git remote add origin YOUR_GITHUB_URL
git push -u origin main
```

---

### Step 3: Create Render Account (2 minutes)

1. **Go to Render**: https://render.com
2. **Sign up for free** using your GitHub account
   - Click "Get Started for Free"
   - Click "Sign up with GitHub"
   - Authorize Render to access GitHub

**What I need from you**: Just confirm you created the account

---

### Step 4: Deploy on Render (5 minutes)

Once your code is on GitHub and you have a Render account:

1. **In Render Dashboard**:
   - Click "New +" → "Web Service"
   - Click "Connect a repository"
   - Find and select your `secure-file-sharing` repository
   - Click "Connect"

2. **Configure the service**:
   - **Name**: `secure-file-sharing` (or any name)
   - **Region**: Choose closest to you (Oregon, Frankfurt, Singapore, etc.)
   - **Branch**: `main`
   - **Root Directory**: Leave empty
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - **Instance Type**: **Free** (select "Free")

3. **Add Environment Variables** (Click "Advanced"):

   Add these one by one (I'll provide the exact values separately):

   | Key | Value |
   |-----|-------|
   | `AWS_ACCESS_KEY_ID` | Your AWS Access Key |
   | `AWS_SECRET_ACCESS_KEY` | Your AWS Secret Key |
   | `AWS_REGION` | `us-east-1` |
   | `S3_BUCKET_NAME` | Your S3 Bucket Name |
   | `DYNAMODB_TABLE_NAME` | `shared_content` |
   | `MASTER_ENCRYPTION_KEY` | Your Generated Encryption Key |
   | `MAX_FILE_SIZE_MB` | `100` |
   | `DEFAULT_EXPIRY_HOURS` | `24` |
   | `DEFAULT_MAX_DOWNLOADS` | `5` |
   | `ACCESS_CODE_LENGTH` | `12` |

4. **Click "Create Web Service"**

5. **Wait 2-5 minutes** for deployment

---

## 🎉 After Deployment

### Your API will be live at:
```
https://secure-file-sharing-xxxx.onrender.com
```
(Render will show you the exact URL)

### Test your deployed API:
```
https://your-app.onrender.com/docs
```

### Share with others:
Anyone can now access your deployed API from any device!

---

## 📝 QUICK CHECKLIST

- [ ] Create GitHub account (if needed)
- [ ] Create new GitHub repository
- [ ] Copy repository URL
- [ ] **Give me the URL** (I'll help push the code)
- [ ] Create Render account using GitHub
- [ ] Create new Web Service in Render
- [ ] Connect your GitHub repository
- [ ] Add all environment variables
- [ ] Click "Create Web Service"
- [ ] Wait for deployment
- [ ] Test at your-app.onrender.com/docs

---

## 🆘 WHAT I NEED FROM YOU:

### Right now, I just need:

1. **Your GitHub repository URL** - Create it following Step 1 above
   - Example: `https://github.com/yourusername/secure-file-sharing.git`

That's it! Once you give me the GitHub URL, I'll:
- ✅ Add all files to git
- ✅ Create the commit
- ✅ Push everything to GitHub
- ✅ Give you the exact Render deployment steps

---

## 💡 Tips:

- **Free Tier Limits**: 
  - Render Free: 750 hours/month (enough for 24/7 uptime)
  - May sleep after 15 mins of inactivity (first request wakes it up)
  
- **Custom domain**: Can add later in Render settings (optional)

- **Monitoring**: Render provides logs and metrics

---

## Alternative: I Can Create a Deploy Button

If you want even easier deployment, I can create a "Deploy to Render" button that does everything in one click!

---

**Ready? Just create your GitHub repository and give me the URL!** 🚀
