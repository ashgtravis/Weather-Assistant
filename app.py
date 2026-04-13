import streamlit as st
import requests
import pandas as pd
import numpy as np
import datetime
import os
import plotly.express as px
import plotly.graph_objects as go


# Direct DeepSeek key (hardcoded as requested)
DEEPSEEK_API_KEY_HARDCODED = 'sk-e0af534ddad646208d1b1515c9bbe91e'

# ------------------- CONFIG -------------------
st.set_page_config(page_title="AI Weather Intelligence Dashboard", layout="wide", page_icon="🌦️")

# ------------------- STYLE (MACOS GLASSMORPHISM) -------------------
st.markdown("""
<style>
:root {
    --glass-primary: rgba(15, 15, 15, 0.85);
    --glass-secondary: rgba(10, 10, 10, 0.90);
    --glass-border: rgba(0, 255, 255, 0.35);
    --glass-light-border: rgba(255, 0, 255, 0.25);
    --card-shadow: 0 0 40px rgba(0, 255, 255, 0.25), 0 0 80px rgba(255, 0, 255, 0.15);
    --card-shadow-hover: 0 0 60px rgba(0, 255, 255, 0.45), 0 0 120px rgba(255, 0, 127, 0.35);
    --accent: #00ffff;
    --accent-soft: rgba(0, 255, 255, 0.15);
    --neon-pink: #ff00ff;
    --neon-green: #00ff88;
    --neon-yellow: #ffff00;
}

* {
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
}

html, body {
    background: #000000;
    color: #ffffff;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Inter', Arial, sans-serif;
}

#MainMenu, footer, header {
    visibility: hidden !important;
}

.stApp {
    animation: fadeIn 0.8s cubic-bezier(0.34, 1.56, 0.64, 1);
    background: transparent !important;
}

@keyframes fadeIn {
    from { 
        opacity: 0; 
        transform: translateY(20px) scale(0.98);
        filter: blur(10px);
    }
    to { 
        opacity: 1; 
        transform: translateY(0) scale(1);
        filter: blur(0);
    }
}

.glass {
    border-radius: 1.5rem;
    border: 2px solid var(--glass-border);
    background: var(--glass-primary);
    backdrop-filter: blur(20px) saturate(200%);
    -webkit-backdrop-filter: blur(20px) saturate(200%);
    box-shadow: 
        0 0 2px rgba(0, 255, 255, 0.3) inset,
        0 0 30px rgba(0, 255, 255, 0.2),
        0 0 60px rgba(255, 0, 255, 0.15),
        inset 0 0 20px rgba(0, 255, 255, 0.05);
    transition: all 0.32s cubic-bezier(0.34, 1.56, 0.64, 1);
    position: relative;
    overflow: hidden;
}

.glass::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 2px;
    background: linear-gradient(90deg, transparent, rgba(0, 255, 255, 0.6), transparent);
}

.glass:hover { 
    transform: translateY(-8px) scale(1.02);
    border-color: var(--neon-pink);
    box-shadow: 
        0 0 3px rgba(0, 255, 255, 0.5) inset,
        0 0 50px rgba(0, 255, 255, 0.4),
        0 0 100px rgba(255, 0, 255, 0.3),
        inset 0 0 30px rgba(0, 255, 255, 0.1);
    background: rgba(20, 20, 25, 0.9);
}

.glass-secondary {
    border-radius: 1.25rem;
    border: 1px solid var(--glass-light-border);
    background: var(--glass-secondary);
    backdrop-filter: blur(18px) saturate(160%);
    -webkit-backdrop-filter: blur(18px) saturate(160%);
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.25);
    transition: all 0.28s ease;
}

.glass-secondary:hover {
    border-color: rgba(150, 180, 255, 0.2);
    box-shadow: 0 8px 20px rgba(100, 150, 255, 0.2);
}

.hero-title { 
    font-size: 2.8rem; 
    font-weight: 900; 
    margin: 0; 
    letter-spacing: -1px;
    background: linear-gradient(135deg, #00ffff 0%, #ff00ff 50%, #00ff88 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    filter: drop-shadow(0 0 20px rgba(0, 255, 255, 0.5));
    text-shadow: 0 0 30px rgba(0, 255, 255, 0.3);
}

.hero-subtitle { 
    font-size: 1.05rem; 
    color: #a7b3c4; 
    margin-top: 6px;
    font-weight: 500;
    letter-spacing: 0.3px;
}

.metric-big { 
    font-size: 4.2rem; 
    font-weight: 900; 
    color: #00ffff; 
    margin: 0;
    text-shadow: 
        0 0 20px rgba(0, 255, 255, 0.8),
        0 0 40px rgba(255, 0, 127, 0.5),
        0 0 60px rgba(0, 255, 200, 0.3);
}

.metric-label { 
    color: #94a3b8; 
    font-size: 0.95rem; 
    margin-top: 6px;
    font-weight: 500;
}

.badge { 
    background: linear-gradient(135deg, rgba(0, 255, 255, 0.25), rgba(255, 0, 127, 0.15));
    border: 1.5px solid rgba(0, 255, 255, 0.5);
    color: #00ffff;
    border-radius: 999px; 
    padding: 0.5rem 1rem; 
    font-size: 0.85rem;
    font-weight: 700;
    backdrop-filter: blur(12px);
    display: inline-block;
    margin: 0.3rem 0.3rem 0.3rem 0;
    transition: all 0.24s ease;
    box-shadow: 0 0 15px rgba(0, 255, 255, 0.3);
}

.badge:hover {
    background: linear-gradient(135deg, rgba(0, 255, 255, 0.4), rgba(255, 0, 127, 0.25));
    border-color: rgba(255, 0, 127, 0.8);
    color: #ff00ff;
    box-shadow: 0 0 30px rgba(0, 255, 255, 0.5), 0 0 40px rgba(255, 0, 127, 0.3);
    transform: scale(1.08);
}

.button-primary { 
    background: linear-gradient(135deg, #22d3ee 0%, #2563eb 100%); 
    color: white; 
    border: none; 
    border-radius: 12px; 
    padding: 0.7rem 1.4rem;
    font-weight: 600;
    font-size: 1rem;
    backdrop-filter: blur(10px);
    box-shadow: 0 4px 15px rgba(34, 211, 238, 0.3);
    transition: all 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
    cursor: pointer;
}

.button-primary:hover { 
    transform: translateY(-2px) scale(1.02);
    box-shadow: 0 8px 25px rgba(34, 211, 238, 0.5);
}

.input-box input, .input-box select {
    background: rgba(20, 30, 55, 0.5) !important;
    color: #f1f5f9 !important;
    border: 1px solid var(--glass-light-border) !important;
    border-radius: 1rem !important;
    padding: 0.85rem 1rem !important;
    backdrop-filter: blur(16px) !important;
    font-size: 1rem !important;
    font-family: inherit !important;
    transition: all 0.24s ease !important;
}

.input-box input:focus, .input-box select:focus {
    border-color: rgba(150, 180, 255, 0.4) !important;
    background: rgba(25, 40, 70, 0.6) !important;
    box-shadow: 0 0 0 2px rgba(100, 150, 255, 0.15) !important;
}

.small-label { 
    color: #94a3b8; 
    font-size: 0.9rem;
    font-weight: 500;
}

.alert-card { 
    border-left: 5px solid #e879f9;
    background: rgba(232, 121, 249, 0.08);
    backdrop-filter: blur(12px);
    border-radius: 0.8rem;
    padding: 1rem;
}

.history-item {
    border-left: 4px solid #ff00ff;
    background: rgba(15, 15, 15, 0.8);
    backdrop-filter: blur(15px);
    border-radius: 0.8rem;
    padding: 1rem;
    margin-bottom: 0.7rem;
    transition: all 0.28s ease;
    box-shadow: 0 0 20px rgba(255, 0, 255, 0.2), inset 0 0 10px rgba(0, 255, 255, 0.05);
}

.history-item:hover {
    border-left-color: #00ffff;
    background: rgba(20, 15, 30, 0.9);
    transform: translateX(8px);
    box-shadow: 
        0 0 30px rgba(255, 0, 127, 0.4), 
        0 0 50px rgba(0, 255, 255, 0.2),
        inset 0 0 15px rgba(0, 255, 255, 0.1);
}

.chat-entry { 
    margin-bottom: 0.9rem;
    padding: 1rem;
    border-radius: 0.8rem;
    backdrop-filter: blur(15px);
    border: 1px solid rgba(0, 255, 255, 0.2);
}

.user-msg { 
    color: #00ffff;
    background: rgba(0, 255, 255, 0.1);
    border-left: 4px solid #00ffff;
    border-color: rgba(0, 255, 255, 0.5);
}

.assistant-msg { 
    color: #ff00ff;
    background: rgba(255, 0, 127, 0.14);
    border-left: 4px solid #ff00ff;
    border-color: rgba(255, 0, 127, 0.5);
    animation: glowPulse 1.8s ease-in-out infinite;
}

@keyframes slideInDown {
    from { opacity: 0; transform: translateY(-18px) scale(0.98); }
    to { opacity: 1; transform: translateY(0) scale(1); }
}

@keyframes glowPulse {
    0%, 100% { box-shadow: 0 0 12px rgba(255,0,255,0.25); }
    50% { box-shadow: 0 0 24px rgba(255,0,255,0.45); }
}

.chat-entry { 
    margin-bottom: 0.9rem;
    padding: 1rem;
    border-radius: 0.8rem;
    backdrop-filter: blur(15px);
    border: 1px solid rgba(0, 255, 255, 0.2);
    animation: slideInDown 0.35s ease forwards;
}

.chat-entry.user-msg { 
    animation-delay: 0.05s;
}

.chat-entry.assistant-msg { 
    animation-delay: 0.1s;
}

/* Scrollbar styling */
::-webkit-scrollbar {
    width: 8px;
}

::-webkit-scrollbar-track {
    background: transparent;
}

::-webkit-scrollbar-thumb {
    background: rgba(100, 150, 255, 0.3);
    border-radius: 4px;
    backdrop-filter: blur(8px);
}

::-webkit-scrollbar-thumb:hover {
    background: rgba(100, 150, 255, 0.5);
}
</style>
""", unsafe_allow_html=True)

