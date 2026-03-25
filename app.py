import os
from flask import Flask, request, jsonify, render_template, session
from flask_cors import CORS
import uuid
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
CORS(app)

# Initialize DashScope client
try:
    import dashscope
    dashscope.api_key = os.getenv('AI_API_KEY')
    USE_DASHSCOPE = True
    print("Using DashScope SDK")
except ImportError:
    USE_DASHSCOPE = False
    print("DashScope SDK not available, using requests")
    import requests

# In-memory storage for rate limiting
user_usage = {}
premium_users = set()

# Rate limit configuration
FREE_DAILY_LIMIT = 3
PREMIUM_PRICE = "$4.99/month"

# Tone options with descriptions
TONE_OPTIONS = {
    'funny': 'Humorous, entertaining, and engaging with jokes',
    'professional': 'Polished, authoritative, and business-oriented',
    'casual': 'Relatable, everyday language, authentic and friendly'
}

def get_user_id():
    """Get or create unique user ID for rate limiting"""
    if 'user_id' not in session:
        session['user_id'] = str(uuid.uuid4())
    return session['user_id']

def check_rate_limit(user_id):
    """Check if user has exceeded daily limit"""
    today = datetime.now().strftime('%Y-%m-%d')
    
    if user_id in premium_users:
        return {'allowed': True, 'remaining': 'Unlimited', 'is_premium': True}
    
    if user_id not in user_usage or user_usage[user_id]['date'] != today:
        user_usage[user_id] = {'count': 0, 'date': today, 'is_premium': False}
    
    usage = user_usage[user_id]
    remaining = FREE_DAILY_LIMIT - usage['count']
    
    return {
        'allowed': remaining > 0,
        'remaining': remaining,
        'is_premium': False
    }

def increment_usage(user_id):
    """Increment user's daily usage count"""
    today = datetime.now().strftime('%Y-%m-%d')
    
    if user_id not in user_usage or user_usage[user_id]['date'] != today:
        user_usage[user_id] = {'count': 0, 'date': today, 'is_premium': False}
    
    user_usage[user_id]['count'] += 1

def generate_tiktok_scripts(topic, product, tone):
    """Generate 3 TikTok video scripts using AI API"""
    
    tone_description = TONE_OPTIONS.get(tone, TONE_OPTIONS['casual'])
    
    prompt = f"""Create 3 engaging TikTok video scripts about "{topic}" featuring "{product}".
    
Tone: {tone_description}

Requirements for each script:
1. Hook (0-3 seconds): Attention-grabbing opening line
2. Script Content: Natural spoken dialogue (15-60 seconds when read aloud)
3. Caption/Subtitle Text: On-screen text suggestions
4. Visual Cues: Brief description of what to show
5. Call-to-Action: End with engagement prompt
6. Hashtag Suggestions: 5 relevant hashtags

Format each script as:
---
SCRIPT 1/2/3:
Hook: [text]
Dialogue: [spoken content]
On-Screen Text: [caption suggestions]
Visuals: [what to film/show]
CTA: [call to action]
Hashtags: [hashtags]
---

Make scripts viral-worthy, authentic, and optimized for TikTok's algorithm."""

    try:
        model = os.getenv('AI_MODEL', 'qwen-plus')
        api_key = os.getenv('AI_API_KEY')
        api_base = os.getenv('AI_API_BASE', 'https://dashscope.aliyuncs.com/compatible-mode/v1')
        
        if USE_DASHSCOPE:
            print(f"Using DashScope SDK with model: {model}")
            messages = [
                {"role": "system", "content": "You are an expert TikTok content creator who specializes in writing viral short-form video scripts."},
                {"role": "user", "content": prompt}
            ]
            
            response = dashscope.Generation.call(
                model=model,
                messages=messages,
                temperature=0.8,
                max_tokens=2000,
                result_format='message'
            )
            
            if response.status_code == 200:
                return response.output.choices[0].message.content
            else:
                print(f"DashScope error: {response.code} - {response.message}")
                return None
        else:
            print(f"Using requests with API Base: {api_base}")
            headers = {
                'Authorization': f'Bearer {api_key}',
                'Content-Type': 'application/json'
            }
            
            data = {
                'model': model,
                'messages': [
                    {"role": "system", "content": "You are an expert TikTok content creator who specializes in writing viral short-form video scripts."},
                    {"role": "user", "content": prompt}
                ],
                'temperature': 0.8,
                'max_tokens': 2000
            }
            
            url = f'{api_base}/chat/completions'
            print(f"Request URL: {url}")
            
            response = requests.post(
                url,
                headers=headers,
                json=data,
                timeout=60
            )
            
            print(f"Response status: {response.status_code}")
            print(f"Response text: {response.text[:500]}")
            
            response.raise_for_status()
            result = response.json()
            
            return result['choices'][0]['message']['content']
    except Exception as e:
        print(f"Error generating scripts: {e}")
        import traceback
        traceback.print_exc()
        return None

@app.route('/')
def index():
    """Serve the main page"""
    return render_template('index.html')

@app.route('/api/check-limit', methods=['GET'])
def check_limit():
    """Check user's remaining quota"""
    user_id = get_user_id()
    limit_info = check_rate_limit(user_id)
    return jsonify(limit_info)

@app.route('/api/generate', methods=['POST'])
def generate():
    """Generate TikTok scripts"""
    user_id = get_user_id()
    
    # Check rate limit
    limit_info = check_rate_limit(user_id)
    if not limit_info['allowed']:
        return jsonify({
            'error': 'Daily limit reached',
            'message': f'You have used all {FREE_DAILY_LIMIT} free generations today. Upgrade to Premium for unlimited access.',
            'upgrade_url': '/#pricing',
            'limit_info': limit_info
        }), 429
    
    # Get request data
    data = request.get_json()
    topic = data.get('topic', '').strip()
    product = data.get('product', '').strip()
    tone = data.get('tone', 'casual')
    
    # Validate input
    if not topic or not product:
        return jsonify({
            'error': 'Missing required fields',
            'message': 'Please provide both topic and product.'
        }), 400
    
    # Generate scripts
    scripts = generate_tiktok_scripts(topic, product, tone)
    
    if scripts is None:
        return jsonify({
            'error': 'Generation failed',
            'message': 'Failed to generate scripts. Please try again.'
        }), 500
    
    # Increment usage
    increment_usage(user_id)
    
    # Get updated limit info
    updated_limit = check_rate_limit(user_id)
    
    return jsonify({
        'success': True,
        'scripts': scripts,
        'limit_info': updated_limit
    })

@app.route('/api/create-checkout-session', methods=['POST'])
def create_checkout_session():
    """Create checkout session for premium upgrade"""
    try:
        user_id = get_user_id()
        premium_users.add(user_id)
        
        return jsonify({
            'success': True,
            'message': 'Premium activated! You now have unlimited generations.'
        })
    except Exception as e:
        return jsonify({
            'error': 'Payment processing failed',
            'message': str(e)
        }), 500

@app.route('/api/verify-premium', methods=['GET'])
def verify_premium():
    """Verify if user has premium access"""
    user_id = get_user_id()
    is_premium = user_id in premium_users
    limit_info = check_rate_limit(user_id)
    
    return jsonify({
        'is_premium': is_premium,
        'limit_info': limit_info
    })

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy', 
        'timestamp': datetime.now().isoformat(),
        'dashscope_available': USE_DASHSCOPE
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
