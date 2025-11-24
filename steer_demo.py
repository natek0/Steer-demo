from flask import Flask, render_template_string, redirect, url_for, session
import json
import time

app = Flask(__name__)
app.secret_key = 'steer_demo_secret'

MOCK_TIKTOK_DATA = {
    "profile": {
        "username": "steer_brand_official",
        "display_name": "Steer Official",
        "followers_count": 45200,
        "likes_count": 1250000,
        "avatar_url": "https://ui-avatars.com/api/?name=Steer+Official&background=000&color=fff&size=128"
    },
    "audience": {
        "gender": {"female": 68, "male": 32},
        "top_cities": ["New York, US", "Los Angeles, US", "London, UK"],
        "age_split": [
            {"label": "18-24", "pct": 45},
            {"label": "25-34", "pct": 30},
            {"label": "35+", "pct": 25}
        ]
    },
    "recent_videos": [
        {
            "id": "v1", 
            "caption": "Summer Campaign Launch 🚀 #Steer #SummerVibes", 
            "date": "Sep 20, 2025",
            "views": 154000, 
            "likes": 24500, 
            "comments": 430, 
            "shares": 1200,
            "engagement_rate": "16.9%",
            "cover": "https://placehold.co/150x250/E8125C/white?text=Summer+Launch"
        },
        {
            "id": "v2", 
            "caption": "Behind the scenes at the HQ 🏢", 
            "date": "Sep 18, 2025",
            "views": 42000, 
            "likes": 3200, 
            "comments": 120, 
            "shares": 50,
            "engagement_rate": "8.0%",
            "cover": "https://placehold.co/150x250/25F4EE/black?text=BTS+HQ"
        },
        {
            "id": "v3", 
            "caption": "User Spotlight: @SarahJenkins tries the new kit!", 
            "date": "Sep 15, 2025",
            "views": 89000, 
            "likes": 12000, 
            "comments": 890, 
            "shares": 3400,
            "engagement_rate": "18.3%",
            "cover": "https://placehold.co/150x250/000000/white?text=User+Spotlight"
        }
    ],
    "social_listening": [
        {"user": "alex_marketing", "type": "Mention", "content": "Loving the data from @steer_brand_official", "date": "2h ago"},
        {"user": "creative_agency_x", "type": "Tag", "content": "Tagged you in a video", "date": "5h ago"},
        {"user": "viral_creator_99", "type": "Hashtag", "content": "Using #Steer for my analytics", "date": "1d ago"}
    ]
}


# TEMPLATES

# 1. LOGIN SCREEN
LOGIN_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <title>Steer | Login</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
</head>
<body class="bg-gray-50 h-screen flex items-center justify-center font-sans">
    <div class="bg-white p-10 rounded-xl shadow-xl w-96 text-center border border-gray-100">
        <h1 class="text-3xl font-extrabold mb-1 tracking-tight">Steer.</h1>
        <p class="text-gray-400 mb-8 text-xs uppercase tracking-widest">Influencer Intelligence</p>
        
        <a href="{{ url_for('fake_tiktok_oauth') }}" class="group flex items-center justify-center w-full bg-black text-white font-bold py-4 px-4 rounded-lg hover:bg-gray-800 transition shadow-lg">
            <i class="fab fa-tiktok mr-3 text-2xl text-[#FE2C55] group-hover:text-white transition"></i>
            Connect TikTok
        </a>
        <p class="text-xs text-gray-400 mt-6">Secure integration via TikTok Login Kit.</p>
    </div>
</body>
</html>
"""

# 2. CONSENT SCREEN
CONSENT_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <title>Authorize Steer</title>
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-gray-100 h-screen flex items-center justify-center font-sans">
    <div class="bg-white rounded-lg shadow-sm w-[400px] overflow-hidden">
        <div class="p-6 border-b border-gray-100 text-center">
            <h2 class="text-xl font-bold">TikTok</h2>
        </div>
        <div class="p-8">
            <div class="text-center mb-6">
                <img src="https://ui-avatars.com/api/?name=Steer+App&background=000&color=fff" class="w-16 h-16 rounded-full mx-auto mb-3 shadow-sm">
                <h3 class="text-lg font-bold">Authorize Steer?</h3>
                <p class="text-gray-500 text-sm">Access your TikTok account</p>
            </div>
            <div class="space-y-4 mb-8">
                <div class="flex items-start gap-3">
                    <div class="text-gray-400">✓</div>
                    <div>
                        <p class="font-semibold text-sm">user.info.basic</p>
                        <p class="text-xs text-gray-400">Read profile info (username, image)</p>
                    </div>
                </div>
                <div class="flex items-start gap-3">
                    <div class="text-gray-400">✓</div>
                    <div>
                        <p class="font-semibold text-sm">video.list</p>
                        <p class="text-xs text-gray-400">Read public videos & performance stats</p>
                    </div>
                </div>
            </div>
            <a href="{{ url_for('complete_auth') }}" class="block w-full bg-[#FE2C55] hover:bg-[#E02045] text-white text-center font-bold py-3 rounded text-sm transition">
                Authorize
            </a>
            <a href="{{ url_for('home') }}" class="block w-full text-gray-400 text-center text-xs mt-4 hover:underline">Cancel</a>
        </div>
    </div>
</body>
</html>
"""