# Dynamic wallpaper background by local time
def set_dynamic_wallpaper():
    hour = datetime.datetime.now().hour
    if 6 <= hour < 12:
        img = 'https://images.unsplash.com/photo-1521412644187-c49fa049e84d?auto=format&fit=crop&w=1500&q=80'
    elif 12 <= hour < 18:
        img = 'https://images.unsplash.com/photo-1505489304212-70a2f321f80d?auto=format&fit=crop&w=1500&q=80'
    elif 18 <= hour < 20:
        img = 'https://images.unsplash.com/photo-1518837695005-2083093ee35b?auto=format&fit=crop&w=1500&q=80'
    else:
        img = 'https://images.unsplash.com/photo-1496307042754-b4aa456c4a2d?auto=format&fit=crop&w=1500&q=80'

    st.markdown(f"""
    <style>
    body {{
        background-image: url('{img}');
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
        transition: background-image 0.8s ease-in-out;
    }}
    .stApp::before {{
        content: '';
        position: fixed;
        top: 0;
        left: 0;
        width: 100vw;
        height: 100vh;
        background: rgba(0,0,0,0.45);
        z-index: -1;
        pointer-events: none;
    }}
    </style>
    """, unsafe_allow_html=True)

set_dynamic_wallpaper()

# ------------------- UTILS -------------------
WEATHER_CODE_DATA = {
    0: ('☀️', 'Clear sky'),
    1: ('🌤️', 'Mainly clear'),
    2: ('⛅', 'Partly cloudy'),
    3: ('☁️', 'Overcast'),
    45: ('🌫️', 'Fog'),
    48: ('🌫️', 'Depositing rime fog'),
    51: ('🌦️', 'Light drizzle'),
    53: ('🌦️', 'Moderate drizzle'),
    55: ('🌧️', 'Dense drizzle'),
    61: ('🌧️', 'Slight rain'),
    63: ('🌧️', 'Moderate rain'),
    65: ('⛈️', 'Heavy rain'),
    71: ('❄️', 'Light snow'),
    73: ('❄️', 'Moderate snow'),
    75: ('❄️', 'Heavy snow'),
    80: ('🌧️', 'Rain showers'),
    81: ('🌧️', 'Moderate showers'),
    82: ('⛈️', 'Violent showers'),
    95: ('⛈️', 'Thunderstorm'),
    99: ('🌩️', 'Hail storm'),
}

