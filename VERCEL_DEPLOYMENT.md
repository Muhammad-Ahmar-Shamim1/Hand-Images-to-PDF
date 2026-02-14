# 🚀 Vercel Deployment Guide

## PDF OCR Text Extractor - Vercel Ready

This project is configured for **Vercel deployment** with a REST API backend and beautiful HTML frontend.

---

## 📋 Prerequisites

- [Git](https://git-scm.com/)
- [Vercel Account](https://vercel.com/signup) (Free)
- [GitHub Account](https://github.com/signup) (Free)

---

## 🔧 Deployment Steps

### 1. Push to GitHub

```bash
# Initialize git (if not already done)
git init
git add .
git commit -m "Initial commit: PDF OCR Extractor for Vercel"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/pdf-ocr-extractor.git
git push -u origin main
```

### 2. Deploy to Vercel

**Option A: Using Vercel CLI**

```bash
npm install -g vercel
vercel login
vercel
```

**Option B: Using Vercel Dashboard (Easiest)**

1. Go to [Vercel Dashboard](https://vercel.com/dashboard)
2. Click **"Add New..." → "Project"**
3. Click **"Import Git Repository"**
4. Search for your repository `pdf-ocr-extractor`
5. Click **"Import"**
6. Click **"Deploy"**

---

## ⚙️ Vercel Configuration

The `vercel.json` file is already configured with:

```json
{
  "buildCommand": "pip install -r requirements.txt",
  "env": {
    "PYTHON_VERSION": "3.10"
  },
  "functions": {
    "app.py": {
      "maxDuration": 60,
      "memory": 3008
    }
  },
  "rewrites": [
    {
      "source": "/api/(.*)",
      "destination": "/app.py"
    }
  ]
}
```

---

## 📁 Project Structure for Vercel

```
pdf-ocr-extractor/
├── app.py                 # Flask API
├── vercel.json           # Vercel config
├── requirements.txt      # Dependencies
├── .gitignore           # Git ignore
├── public/
│   └── index.html       # Frontend UI
├── processor.py         # Core OCR logic
├── config.py            # Configuration
├── pdf_ocr_extractor.py # OCR engine
├── output_formatter.py  # Output formatting
└── word_export.py       # Word export
```

---

## 🌐 API Endpoints

Once deployed, your app will be available at:
```
https://your-project.vercel.app
```

### API Routes:

- **GET `/`** - Home page (HTML)
- **POST `/api/extract`** - Extract text from PDF
  - Parameters: `file`, `engine`, `fast_mode`
  - Returns: JSON with extracted text

- **POST `/api/extract/docx`** - Extract and download as DOCX
  - Parameters: `file`, `engine`, `fast_mode`
  - Returns: DOCX file

- **GET `/api/health`** - Health check

---

## 🚦 Environment Variables

No environment variables required! The app works with defaults.

Optional environment variables you can set in Vercel Dashboard:

```
PYTESSERACT_PATH = /path/to/tesseract (if custom)
POPPLER_PATH = /path/to/poppler (if custom)
```

---

## ⚠️ Important Notes

### System Dependencies

Vercel's Python runtime includes:
- ✅ Tesseract OCR (pre-installed)
- ✅ Poppler (pre-installed)

You **don't** need to install these manually!

### File Size Limits

- **Upload limit:** 25 MB (Vercel function)
- **Processing time:** 60 seconds max per request
- **Memory:** 3 GB available

For files > 2 MB, always use **Fast Mode**!

---

## 📊 Monitor Your Deployment

1. Go to [Vercel Dashboard](https://vercel.com/dashboard)
2. Click on your project
3. View:
   - **Deployments** - Deployment history
   - **Functions** - API performance
   - **Analytics** - Usage stats
   - **Logs** - Error logs

---

## 🐛 Troubleshooting

### "Module not found" Error

**Solution:** Delete `__pycache__` and redeploy
```bash
rm -r __pycache__
git add .
git commit -m "Remove cache"
git push
```

### "Tesseract not found" Error

**Solution:** Vercel has Tesseract pre-installed. Clear cache and redeploy:
```bash
vercel env pull
vercel --force
```

### "Timeout" Error

**Solution:** Enable Fast Mode in requests
```
fast_mode=true
```

### "Memory exceeded" Error

**Solution:** Process smaller PDFs or upgrade Vercel plan

---

## 🎯 Testing Your Deployment

### Test in Browser

1. Go to `https://your-project.vercel.app`
2. Upload a PDF
3. Click "Extract Text"
4. Download TXT or DOCX

### Test with cURL

```bash
curl -X POST https://your-project.vercel.app/api/extract \
  -F "file=@sample.pdf" \
  -F "engine=tesseract" \
  -F "fast_mode=true"
```

---

## 📈 Performance Tips

1. **Use Fast Mode** for PDFs > 2 MB
2. **Use Tesseract** instead of EasyOCR
3. **Upload high-quality PDFs** (better OCR results)
4. **Keep PDFs < 10 MB** (Vercel function limits)

---

## 💰 Vercel Pricing

- **Hobby Plan:** FREE (perfect for this app!)
  - 5 deployments per day
  - 12 serverless function invocations per day
  - Supports production URLs

- **Pro Plan:** $20/month
  - Unlimited deployments
  - Unlimited function invocations
  - Priority support

---

## 🔄 Updates & Maintenance

To update your deployed app:

```bash
# Make changes locally
git add .
git commit -m "Update: your changes"
git push origin main

# Automatic deployment to Vercel!
```

---

## 🆘 Getting Help

- **Vercel Docs:** https://vercel.com/docs
- **Python Runtime:** https://vercel.com/docs/functions/serverless-functions/python
- **GitHub Issues:** Create an issue on your repository

---

## ✅ Deployment Checklist

- [ ] Code pushed to GitHub
- [ ] Vercel account created
- [ ] Project imported to Vercel
- [ ] `vercel.json` configured
- [ ] `requirements.txt` updated
- [ ] Deployment successful
- [ ] Test app in browser
- [ ] Share deployment URL

---

## 🎉 You're Done!

Your PDF OCR Extractor is now live on Vercel! 🚀

Share your deployment URL:
```
https://your-project.vercel.app
```

---

**Version:** 1.0  
**Last Updated:** February 2026  
**Status:** Production Ready ✅
