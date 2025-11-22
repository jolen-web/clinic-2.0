# Deployment Guide: Vercel + Supabase

Complete guide for deploying the Presenter App to production.

## Prerequisites

- [x] Vercel account
- [x] Supabase project created
- [x] Git repository connected to Vercel
- [x] Domain name (optional)

---

## 1. Supabase Setup

### Database Schema

Ensure your Supabase database has all required tables. Check `api/index.py` comments for schema requirements.

**Key Tables:**
- `groups` - Student group information
- `group_members` - Members in each group
- `group_documents` - Document uploads
- `project_stages` - Project milestone stages
- `stage_documents` - Stage-specific documents
- `project_models` - AI model configurations
- `group_submissions` - Student submissions
- `group_feedback` - Instructor feedback
- `module_views` - View tracking

### Required Supabase Functions

```sql
-- Function to increment module views
CREATE OR REPLACE FUNCTION increment_module_view(module_id INT)
RETURNS VOID AS $$
BEGIN
  INSERT INTO module_views (module_number, view_count)
  VALUES (module_id, 1)
  ON CONFLICT (module_number)
  DO UPDATE SET view_count = module_views.view_count + 1;
END;
$$ LANGUAGE plpgsql;
```

### Get Supabase Credentials

1. Go to your Supabase project
2. Navigate to **Settings** → **API**
3. Copy:
   - Project URL (SUPABASE_URL)
   - anon/public key (SUPABASE_ANON_KEY)

---

## 2. Vercel Environment Variables

### Required Variables

Set these in **Vercel Dashboard** → **Your Project** → **Settings** → **Environment Variables**:

| Variable | Value | Environment |
|----------|-------|-------------|
| `SUPABASE_URL` | `https://xxx.supabase.co` | Production, Preview, Development |
| `SUPABASE_ANON_KEY` | Your Supabase anon key | Production, Preview, Development |
| `FLASK_SECRET_KEY` | Generate with `python -c "import secrets; print(secrets.token_urlsafe(32))"` | Production, Preview, Development |
| `ADMIN_USERNAME` | `admin` (or your choice) | Production |
| `ADMIN_PASSWORD_HASH` | See "Generate Password Hash" below | Production |
| `ALLOWED_ORIGINS` | Your production domain (e.g., `https://yourapp.vercel.app`) | Production |

### Generate Password Hash

```bash
# Generate hash for admin password
python3 -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('YOUR_PASSWORD_HERE'))"
```

Copy the output and use it as `ADMIN_PASSWORD_HASH`.

### Set Environment Variables via CLI

```bash
# Install Vercel CLI
npm i -g vercel

# Login
vercel login

# Link project
vercel link

# Set environment variables
vercel env add SUPABASE_URL
vercel env add SUPABASE_ANON_KEY
vercel env add FLASK_SECRET_KEY
vercel env add ADMIN_USERNAME
vercel env add ADMIN_PASSWORD_HASH
vercel env add ALLOWED_ORIGINS
```

---

## 3. Quick Deployment Steps

### Deploy to Production

```bash
# Option 1: Push to Git (Auto-deploys)
git add .
git commit -m "Deploy to production"
git push origin main

# Option 2: Deploy via CLI
vercel --prod
```

---

## 4. Post-Deployment Checklist

### Test Core Functionality

- [ ] Homepage loads correctly
- [ ] Static files (CSS/JS/images) load
- [ ] Admin login works
- [ ] Group creation/management works
- [ ] Document upload works
- [ ] Database queries work
- [ ] API endpoints respond
- [ ] Session management works

### Security Checks

- [x] `.env` file is gitignored
- [ ] All secrets are in Vercel environment variables
- [ ] CORS is restricted to your domain
- [ ] Admin password is hashed
- [ ] HTTPS is enforced (automatic)
- [ ] File upload validation works

---

## 5. Environment Variables Summary

**Local (in `.env`):**
```bash
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_ANON_KEY=your_key_here
FLASK_SECRET_KEY=your_secret_here
ADMIN_USERNAME=admin
ADMIN_PASSWORD_HASH=scrypt:32768:8:1$...
ALLOWED_ORIGINS=http://localhost:*
```

**Production (in Vercel Dashboard):**
- Same variables as above
- Change `ALLOWED_ORIGINS` to your production domain
- Generate new `FLASK_SECRET_KEY` for production

---

## 6. Common Issues & Solutions

**500 Internal Server Error**
- Check Vercel function logs: `vercel logs`
- Verify all environment variables are set
- Check Supabase connection

**CORS Errors**
- Update `ALLOWED_ORIGINS` in Vercel environment variables
- Include your production domain

**Session Not Persisting**
- Verify `FLASK_SECRET_KEY` is set
- Check cookie settings are correct

**Static Files Not Loading**
- Verify `vercel.json` routes configuration
- Check file paths are correct

---

## 7. Monitoring

### View Logs
```bash
vercel logs
```

### Vercel Dashboard
- **Functions**: Monitor invocations
- **Analytics**: Track performance
- **Deployments**: View history and rollback

---

## 8. Rollback

If deployment fails:

**Via Dashboard:**
1. Go to Deployments
2. Find last working deployment
3. Click **⋯** → **Promote to Production**

**Via CLI:**
```bash
vercel rollback [deployment-url]
```

---

## Quick Commands Reference

```bash
# Deploy to production
vercel --prod

# View logs
vercel logs

# List environment variables
vercel env ls

# Pull environment variables locally
vercel env pull .env.local
```

---

**Status**: ✅ Ready for deployment

**Current Issues Fixed:**
- [x] Admin password now uses hash instead of plaintext
- [x] All required files present
- [x] Configuration verified

**Next Steps:**
1. Set environment variables in Vercel Dashboard
2. Push to main branch or run `vercel --prod`
3. Test production deployment
4. Update `ALLOWED_ORIGINS` with production URL