FAVORITE_CITIES = [
    'New York', 'London', 'Tokyo', 'Paris', 'Sydney',
    'Dubai', 'Bangkok', 'Mumbai', 'Delhi', 'Singapore',
    'Los Angeles', 'Berlin', 'Toronto', 'Cape Town', 'Sao Paulo',
    'Chennai', 'Bangalore', 'Hyderabad', 'Kolkata', 'Pune'
]

# WEATHER HISTORY FOR INDIAN CITIES - DISASTERS & CLIMATE EVENTS
WEATHER_HISTORY = {
    'Chennai': [
        {
            'event': '🌊 2015 Chennai Floods',
            'date': 'November - December 2015',
            'impact': 'Catastrophic flooding; 269+ deaths; ₹3,600Cr+ damages',
            'rainfall': '1,316mm in 5 days (normal annual: 1,400mm)',
            'details': 'Record-breaking southwest monsoon failure & northeast monsoon surge caused unprecedented urban flooding.'
        },
        {
            'event': '🌀 2016 Bay of Bengal Cyclone',
            'date': 'November 2016',
            'impact': 'Severe damage with peak gusts 120+ km/h; 10+ deaths',
            'rainfall': '380mm rainfall over 48 hours',
            'details': 'Post-monsoon cyclone hit coastal areas; power outages across city.'
        },
        {
            'event': '🌊 2023 Flash Floods & Waterlogging',
            'date': 'October - November 2023',
            'impact': 'Major waterlogging in low-lying areas; traffic paralysis',
            'rainfall': '600mm+ during northeast monsoon',
            'details': 'Repeated flooding due to poor drainage; 6+ deaths; air quality severely impacted.'
        },
        {
            'event': '🔥 2024 Heat Wave Warning',
            'date': 'May - June 2024',
            'impact': 'Pre-monsoon temperatures exceed 40°C',
            'rainfall': 'Near-zero rainfall',
            'details': 'High humidity (80-90%) makes it feel 45°C+; water shortage concerns.'
        }
    ],
    'Bangalore': [
        {
            'event': '🌧️ 2017 Southwest Monsoon Floods',
            'date': 'July - August 2017',
            'impact': 'Heavy downpours; flooding in eastern areas',
            'rainfall': '250mm+ within 48 hours',
            'details': 'Poor urban planning led to significant waterlogging; restoration took weeks.'
        },
        {
            'event': '💨 2018 Severe Dust Storm',
            'date': 'April 2018',
            'impact': 'Pre-monsoon dust storm; low visibility; heat surge',
            'rainfall': 'Negligible',
            'details': 'Wind speeds 60-80 km/h; air quality index exceeded 400+ (critical).'
        }
    ],
    'Mumbai': [
        {
            'event': '🌊 2005 Super Monsoon Disaster',
            'date': 'July 2005',
            'impact': '1,189+ deaths; city paralyzed for days',
            'rainfall': '944mm in 24 hours (highest in 100+ years)',
            'details': 'One of the worst urban flooding events; infrastructure collapsed; ₹1,000Cr+ damages.'
        },
        {
            'event': '🌀 2020-2023 Cyclone Seasons',
            'date': 'May - June each year',
            'impact': 'Multiple cyclones; Cyclone Tauktae (May 2021) caused 380+ deaths',
            'rainfall': '300-500mm during cyclone season',
            'details': 'Increased frequency of extreme weather; coastal vulnerability exposed.'
        }
    ],
    'Delhi': [
        {
            'event': '🔥 2023 Severe Heat & Air Pollution',
            'date': 'May - June 2023',
            'impact': 'Record temperatures 50°C+; AQI exceeded 500 (hazardous)',
            'rainfall': 'Minimal (pre-monsoon)',
            'details': 'Severe air quality; multiple heat-related illnesses; water scarcity.'
        }
    ]
}

