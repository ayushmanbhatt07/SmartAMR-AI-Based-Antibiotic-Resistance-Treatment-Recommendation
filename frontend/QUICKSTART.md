# 🚀 SmartAMR Frontend - Quick Start (5 Minutes)

## ⚡ Get Running in 5 Minutes

### 1. Install & Start (2 minutes)
```bash
cd frontend
npm install        # Already done, but ensures dependencies
npm run dev        # Start dev server
```
Open: http://localhost:5173

### 2. Test the App (2 minutes)
- **Sign Up**: Click "Get Started" → Fill form → Register
- **Login**: Use your new credentials
- **Predict**: Fill patient form → See predictions
- **Results**: View antibiotic recommendations
- **Chat**: Ask AI co-pilot questions

### 3. Build for Production (1 minute)
```bash
npm run build:prod  # Creates production build
npm run preview     # Test production locally
```

---

## 📋 What's Included

✅ **7 Complete Pages** - All UI screens
✅ **15+ Components** - Reusable React components  
✅ **Full API Integration** - Backend ready
✅ **Authentication** - Login/signup setup
✅ **TypeScript** - Full type safety
✅ **Tailwind CSS** - Beautiful responsive UI
✅ **State Management** - Zustand with persistence
✅ **Production Ready** - Optimized build (102 kB gzip)

---

## 🔑 Key Files

**Pages** (What users see):
- `src/pages/HomePage.tsx` - Landing page
- `src/pages/LoginPage.tsx` - Login form
- `src/pages/PredictPage.tsx` - Prediction input
- `src/pages/ResultsPage.tsx` - Prediction results
- `src/pages/ChatPage.tsx` - AI chat

**API** (Backend communication):
- `src/api/client.ts` - HTTP client
- `src/api/auth.ts` - Login/signup
- `src/api/predictions.ts` - AI predictions
- `src/api/chat.ts` - Chat messages

**State** (Data management):
- `src/store/authStore.ts` - User & auth
- `src/store/predictionStore.ts` - Predictions
- `src/store/chatStore.ts` - Chat messages

---

## 🔌 Environment Setup

Create `.env.development`:
```env
VITE_API_URL=http://localhost:8000
VITE_API_TIMEOUT=30000
```

Update if your backend is at different URL.

---

## 📚 Documentation

- **FRONTEND_SETUP.md** - Architecture & setup details
- **DEPLOYMENT.md** - 5 deployment options
- **TESTING.md** - QA & testing guide
- **FRONTEND_QUICK_REFERENCE.md** - Technical reference

---

## ✨ Features at a Glance

**Auth System**
- Sign up with email/password
- Login with credentials  
- JWT token management
- Auto-logout on session expire

**Prediction Flow**
1. Enter patient info (age, organism, etc.)
2. Click "Predict"
3. See antibiotic predictions
4. View SHAP explanations
5. Ask follow-up questions in chat

**Chat Co-Pilot**
- Ask questions about predictions
- Get AI-powered explanations
- See related sources
- Stateful conversations

---

## 🛠️ Common Commands

```bash
npm run dev          # Start development
npm run build        # Build for production
npm run build:prod   # Optimized production build
npm run preview      # Preview production build
npm run lint         # Check code quality
npm run type-check   # TypeScript validation
npm run format       # Auto-format code
```

---

## 🌐 URL Routes

After `npm run dev`:

| Route | Page |
|-------|------|
| http://localhost:5173/ | Home |
| http://localhost:5173/signup | Sign Up |
| http://localhost:5173/login | Login |
| http://localhost:5173/predict | Prediction Form |
| http://localhost:5173/results | Results |
| http://localhost:5173/chat | Chat |

---

## 🐳 Docker Quick Start

```bash
docker build -t smartamr:latest .
docker run -p 5173:5173 smartamr:latest
```

Visit: http://localhost:5173

---

## ✅ Verification Checklist

After npm run dev:

- [ ] Page loads at http://localhost:5173
- [ ] No console errors
- [ ] Navbar displays correctly
- [ ] Sign up form works
- [ ] Login form works
- [ ] Prediction form renders
- [ ] Results page displays
- [ ] Chat interface loads

---

## 📊 Project Statistics

- **33 Source Files** (.ts/.tsx)
- **60+ Total Files** (configs, docs)
- **7 Pages** fully implemented
- **15+ Components** reusable
- **5 API Services** integrated
- **102 kB** gzipped production size
- **2.07s** build time

---

## 🚀 Deploy to Production

### Option 1: Docker (Recommended)
```bash
docker build -t smartamr:latest .
docker-compose up
```

### Option 2: Vercel (Easiest)
- Push to GitHub
- Connect to Vercel
- Auto-deploys on push

### Option 3: AWS/Others
See **DEPLOYMENT.md** for full instructions

---

## 💡 Pro Tips

1. **Enable DevTools Chrome Extension**
   - Redux DevTools for Zustand debugging
   - React DevTools for component inspection

2. **Use TypeScript Strict Mode**
   - Catches errors at compile time
   - Better IDE autocompletion

3. **Hot Module Replacement (HMR)**
   - Changes reflect instantly without refresh
   - State persists during dev

4. **API Testing**
   - Use Postman to test backend endpoints first
   - Verify CORS configuration

---

## 📞 Need Help?

1. Check **FRONTEND_SETUP.md** for detailed setup
2. Review **DEPLOYMENT.md** for deployment help
3. See **TESTING.md** for testing strategies
4. Check console for errors (F12 → Console tab)

---

**Status**: ✅ Ready to Use
**Version**: 1.0.0
**Last Updated**: June 2024

Happy coding! 🎉
