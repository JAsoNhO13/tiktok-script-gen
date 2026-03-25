# TikTok Script Generator

An AI-powered TikTok video script generator designed for international users. Generate viral-worthy short video scripts in seconds.

## Features

- ✨ **AI-Powered Scripts**: Generate 3 unique TikTok scripts with one click
- 🎭 **Multiple Tones**: Choose from Funny, Professional, or Casual styles
- 📱 **Mobile-Friendly**: Fully responsive design for all devices
- 🌍 **Global Ready**: English interface, deployable worldwide
- 💳 **Freemium Model**: 3 free generations per day, unlimited with Premium ($4.99/month)
- 🚀 **Easy Deployment**: One-click deploy to Vercel

## Quick Start

### 1. Clone and Setup

```bash
git clone <your-repo-url>
cd tiktok-script-generator
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` and add your API keys:

```env
OPENAI_API_KEY=your_openai_api_key
SECRET_KEY=your_secret_key
```

### 3. Run Locally

```bash
python app.py
```

Visit `http://localhost:5000`

## Deploy to Vercel

### Option 1: One-Click Deploy

[![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new)

### Option 2: CLI Deployment

1. Install Vercel CLI:
```bash
npm i -g vercel
```

2. Login and deploy:
```bash
vercel login
vercel
```

3. Set environment variables in Vercel dashboard:
   - Go to Project Settings → Environment Variables
   - Add: `OPENAI_API_KEY`, `SECRET_KEY`

## API Configuration

### OpenAI (Default)
```env
OPENAI_API_KEY=sk-your-key
OPENAI_API_BASE=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o-mini
```

### Azure OpenAI (Optional)
```env
AZURE_OPENAI_KEY=your-key
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com
AZURE_OPENAI_DEPLOYMENT=your-deployment
```

### Other Compatible APIs
Any OpenAI-compatible API works:
```env
OPENAI_API_KEY=your-key
OPENAI_API_BASE=https://api.other-provider.com/v1
OPENAI_MODEL=your-model
```

## Project Structure

```
tiktok-script-generator/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── vercel.json           # Vercel deployment config
├── .env.example          # Environment template
├── api/
│   └── index.py          # Serverless entry point
└── templates/
    └── index.html        # Frontend UI
```

## Rate Limiting

- **Free Users**: 3 generations per day per user
- **Premium Users**: Unlimited generations
- Rate limiting uses session-based tracking (in-memory for demo, use Redis in production)

## Payment Integration

The app includes Stripe integration placeholders:

1. Add your Stripe keys to `.env`:
```env
STRIPE_SECRET_KEY=sk_test_...
STRIPE_PUBLISHABLE_KEY=pk_test_...
STRIPE_PRICE_ID=price_...
```

2. For production, update `create_checkout_session()` in `app.py` to create real Stripe checkout sessions.

## Customization

### Change Daily Limit
Edit in `app.py`:
```python
FREE_DAILY_LIMIT = 3  # Change this number
```

### Modify Script Format
Edit the prompt in `generate_tiktok_scripts()` function in `app.py`.

### Update Pricing
Change `PREMIUM_PRICE` and update the pricing section in `templates/index.html`.

## Production Considerations

1. **Database**: Replace in-memory storage with Redis/Database for rate limiting
2. **Sessions**: Configure persistent session storage
3. **Monitoring**: Add error tracking (Sentry, etc.)
4. **Analytics**: Add usage analytics
5. **Security**: Enable HTTPS, add CSRF protection

## License

MIT License - feel free to use commercially.

## Support

For issues or questions, please open a GitHub issue.