# MONTHLY CLIMATE DATA FOR INDIAN CITIES
MONTHLY_CLIMATE = {
    'Chennai': {
        'months': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
        'avg_high': [29, 31, 34, 37, 39, 37, 34, 33, 32, 29, 27, 28],
        'avg_low': [21, 22, 25, 28, 30, 26, 25, 25, 25, 23, 21, 20],
        'rainfall': [8, 3, 2, 5, 12, 50, 144, 180, 150, 280, 382, 72],
        'hottest_month': 'May (39°C)',
        'coldest_month': 'December (20°C)',
        'wettest_month': 'November (382mm)',
        'driest_month': 'March (2mm)'
    },
    'Bangalore': {
        'months': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
        'avg_high': [28, 30, 33, 34, 32, 27, 26, 26, 27, 27, 26, 27],
        'avg_low': [15, 16, 20, 22, 21, 18, 17, 17, 17, 17, 15, 14],
        'rainfall': [3, 3, 8, 48, 148, 252, 246, 229, 185, 156, 153, 33],
        'hottest_month': 'April (34°C)',
        'coldest_month': 'December (14°C)',
        'wettest_month': 'June (252mm)',
        'driest_month': 'January (3mm)'
    },
    'Mumbai': {
        'months': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
        'avg_high': [33, 33, 35, 36, 37, 33, 30, 30, 32, 36, 36, 34],
        'avg_low': [16, 17, 20, 24, 27, 25, 23, 23, 23, 21, 18, 16],
        'rainfall': [2, 1, 1, 6, 18, 554, 724, 659, 425, 88, 8, 1],
        'hottest_month': 'May (37°C)',
        'coldest_month': 'January (16°C)',
        'wettest_month': 'July (724mm)',
        'driest_month': 'February (1mm)'
    },
    'Delhi': {
        'months': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
        'avg_high': [25, 28, 34, 40, 43, 40, 35, 34, 35, 37, 32, 27],
        'avg_low': [7, 10, 16, 21, 26, 26, 24, 23, 22, 16, 10, 6],
        'rainfall': [25, 16, 13, 8, 10, 64, 229, 217, 152, 14, 3, 8],
        'hottest_month': 'May (43°C)',
        'coldest_month': 'January (7°C)',
        'wettest_month': 'August (217mm)',
        'driest_month': 'November (3mm)'
    },
    'Hyderabad': {
        'months': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
        'avg_high': [28, 31, 35, 38, 39, 34, 31, 30, 32, 32, 29, 27],
        'avg_low': [14, 16, 21, 24, 26, 23, 21, 21, 21, 18, 15, 13],
        'rainfall': [5, 3, 3, 15, 45, 158, 254, 223, 189, 102, 56, 12],
        'hottest_month': 'May (39°C)',
        'coldest_month': 'December (13°C)',
        'wettest_month': 'July (254mm)',
        'driest_month': 'February (3mm)'
    }
}

def get_history_for_city(city_name):
    """Fetch historical weather events for a city"""
    return WEATHER_HISTORY.get(city_name, [])

def get_monthly_climate(city_name):
    """Fetch monthly climate data for a city"""
    return MONTHLY_CLIMATE.get(city_name, None)


def format_temp(val):
    if val is None:
        return '–'
    return f"{round(val,1)}°C"


def resolve_weather_code(code):
    return WEATHER_CODE_DATA.get(code, ('❓', 'Unknown'))


def get_location_by_ip():
    try:
        r = requests.get('http://ip-api.com/json/?fields=status,city,lat,lon,country').json()
        if r.get('status') == 'success':
            return r.get('city'), r.get('lat'), r.get('lon'), r.get('country')
    except Exception:
        pass
    return None, None, None, None


def geocode_city(city):
    res = requests.get(f'https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1').json()
    if res.get('results'):
        p = res['results'][0]
        return p['name'], p['latitude'], p['longitude'], p.get('country')
    return None, None, None, None


def get_weather_data(lat, lon, timezone='auto'):
    try:
        url = (
            f'https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}'
            '&current_weather=true'
            '&hourly=temperature_2m,apparent_temperature,relativehumidity_2m,precipitation,weathercode,wind_speed_10m'
            '&daily=temperature_2m_max,temperature_2m_min,precipitation_sum,weathercode'
            '&timezone='+timezone
        )
        data = requests.get(url, timeout=15).json()

        current = data.get('current_weather', {})
        daily = data.get('daily', {})
        hourly = data.get('hourly', {})

        return {
            'current': current,
            'hourly': hourly,
            'daily': daily,
            'raw': data
        }
    except Exception as e:
        st.error('Weather API request failed: ' + str(e))
        return None