# 3. DASHBOARD 
DASHBOARD_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <title>Steer | Dashboard</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
</head>
<body class="bg-[#F3F4F6] min-h-screen font-sans text-gray-800">

    <nav class="bg-white border-b border-gray-200 px-8 py-4 flex justify-between items-center sticky top-0 z-50 shadow-sm">
        <div class="flex items-center gap-2">
            <span class="text-2xl font-extrabold tracking-tight">Steer.</span>
        </div>
        <div class="flex items-center gap-4">
            <div class="text-right hidden md:block">
                <p class="text-sm font-bold">{{ data.profile.display_name }}</p>
                <p class="text-xs text-green-600 flex items-center justify-end gap-1">
                    <span class="w-2 h-2 bg-green-500 rounded-full animate-pulse"></span> Connected
                </p>
            </div>
            <img src="{{ data.profile.avatar_url }}" class="w-10 h-10 rounded-full border border-gray-200">
        </div>
    </nav>

    <main class="max-w-7xl mx-auto p-6 space-y-6">

        <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div class="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
                <p class="text-xs text-gray-500 uppercase font-bold tracking-wider mb-1">Followers</p>
                <p class="text-2xl font-black text-gray-900">{{ "{:,}".format(data.profile.followers_count) }}</p>
            </div>
            <div class="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
                <p class="text-xs text-gray-500 uppercase font-bold tracking-wider mb-1">Total Likes</p>
                <p class="text-2xl font-black text-gray-900">{{ "{:,}".format(data.profile.likes_count) }}</p>
            </div>
            <div class="bg-white p-6 rounded-xl shadow-sm border border-gray-100 md:col-span-2 flex items-center justify-between">
                <div>
                    <p class="text-xs text-gray-500 uppercase font-bold tracking-wider mb-1">Integration Status</p>
                    <p class="text-sm font-medium text-green-600"><i class="fas fa-check-circle mr-1"></i> Data Syncing Active</p>
                </div>
                <div class="text-right">
                     <p class="text-xs text-gray-400">Next sync: 14 mins</p>
                </div>
            </div>
        </div>

        <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
            
            <div class="lg:col-span-2 space-y-6">
                <div class="flex justify-between items-end">
                    <h3 class="font-bold text-xl text-gray-900">Campaign Performance</h3>
                    <button class="text-xs bg-black text-white px-3 py-1 rounded">Last 30 Days</button>
                </div>

                {% for video in data.recent_videos %}
                <div class="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden flex hover:shadow-md transition">
                    <div class="w-32 bg-gray-100 flex-shrink-0 relative">
                        <img src="{{ video.cover }}" class="w-full h-full object-cover">
                        <div class="absolute bottom-1 right-1 bg-black/70 text-white text-[10px] px-1 rounded">0:15</div>
                    </div>
                    
                    <div class="p-4 flex-grow">
                        <div class="flex justify-between items-start mb-2">
                            <h4 class="font-bold text-gray-900 text-sm line-clamp-1">{{ video.caption }}</h4>
                            <span class="text-xs text-gray-400">{{ video.date }}</span>
                        </div>
                        
                        <div class="grid grid-cols-4 gap-4 mt-3">
                            <div class="text-center bg-gray-50 rounded p-2">
                                <p class="text-[10px] text-gray-500 uppercase">Views</p>
                                <p class="font-bold text-sm">{{ "{:,}".format(video.views) }}</p>
                            </div>
                            <div class="text-center bg-gray-50 rounded p-2">
                                <p class="text-[10px] text-gray-500 uppercase">Likes</p>
                                <p class="font-bold text-sm">{{ "{:,}".format(video.likes) }}</p>
                            </div>
                            <div class="text-center bg-gray-50 rounded p-2">
                                <p class="text-[10px] text-gray-500 uppercase">Comments</p>
                                <p class="font-bold text-sm">{{ "{:,}".format(video.comments) }}</p>
                            </div>
                            <div class="text-center bg-blue-50 rounded p-2 border border-blue-100">
                                <p class="text-[10px] text-blue-500 uppercase">Eng. Rate</p>
                                <p class="font-bold text-sm text-blue-700">{{ video.engagement_rate }}</p>
                            </div>
                        </div>
                    </div>
                </div>
                {% endfor %}

                <div class="bg-white rounded-xl shadow-sm border border-gray-100 p-6 mt-8">
                    <h3 class="font-bold text-lg mb-4 flex items-center gap-2">
                        <i class="fas fa-satellite-dish text-gray-400"></i> Social Listening
                    </h3>
                    <div class="overflow-x-auto">
                        <table class="w-full text-sm text-left">
                            <thead class="text-xs text-gray-400 uppercase bg-gray-50 border-b">
                                <tr>
                                    <th class="px-4 py-3">Source</th>
                                    <th class="px-4 py-3">Type</th>
                                    <th class="px-4 py-3">Content Snippet</th>
                                    <th class="px-4 py-3">Time</th>
                                </tr>
                            </thead>
                            <tbody class="divide-y divide-gray-100">
                                {% for item in data.social_listening %}
                                <tr class="hover:bg-gray-50">
                                    <td class="px-4 py-3 font-medium">@{{ item.user }}</td>
                                    <td class="px-4 py-3">
                                        <span class="bg-purple-100 text-purple-700 text-xs font-bold px-2 py-1 rounded">{{ item.type }}</span>
                                    </td>
                                    <td class="px-4 py-3 text-gray-500 italic">"{{ item.content }}"</td>
                                    <td class="px-4 py-3 text-gray-400 text-xs">{{ item.date }}</td>
                                </tr>
                                {% endfor %}
                            </tbody>
                        </table>
                    </div>
                </div>

            </div>

            <div class="space-y-6">
                <div class="bg-white p-6 rounded-xl shadow-sm border border-gray-100">
                    <h3 class="font-bold text-gray-900 mb-4">Audience Demographics</h3>
                    
                    <div class="mb-6">
                        <p class="text-xs font-bold text-gray-400 uppercase mb-2">Gender</p>
                        <div class="flex items-center gap-2 mb-1">
                            <div class="h-2 bg-pink-500 rounded-full" style="width: 68%"></div>
                            <div class="h-2 bg-blue-400 rounded-full" style="width: 32%"></div>
                        </div>
                        <div class="flex justify-between text-xs text-gray-500">
                            <span>Female 68%</span>
                            <span>Male 32%</span>
                        </div>
                    </div>

                    <div class="mb-6">
                        <p class="text-xs font-bold text-gray-400 uppercase mb-2">Age Group</p>
                        <div class="space-y-2">
                            {% for age in data.audience.age_split %}
                            <div class="flex justify-between items-center text-sm">
                                <span class="text-gray-600">{{ age.label }}</span>
                                <span class="font-bold">{{ age.pct }}%</span>
                            </div>
                            <div class="w-full bg-gray-100 rounded-full h-1.5">
                                <div class="bg-gray-800 h-1.5 rounded-full" style="width: {{ age.pct }}%"></div>
                            </div>
                            {% endfor %}
                        </div>
                    </div>

                    <div>
                         <p class="text-xs font-bold text-gray-400 uppercase mb-2">Top Cities</p>
                         <ul class="text-sm space-y-2 text-gray-600">
                             {% for city in data.audience.top_cities %}
                             <li class="flex items-center gap-2"><i class="fas fa-map-marker-alt text-gray-300"></i> {{ city }}</li>
                             {% endfor %}
                         </ul>
                    </div>
                </div>
            </div>

        </div>
    </main>
</body>
</html>
"""


# APP LOGIC

@app.route('/')
def home():
    if session.get('tiktok_token'):
        return render_template_string(DASHBOARD_HTML, data=MOCK_TIKTOK_DATA)
    return render_template_string(LOGIN_HTML)

@app.route('/auth/tiktok')
def fake_tiktok_oauth():
    return render_template_string(CONSENT_HTML)

@app.route('/auth/tiktok/callback')
def complete_auth():
    time.sleep(1)
    session['tiktok_token'] = "mock_token_12345"
    return redirect(url_for('home'))

@app.route('/reset')
def reset():
    session.clear()
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)

    