def ai_response(question, context_text):
    # DeepSeek-only integration
    ds_api_key = ''
    if 'deepseek_api_key' in st.session_state and st.session_state.deepseek_api_key:
        ds_api_key = st.session_state.deepseek_api_key.strip()

    if not ds_api_key:
        try:
            if hasattr(st, 'secrets') and st.secrets and 'DEEPSEEK_API_KEY' in st.secrets:
                ds_api_key = st.secrets.get('DEEPSEEK_API_KEY', '').strip()
        except Exception:
            ds_api_key = ''

    if not ds_api_key:
        ds_api_key = os.environ.get('DEEPSEEK_API_KEY', '').strip()

    if not ds_api_key:
        ds_api_key = os.environ.get('DS_API_KEY', '').strip()

    # direct key fallback (user requested direct insertion)
    if not ds_api_key:
        ds_api_key = DEEPSEEK_API_KEY_HARDCODED

    deepseek_url = st.session_state.get('deepseek_base_url', 'https://api.deepseek.com').rstrip('/')
    endpoint = f"{deepseek_url}/v1/chat/completions"

    system_prompt = ('You are Rocky from Project Hail Mary, a smart and witty weather analyst. '
                     'Answer in a confident, grounded astronaut engineer voice, with short friendly messages.')

    if ds_api_key:
        try:
            payload = {
                'model': 'gpt-3.5-turbo',
                'messages': [
                    {'role': 'system', 'content': system_prompt},
                    {'role': 'user', 'content': f"Current weather context: {context_text}\nQuestion: {question}"}
                ],
                'temperature': 0.7,
                'max_tokens': 220,
            }
            headers = {
                'Authorization': f'Bearer {ds_api_key}',
                'Content-Type': 'application/json',
            }
            resp = requests.post(endpoint, json=payload, headers=headers, timeout=25)
            if resp.status_code == 200:
                data = resp.json()
                choices = data.get('choices') or []
                if choices and choices[0].get('message'):
                    content = choices[0]['message'].get('content', '').strip()
                    if content:
                        return f"Rocky: {content}"
                return 'Rocky: DeepSeek response was empty. Please ask again with another question.'

            if resp.status_code == 401:
                return 'Rocky: DeepSeek authentication failed (401). Make sure your DEEPSEEK_API_KEY is valid and not an OpenAI key.'

            if resp.status_code == 429:
                return 'Rocky: DeepSeek quota exceeded (429). Please check your plan/billing and try again later.'

            return f"Rocky: DeepSeek API error {resp.status_code}. {resp.text}".strip()
        except Exception as e:
            fallback_note = f"Rocky: DeepSeek request failed ({str(e)}). Falling back to local response. "
    else:
        fallback_note = 'Rocky: DeepSeek API key not configured. Using local fallback. '

    # Fallback local response (Rocky-style)
    q = question.lower()
    has_rain = 'rain' in context_text.lower() or 'storm' in context_text.lower() or 'precip' in context_text.lower()
    temp_val = None
    try:
        cleaned = ''.join(ch if ch.isdigit() or ch == '.' or ch == '-' else ' ' for ch in context_text)
        temp_val = float(cleaned.split()[0]) if cleaned.split() else None
    except Exception:
        temp_val = None

    if 'umbrella' in q or 'rain' in q or 'precip' in q:
        if has_rain:
            return f"{fallback_note}Rocky: Absolutely bring an umbrella; odds of getting wet are high. Stay coated."
        return f"{fallback_note}Rocky: Probably okay, but keep one handy if the sky darkens. Safety first."

    if 'go out' in q or 'outside' in q or 'sports' in q:
        if has_rain or 'storm' in context_text.lower():
            return f"{fallback_note}Rocky: Not the best day for plans outside. Wait for clear conditions, keep gear ready."
        if temp_val is not None and temp_val > 35:
            return f"{fallback_note}Rocky: It’s scorching—avoid long outdoor workouts. Prefer early morning or late evening."
        return f"{fallback_note}Rocky: Good for a quick trip. Keep sun protection and water with you."

    if 'cold' in q or 'hot' in q or 'temperature' in q:
        if temp_val is not None:
            if temp_val > 34:
                return f"{fallback_note}Rocky: It’s hefty heat; operate in cooler hours and hydrate heavily."
            if temp_val < 10:
                return f"{fallback_note}Rocky: That's cold. Layer up like a properly prepped astro-engineer."
            return f"{fallback_note}Rocky: The temp is comfortable; still watch for spikes or drops in your zone."

    return f"{fallback_note}Rocky: I got your query, but I need more specifics to give a precise plan. Ask about rain, wind, or temperature thresholds."

def render_forecast_cards(daily_data):
    q = question.lower()
    has_rain = 'rain' in context_text or 'storm' in context_text or 'precipitation' in context_text
    temp_val = None
    try:
        temp_val = float(''.join(ch for ch in context_text if ch.isdigit() or ch == '.' or ch == '-').split()[0])
    except Exception:
        temp_val = None

    if 'umbrella' in q or 'rain' in q or 'precip' in q:
        if has_rain:
            return 'Rocky: Absolutely bring an umbrella; odds of getting wet are high. Stay coated.'
        return 'Rocky: Probably okay, but keep one handy if the sky darkens. Safety first.'

    if 'go out' in q or 'outside' in q or 'sports' in q:
        if has_rain or 'storm' in context_text:
            return 'Rocky: Not the best day for plans outside. Wait for clear conditions, keep gear ready.'
        if temp_val is not None and temp_val > 35:
            return 'Rocky: It’s scorching—avoid long outdoor workouts. Prefer early morning or late evening.'
        return 'Rocky: Good for a quick trip. Keep sun protection and water with you.'

    if 'cold' in q or 'hot' in q or 'temperature' in q:
        if temp_val is not None:
            if temp_val > 34:
                return 'Rocky: It’s hefty heat; operate in cooler hours and hydrate heavily.'
            if temp_val < 10:
                return "Rocky: That's cold. Layer up like a properly prepped astro-engineer."
            return 'Rocky: The temp is comfortable; still watch for spikes or drops in your zone.'

    return 'Rocky: I got your query, but I need more specifics to give a precise plan. Ask about rain, wind, or temperature thresholds.'


def render_forecast_cards(daily_data):
    dates = daily_data['time']
    highs = daily_data['temperature_2m_max']
    lows = daily_data['temperature_2m_min']
    weather_codes = daily_data['weathercode']

    cards = st.columns(len(dates))
    for i, d in enumerate(dates):
        icon, text = resolve_weather_code(weather_codes[i])
        with cards[i]:
            st.markdown(f"""
                <div class='glass' style='text-align:center; padding:1rem;'>
                    <div style='font-size:2rem'>{icon}</div>
                    <div style='font-weight:700; margin-top:0.25rem;'>{datetime.datetime.fromisoformat(d).strftime('%a')}</div>
                    <div class='small-label'>{text}</div>
                    <div style='font-weight:600; margin-top:0.4rem;'>{format_temp(highs[i])} / {format_temp(lows[i])}</div>
                </div>
            """, unsafe_allow_html=True)


# ------------------- UI STRUCTURE -------------------
st.markdown('<div class="hero-title">🌦️ AI Weather Intelligence Assistant</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-subtitle">Premium glassmorphism dashboard with AI insights, forecasts, and chatbot interaction.</div>', unsafe_allow_html=True)

location_col, city_col, action_col = st.columns([1.3, 1, 1])

with location_col:
    st.markdown('### 📍 Auto detect location')
    detect = st.button('Use My Location', key='detect')

with city_col:
    typed_city = st.text_input('Enter City', placeholder='e.g. Bangalore, Chennai', key='city_input')
    suggested = [c for c in FAVORITE_CITIES if typed_city.lower() in c.lower()] if typed_city else FAVORITE_CITIES[:5]
    selected_city = st.selectbox('Or select from popular', suggested, index=0, key='city_select')

with action_col:
    st.markdown('### ')
    submit = st.button('Get Weather', key='fetch', help='Fetch latest weather for selected location')

# Initialize session state
if 'weather' not in st.session_state:
    st.session_state.weather = None
    st.session_state.last_city = None
    st.session_state.detected = None

# Priority: detect > typed > selected
if detect:
    detected_city, dlat, dlon, dcountry = get_location_by_ip()
    if detected_city:
        st.session_state.detected = (detected_city, dlat, dlon, dcountry)
        st.session_state.weather = None  # Reset weather to force fetch
    else:
        st.warning('Could not detect location. Please type a city name.')

city = typed_city.strip() if typed_city.strip() else selected_city
latitude = None
longitude = None
country = None
resolved_city = city

# Use detected location if available
if st.session_state.detected:
    resolved_city, latitude, longitude, country = st.session_state.detected
    st.session_state.detected = None  # Use it once and clear
elif city and city != st.session_state.last_city:
    # City changed - geocode it
    resolved_city, latitude, longitude, country = geocode_city(city)
    st.session_state.last_city = city
    st.session_state.weather = None  # Reset weather when city changes
elif city:
    # City hasn't changed, but if no weather data, geocode again
    if not st.session_state.weather:
        resolved_city, latitude, longitude, country = geocode_city(city)

# Fetch weather if button clicked or city just changed
if (submit or (city != st.session_state.last_city)) and resolved_city and latitude:
    with st.spinner('🔄 Fetching premium weather insights...'):
        st.session_state.weather = get_weather_data(latitude, longitude)
        st.session_state.last_city = city

if not st.session_state.weather:
    st.info('📍 Enter a city and click "Get Weather" to start exploring weather insights!')
    st.stop()

weather = st.session_state.weather
current = weather['current']
hourly = weather['hourly']
daily = weather['daily']

current_code = int(current.get('weathercode', 0))
condition_icon, condition_text = resolve_weather_code(current_code)

# Alerts
alerts = []
if current.get('temperature') is not None and current['temperature'] >= 34:
    alerts.append('🔥 Heatwave alert: high temperature expected. Stay hydrated!')
if daily.get('precipitation_sum') and max(daily['precipitation_sum']) >= 10:
    alerts.append('🌧️ Rain warning: heavy precipitation expected in next days.')
if current.get('weathercode') in [95, 99]:
    alerts.append('⛈️ Thunderstorm warning: avoid open spaces and tall objects.')

for alert in alerts:
    st.warning(alert)

# Hero cards
h1, h2 = st.columns([2, 1])
with h1:
    st.markdown(f"""
    <div class='glass'>
      <div style='display:flex; align-items:center; justify-content:space-between;'>
        <div>
            <div class='hero-title'>{condition_icon} {resolved_city}, {country or ''}</div>
            <div class='hero-subtitle'>{condition_text}</div>
        </div>
        <div style='font-size:2.6rem; font-weight:800;'>{format_temp(current.get('temperature'))}</div>
      </div>
      <div style='margin-top:0.8rem;'>
        <span class='badge'>Feels like {format_temp(current.get('apparent_temperature') or current.get('temperature'))}</span>
        <span class='badge'>Humidity {int(weather['hourly'].get('relativehumidity_2m',[0])[0]) if weather['hourly'].get('relativehumidity_2m') else '–'}%</span>
        <span class='badge'>Wind {round(current.get('wind_speed',0),1)} km/h</span>
      </div>
    </div>
    """, unsafe_allow_html=True)
with h2:
    st.markdown(f"""
    <div class='glass' style='padding: 1.2rem;'>
      <h4 style='margin-bottom:0.4rem;'>🌈 AI Insight</h4>
      <p>Right now: {condition_text.lower()} with {format_temp(current.get('temperature'))}. It feels like a premium experience.</p>
      <p class='small-label'>Forecast: {daily['temperature_2m_min'][0]}° / {daily['temperature_2m_max'][0]}° for today.</p>
    </div>
    """, unsafe_allow_html=True)

# Charts
st.markdown('## 📈 Temperature & Precipitation Trends')
with st.spinner('Rendering charts...'):
    hourly_time = [datetime.datetime.fromisoformat(t) for t in hourly['time']]
    hourly_df = pd.DataFrame({
        'time': hourly_time,
        'temp': hourly['temperature_2m'],
        'humidity': hourly['relativehumidity_2m'],
        'precipitation': hourly['precipitation']
    })

    # Temperature Chart with OLED styling
    fig = px.line(hourly_df, x='time', y='temp', title='Next 48 Hours Temperature', markers=True,
                  labels={'temp': 'Temp (°C)', 'time': 'Time'})
    fig.update_layout(
        plot_bgcolor='rgba(0, 0, 0, 0.95)', 
        paper_bgcolor='rgba(0, 0, 0, 0.0)',
        font=dict(color='#00ffff', size=12),
        title=dict(font=dict(color='#00ffff', size=18)),
        hovermode='x unified'
    )
    fig.update_traces(line=dict(width=4, color='#00ffff'), marker=dict(size=8, color='#ff00ff'))
    fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='rgba(0, 255, 255, 0.1)')
    fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='rgba(0, 255, 255, 0.1)')
    st.plotly_chart(fig, use_container_width=True)

    # Precipitation Chart with OLED styling (FIXED)
    fig2 = go.Figure()
    fig2.add_trace(go.Bar(
        x=hourly_df['time'], 
        y=hourly_df['precipitation'], 
        name='Precipitation (mm)', 
        marker=dict(
            color=hourly_df['precipitation'],
            colorscale=[[0, 'rgba(0, 255, 255, 0.2)'], [1, '#00ff88']],
            line=dict(color='#00ffff', width=1),
            showscale=False
        )
    ))
    fig2.update_layout(
        title='Hourly Precipitation',
        barmode='group', 
        xaxis_title='Time', 
        yaxis_title='Precipitation (mm)',
        plot_bgcolor='rgba(0, 0, 0, 0.95)', 
        paper_bgcolor='rgba(0, 0, 0, 0.0)', 
        font=dict(color='#00ffff', size=12),
        title_font=dict(color='#00ffff', size=18),
        hovermode='x unified'
    )
    fig2.update_xaxes(showgrid=True, gridwidth=1, gridcolor='rgba(0, 255, 255, 0.1)')
    fig2.update_yaxes(showgrid=True, gridwidth=1, gridcolor='rgba(0, 255, 255, 0.1)')
    st.plotly_chart(fig2, use_container_width=True)

# Weekly forecast cards
st.markdown('## ☀️ 7-Day Forecast')
render_forecast_cards(daily)

# Monthly Climate Data
st.markdown('## 📅 Annual Climate Profile')
monthly_data = get_monthly_climate(resolved_city)
if monthly_data:
    st.markdown(f'**Climate insights for {resolved_city} throughout the year:**')
    
    # Key months summary
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""
        <div class='glass' style='text-align:center; padding:1.2rem;'>
            <div style='font-size:2rem;'>🔥</div>
            <div style='color:#ff00ff; font-weight:700; margin-top:0.5rem;'>{monthly_data['hottest_month']}</div>
            <div class='small-label'>Hottest</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class='glass' style='text-align:center; padding:1.2rem;'>
            <div style='font-size:2rem;'>❄️</div>
            <div style='color:#00ffff; font-weight:700; margin-top:0.5rem;'>{monthly_data['coldest_month']}</div>
            <div class='small-label'>Coldest</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class='glass' style='text-align:center; padding:1.2rem;'>
            <div style='font-size:2rem;'>💧</div>
            <div style='color:#00ff88; font-weight:700; margin-top:0.5rem;'>{monthly_data['wettest_month']}</div>
            <div class='small-label'>Wettest</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class='glass' style='text-align:center; padding:1.2rem;'>
            <div style='font-size:2rem;'>☀️</div>
            <div style='color:#ffff00; font-weight:700; margin-top:0.5rem;'>{monthly_data['driest_month']}</div>
            <div class='small-label'>Driest</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Monthly temperatures chart
    st.markdown('### Monthly Temperature Range')
    monthly_df = pd.DataFrame({
        'Month': monthly_data['months'],
        'High': monthly_data['avg_high'],
        'Low': monthly_data['avg_low']
    })
    
    fig_month = go.Figure()
    fig_month.add_trace(go.Scatter(x=monthly_df['Month'], y=monthly_df['High'], name='Avg High', 
                                   mode='lines+markers', line=dict(color='#ff00ff', width=3),
                                   marker=dict(size=8)))
    fig_month.add_trace(go.Scatter(x=monthly_df['Month'], y=monthly_df['Low'], name='Avg Low',
                                   mode='lines+markers', line=dict(color='#00ffff', width=3),
                                   marker=dict(size=8)))
    fig_month.update_layout(
        title='Monthly Temperature Profile', 
        xaxis_title='Month', 
        yaxis_title='Temperature (°C)',
        plot_bgcolor='rgba(0, 0, 0, 0.95)', 
        paper_bgcolor='rgba(0, 0, 0, 0.0)',
        font=dict(color='#00ffff', size=12),
        hovermode='x unified'
    )
    fig_month.update_xaxes(showgrid=True, gridwidth=1, gridcolor='rgba(0, 255, 255, 0.1)')
    fig_month.update_yaxes(showgrid=True, gridwidth=1, gridcolor='rgba(0, 255, 255, 0.1)')
    st.plotly_chart(fig_month, use_container_width=True)
    
    # Monthly rainfall chart
    st.markdown('### Monthly Rainfall Distribution')
    fig_rain = go.Figure()
    fig_rain.add_trace(go.Bar(
        x=monthly_df['Month'], 
        y=monthly_data['rainfall'],
        marker=dict(
            color=monthly_data['rainfall'],
            colorscale=[[0, 'rgba(0, 255, 136, 0.3)'], [1, '#0088ff']],
            line=dict(color='#00ffff', width=1),
            showscale=False
        )
    ))
    fig_rain.update_layout(
        title='Average Monthly Rainfall (mm)',
        xaxis_title='Month',
        yaxis_title='Rainfall (mm)',
        plot_bgcolor='rgba(0, 0, 0, 0.95)',
        paper_bgcolor='rgba(0, 0, 0, 0.0)',
        font=dict(color='#00ffff', size=12),
        title_font=dict(color='#00ffff', size=16)
    )
    fig_rain.update_xaxes(showgrid=True, gridwidth=1, gridcolor='rgba(0, 255, 255, 0.1)')
    fig_rain.update_yaxes(showgrid=True, gridwidth=1, gridcolor='rgba(0, 255, 255, 0.1)')
    st.plotly_chart(fig_rain, use_container_width=True)

# DeepSeek API key input
st.sidebar.markdown('## 🔐 DeepSeek API Integration')
if 'deepseek_api_key' not in st.session_state:
    st.session_state.deepseek_api_key = ''
if 'deepseek_base_url' not in st.session_state:
    st.session_state.deepseek_base_url = 'https://api.deepseek.com'

ds_key_input = st.sidebar.text_input('DeepSeek API key', value=st.session_state.deepseek_api_key, type='password')
if ds_key_input:
    st.session_state.deepseek_api_key = ds_key_input.strip()

st.session_state.deepseek_base_url = st.sidebar.text_input('DeepSeek URL', value=st.session_state.deepseek_base_url)

deepseek_key_used = bool(
    st.session_state.deepseek_api_key
    or os.environ.get('DEEPSEEK_API_KEY')
)
if deepseek_key_used:
    st.sidebar.success('DeepSeek ready: key configured')
else:
    st.sidebar.warning('DeepSeek not configured: set DEEPSEEK_API_KEY or add it in sidebar')

# weather history and climate section
weather_history = get_history_for_city(resolved_city)
if weather_history:
    st.markdown('## 🌍 Weather & Climate History')
    st.markdown(f'**Notable weather events and climate incidents in {resolved_city}:**')
    
    for i, item in enumerate(weather_history):
        with st.container():
            col_arrow, col_content = st.columns([0.08, 0.92])
            with col_arrow:
                st.markdown('<div style="color:#d8a3ff; font-size:1.5rem; margin-top:0.8rem;">📌</div>', unsafe_allow_html=True)
            with col_content:
                st.markdown(f"""
                <div class='history-item'>
                    <div style='font-size:1.1rem; font-weight:700; color:#00ffff;'>{item['event']}</div>
                    <div style='color:#00ff88; font-size:0.9rem; margin-top:0.3rem;'>📅 {item['date']}</div>
                    <div style='color:#ffff00; margin-top:0.4rem; font-weight:500;'>Impact: {item['impact']}</div>
                    <div style='color:#ff00ff; margin-top:0.3rem;'>💧 {item['rainfall']}</div>
                    <div style='color:#a0d8ff; margin-top:0.3rem; font-size:0.9rem; font-style:italic;'>{item['details']}</div>
                </div>
                """, unsafe_allow_html=True)
# AI Chatbot
st.markdown('## 💬 Weather Chatbot')
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

with st.form('weather_chat_form'):
    user_question = st.text_input('Ask anything about today’s weather', placeholder='Can I go out today? Is it good for sports?')
    submitted_chat = st.form_submit_button('Ask AI')

if submitted_chat and user_question:
    context_text = (f"Current: {condition_text}, temp {current.get('temperature')} °C, "
                    f"wind {current.get('wind_speed', 0)} km/h, "
                    f"humidity {weather['hourly'].get('relativehumidity_2m',[None])[0]}%.")
    ans = ai_response(user_question, context_text)
    st.session_state.chat_history.append((user_question, ans))

for q, a in st.session_state.chat_history[-8:]:
    rocky_text = a.replace('Rocky:', '').strip() if isinstance(a, str) else a
    st.markdown(f"""
        <div class='chat-entry user-msg'>
            <strong>🧑 You:</strong> {q}
        </div>
        <div class='chat-entry assistant-msg'>
            <strong>🤖 Rocky:</strong> {rocky_text}
        </div>
    """, unsafe_allow_html=True)

# Embedded wow feature: flashlight mood and suggestion
st.markdown('## 🌟 Premium Insights')
colm1, colm2 = st.columns(2)
with colm1:
    st.markdown("""
    <div class='glass' style='padding:1rem;'>
      <h4>Smart micro-interactions</h4>
      <ul>
        <li>Hover effect on cards and live scale.</li>
        <li>Responsive interactive chart.</li>
      </ul>
    </div>
    """, unsafe_allow_html=True)
with colm2:
    st.markdown("""
    <div class='glass' style='padding:1rem;'>
      <h4>Unique wow functions</h4>
      <ul>
        <li>Location auto-detection from IP.</li>
        <li>AI chatbot with real contextual answers.</li>
      </ul>
    </div>
    """, unsafe_allow_html=True)

# Cautionary edge-case handling
if not weather or not current:
    st.error('Unable to load weather details. Try another city or refresh.')
