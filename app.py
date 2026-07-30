# ============================================================
#  GM Music — AI Chatbot, Browse Songs, Multi-Playlist Studio
# ============================================================

from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from pymongo import MongoClient
from bson.objectid import ObjectId
import random
from datetime import datetime
import os
import pickle

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

app = Flask(__name__)
app.secret_key = 'super_secret_music_key_123'
app.config['TEMPLATES_AUTO_RELOAD'] = True
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0

# ---------- Authentication Setup ----------
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@app.after_request
def add_header(response):
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response

# ---------- MongoDB Setup ----------
client = MongoClient('mongodb://localhost:27017/')
db = client['gm_music_db']
songs_collection = db['songs']
users_collection = db['users']
playlists_meta = db['playlists_meta']
playlist_items = db['playlist_items']
downloads_collection = db['downloads']

# User Model
class User(UserMixin):
    def __init__(self, user_id, username):
        self.id = user_id
        self.username = username

@login_manager.user_loader
def load_user(user_id):
    user_data = users_collection.find_one({"_id": ObjectId(user_id)})
    if user_data:
        return User(str(user_data["_id"]), user_data["username"])
    return None

# ---------- Helper: Multi-Playlist ----------
def get_default_playlist(user_id):
    default = playlists_meta.find_one({"user_id": user_id, "is_default": True})
    if not default:
        pid = playlists_meta.insert_one({
            "user_id": user_id, 
            "name": "My Favorites ❤️", 
            "is_default": True,
            "created_at": datetime.now()
        }).inserted_id
        return str(pid)
    return str(default["_id"])

# ---------- ML Models (Mood & Intent) ----------
# =============================================================
# TRAINING DATA — Real labeled sentences used to teach the model
# Each key is a mood CLASS, each string is one training example.
# =============================================================
data = {
    "happy": [
        # -- Original training data (14 samples) --
        "I am so happy", "feeling great", "wonderful day", "life is beautiful",
        "smiling", "excited", "overjoyed", "thrilled",
        "loving this vibe", "everything is perfect", "party mood",
        "so much joy", "positive energy", "full of life",
        # -- DUMMY DATA added for better accuracy (6 samples) --
        "best day ever", "I feel awesome", "good vibes only",
        "can't stop smiling", "feeling on top of the world", "I want to dance"
    ],
    "sad": [
        # -- Original training data (15 samples) --
        "I feel sad", "depressed", "lonely", "broken heart", "crying",
        "so low", "everything is dark", "pain in my soul",
        "feeling empty", "broken", "hurting", "can't go on",
        "miss my ex", "love failure", "heartbreak",
        # -- DUMMY DATA added for better accuracy (5 samples) --
        "I want to cry", "feeling blue", "tears won't stop",
        "missing someone badly", "breakup songs please"
    ],
    "angry": [
        # -- Original training data (10 samples) --
        "I am angry", "so mad", "furious", "irritated", "frustrated",
        "hate this", "rage", "annoyed", "pissed off", "fed up",
        # -- DUMMY DATA added for better accuracy (5 samples) --
        "boiling with anger", "I want to scream", "I am livid",
        "I need intense music", "heavy metal mood"
    ],
    "calm": [
        # -- Original training data (10 samples) --
        "calm down", "relaxing", "peaceful", "meditation", "serene",
        "chill vibes", "quiet", "soft music", "soothing", "zen",
        # -- DUMMY DATA added for better accuracy (5 samples) --
        "lo-fi vibes", "study mood", "cozy indoor feeling",
        "coffee and soft music", "sleepy and relaxed"
    ],
    "energetic": [
        # -- Original training data (10 samples) --
        "energetic", "pumped up", "gym music", "workout", "motivation",
        "power", "hype", "active", "beat drop", "dynamic",
        # -- DUMMY DATA added for better accuracy (5 samples) --
        "beast mode activated", "I am going to the gym", "morning run music",
        "feeling unstoppable", "adrenaline rush"
    ],
    "devotional": [
        # -- Original training data (10 samples) --
        "feeling spiritual", "prayer", "god bless", "divine", "religious",
        "bhakti", "bhajan", "faith", "worship", "sacred",
        # -- DUMMY DATA added for better accuracy (5 samples) --
        "hanuman chalisa please", "lord krishna songs", "morning aarti mood",
        "sufi songs please", "navratri mood"
    ],
    "patriotic": [
        # -- Original training data (9 samples) --
        "patriotic", "country", "national anthem", "proud indian", "soldier",
        "unity", "love for country", "vande mataram", "freedom",
        # -- DUMMY DATA added for better accuracy (5 samples) --
        "independence day mood", "desh bhakti songs", "jai hind music",
        "salute to the army", "jana gana mana please"
    ],
    "regional": [
        # -- Original training data (12 samples) --
        "telugu songs", "tamil music", "malayalam tracks", "bhojpuri hits",
        "srivalli", "arabic kuthu", "naa ready",
        "south indian music", "regional vibe", "bhojpuri gaana",
        "telugu cinema", "tamil dance",
        # -- DUMMY DATA added for better accuracy (4 samples) --
        "kannada songs please", "old telugu songs", "new tamil hits", "punjabi music"
    ]
}

mood_texts = []
mood_labels = []
for mood, texts in data.items():
    mood_texts.extend(texts)
    label = mood if mood != 'regional' else 'happy'
    mood_labels.extend([label] * len(texts))

MOOD_MODEL_PATH  = os.path.join(os.path.dirname(__file__), 'mood_model.pkl')
INTENT_MODEL_PATH = os.path.join(os.path.dirname(__file__), 'intent_model.pkl')

def train_and_evaluate_mood():
    """Train mood model with train/test split, print accuracy, return model."""
    X_train, X_test, y_train, y_test = train_test_split(
        mood_texts, mood_labels, test_size=0.2, random_state=42, stratify=None
    )
    model = make_pipeline(
        TfidfVectorizer(ngram_range=(1, 2), stop_words='english'),
        LogisticRegression(max_iter=2000)
    )
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print("\n" + "="*50)
    print(f"  MOOD MODEL — Train size: {len(X_train)}, Test size: {len(X_test)}")
    print(f"  Test Accuracy: {acc*100:.1f}%")
    print("  Classification Report:")
    print(classification_report(y_test, y_pred, zero_division=0))
    print("="*50 + "\n")
    # Re-train on full data for best production performance
    model.fit(mood_texts, mood_labels)
    return model

def train_and_evaluate_intent(mood_model_texts):
    """Train intent model with train/test split, print accuracy, return model."""
    intent_texts = ["hi", "hello", "hey", "help", "guide", "commands"] + mood_model_texts
    intent_labels = ["greeting"]*3 + ["help"]*3 + ["mood"]*len(mood_model_texts)
    X_train, X_test, y_train, y_test = train_test_split(
        intent_texts, intent_labels, test_size=0.2, random_state=42
    )
    model = make_pipeline(
        TfidfVectorizer(ngram_range=(1, 2)),
        LogisticRegression(max_iter=2000)
    )
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print("="*50)
    print(f"  INTENT MODEL — Train size: {len(X_train)}, Test size: {len(X_test)}")
    print(f"  Test Accuracy: {acc*100:.1f}%")
    print("  Classification Report:")
    print(classification_report(y_test, y_pred, zero_division=0))
    print("="*50 + "\n")
    # Re-train on full data
    model.fit(intent_texts, intent_labels)
    return model

# Load from pkl if exists, otherwise train fresh and save
if os.path.exists(MOOD_MODEL_PATH) and os.path.exists(INTENT_MODEL_PATH):
    print("[ML] Loading saved models from disk...")
    with open(MOOD_MODEL_PATH, 'rb') as f:
        mood_recommender_model = pickle.load(f)
    with open(INTENT_MODEL_PATH, 'rb') as f:
        intent_model = pickle.load(f)
    print("[ML] Models loaded successfully. Skipping retraining.")
else:
    print("[ML] No saved models found. Training from scratch...")
    mood_recommender_model = train_and_evaluate_mood()
    intent_model = train_and_evaluate_intent(mood_texts)
    with open(MOOD_MODEL_PATH, 'wb') as f:
        pickle.dump(mood_recommender_model, f)
    with open(INTENT_MODEL_PATH, 'wb') as f:
        pickle.dump(intent_model, f)
    print("[ML] Models trained and saved to disk.")

# ---------- Routes ----------

@app.route("/")
@login_required
def index():
    return render_template("index.html", username=current_user.username)

@app.route("/login")
def login():
    if current_user.is_authenticated: return redirect(url_for('index'))
    return render_template("login.html")

@app.route("/signup")
def signup():
    if current_user.is_authenticated: return redirect(url_for('index'))
    return render_template("signup.html")

@app.route("/api/auth", methods=["POST"])
def api_auth():
    data = request.get_json()
    action, username, password = data.get("action"), data.get("username", "").strip(), data.get("password", "").strip()
    if not username or not password: return jsonify({"error": "Missing credentials"}), 400
    if action == "signup":
        if users_collection.find_one({"username": username}): return jsonify({"error": "User exists"}), 400
        user_id = users_collection.insert_one({"username": username, "password": generate_password_hash(password)}).inserted_id
        login_user(User(str(user_id), username))
        get_default_playlist(str(user_id))
        return jsonify({"success": True})
    else:
        user = users_collection.find_one({"username": username})
        if user and check_password_hash(user["password"], password):
            login_user(User(str(user["_id"]), username))
            return jsonify({"success": True})
        return jsonify({"error": "Invalid credentials"}), 401

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

# ---------- AI Chat ----------
@app.route("/api/chat", methods=["POST"])
@login_required
def chat():
    user_input = request.get_json().get("message", "").strip().lower()
    if not user_input: return jsonify({"response": "I'm listening!", "songs": []})
    
    lang_keywords = {
        "hindi": ["hindi", "bollywood"],
        "english": ["english", "hollywood"],
        "kannada": ["kannada", "sandalwood"],
        "tamil": ["tamil", "kollywood"],
        "telugu": ["telugu", "tollywood"],
        "malayalam": ["malayalam", "mollywood"],
        "spanish": ["spanish"]
    }
    lang = None
    for k, v in lang_keywords.items():
        if any(x in user_input for x in v):
            lang = k
            break
    intent = intent_model.predict([user_input])[0]
    
    if intent == "greeting": 
        return jsonify({"response": "Hey! I'm Arena, your personal AI music companion. How's your day going? Tell me how you're feeling!", "songs": []})
    if intent == "help": 
        return jsonify({"response": "I can help you find music based on your mood. Just say something like 'I'm feeling productive' or 'I need some sad songs to cry to'.", "songs": []})
    
    mood = mood_recommender_model.predict([user_input])[0]
    query = {"mood": mood, "audio_url": {"$ne": ""}}
    if lang: query["language"] = lang
    
    songs = list(songs_collection.find(query, {"_id":1,"song":1,"artist":1,"audio_url":1,"cover_url":1,"language":1,"mood":1}))
    for s in songs: s["_id"] = str(s["_id"])
    
    responses = {
        "happy": [
            "That's awesome! Let's keep those good vibes going with some upbeat tracks.",
            "Glad to hear you're feeling great! Here's some music to match that energy.",
            "Happiness looks good on you! Check out these cheerful tunes."
        ],
        "sad": [
            "I'm sorry you're feeling down. Music is a great healer—here are some soulful tracks for you.",
            "It's okay to feel this way. Let these melodies keep you company.",
            "Sending you a virtual hug. Maybe these songs can help you find some comfort."
        ],
        "angry": [
            "I get it, sometimes you just need to let it out. Here's some powerful music to match your intensity.",
            "Feeling the heat? Let's channel that energy into some heavy hitters.",
            "Rage on! These tracks are as intense as you're feeling right now."
        ],
        "calm": [
            "Time to unwind. Here are some serene tracks to help you find your zen.",
            "Just breathe. Let these soothing melodies wash over you.",
            "Perfect mood for some relaxation. Enjoy these peaceful vibes."
        ],
        "energetic": [
            "Let's go! Time to get that heart rate up with some high-octane tracks.",
            "Feeling pumped? These beats will keep you moving!",
            "Power mode activated! Here's your soundtrack for crushing it."
        ],
        "devotional": [
            "Finding peace in the divine. Here are some spiritual tracks for your soul.",
            "Let these sacred melodies bring you closer to serenity.",
            "A beautiful moment for reflection. Enjoy these devotional songs."
        ],
        "patriotic": [
            "Pride and honor! Here are some tracks that celebrate the spirit of the nation.",
            "Feeling the love for your country? These songs are for you.",
            "Saluting the spirit of unity with these patriotic melodies."
        ]
    }
    
    mood_response = random.choice(responses.get(mood, ["I've found some tracks that match your vibe!"]))
    
    return jsonify({
        "response": f"{mood_response} I've picked out some **{mood}** tracks for you.",
        "songs": random.sample(songs, min(5, len(songs))) if songs else [],
        "mood": mood
    })

# ---------- Browse ----------
@app.route("/api/browse")
@login_required
def browse():
    mood, lang, page = request.args.get("mood"), request.args.get("language"), int(request.args.get("page", 1))
    search = request.args.get("search", "").strip()
    
    query = {"audio_url": {"$ne": ""}}
    if mood: query["mood"] = mood
    if lang: query["language"] = lang
    if search:
        query["$or"] = [
            {"song": {"$regex": search, "$options": "i"}},
            {"artist": {"$regex": search, "$options": "i"}}
        ]
    
    total = songs_collection.count_documents(query)
    songs = list(songs_collection.find(query).skip((page-1)*12).limit(12))
    for s in songs: s["_id"] = str(s["_id"])
    return jsonify({"songs": songs, "pages": (total + 11) // 12})

# ---------- Downloads API ----------
@app.route("/api/downloads", methods=["GET"])
@login_required
def get_downloads():
    items = list(downloads_collection.find({"user_id": current_user.id}))
    for item in items: item["_id"] = str(item["_id"])
    return jsonify(items)

@app.route("/api/downloads/add", methods=["POST"])
@login_required
def add_download():
    data = request.get_json()
    song = data.get("song", {})
    if not song: return jsonify({"error": "No song data"}), 400
    
    # Check if already downloaded
    exists = downloads_collection.find_one({"user_id": current_user.id, "song": song.get("song")})
    if not exists:
        downloads_collection.insert_one({
            "user_id": current_user.id,
            "song": song.get("song"),
            "artist": song.get("artist"),
            "audio_url": song.get("audio_url"),
            "cover_url": song.get("cover_url"),
            "mood": song.get("mood"),
            "language": song.get("language"),
            "original_id": song.get("_id")
        })
    return jsonify({"success": True})

@app.route("/api/downloads/remove/<original_id>", methods=["DELETE"])
@login_required
def remove_download(original_id):
    downloads_collection.delete_one({"user_id": current_user.id, "original_id": original_id})
    return jsonify({"success": True})

# ---------- Playlists ----------
@app.route("/api/playlists")
@login_required
def get_playlists():
    lists = list(playlists_meta.find({"user_id": current_user.id}))
    for l in lists: l["_id"] = str(l["_id"])
    return jsonify(lists)

@app.route("/api/playlists/create", methods=["POST"])
@login_required
def create_playlist():
    name = request.get_json().get("name", "New Playlist")
    pid = playlists_meta.insert_one({"user_id": current_user.id, "name": name, "is_default": False, "created_at": datetime.now()}).inserted_id
    return jsonify({"success": True, "id": str(pid), "name": name})

@app.route("/api/playlist/<pid>")
@login_required
def get_playlist_items(pid):
    items = list(playlist_items.find({"playlist_id": pid}).sort("order", 1))
    for i in items: i["_id"] = str(i["_id"])
    return jsonify(items)

@app.route("/api/playlist/add", methods=["POST"])
@login_required
def add_to_playlist():
    data = request.get_json()
    song, pid = data.get("song"), data.get("playlist_id") or get_default_playlist(current_user.id)
    if playlist_items.find_one({"playlist_id": pid, "song": song["song"], "artist": song["artist"]}):
        return jsonify({"error": "Already in playlist"}), 400
    song["playlist_id"] = pid
    song["order"] = playlist_items.count_documents({"playlist_id": pid})
    song.pop("_id", None)
    playlist_items.insert_one(song)
    return jsonify({"success": True})

@app.route("/api/playlist/remove/<song_id>", methods=["DELETE"])
@login_required
def remove_song(song_id):
    playlist_items.delete_one({"_id": ObjectId(song_id)})
    return jsonify({"success": True})

@app.route("/api/playlist/rename", methods=["POST"])
@login_required
def rename_playlist():
    data = request.get_json()
    playlists_meta.update_one({"_id": ObjectId(data["playlist_id"]), "user_id": current_user.id}, {"$set": {"name": data["name"]}})
    return jsonify({"success": True})

@app.route("/api/download/<song_id>")
@login_required
def download(song_id):
    song = songs_collection.find_one({"_id": ObjectId(song_id)}) or playlist_items.find_one({"_id": ObjectId(song_id)})
    return jsonify({"url": song["audio_url"]}) if song else (jsonify({"error": "Not found"}), 404)

# ---------- Karaoke API ----------
@app.route("/api/karaoke/search")
@login_required
def search_karaoke():
    import requests
    query = request.args.get('q', '')
    if not query:
        return jsonify({"error": "No query"}), 400
    
    try:
        url = f"https://itunes.apple.com/search?term={query}+karaoke&media=music&limit=1"
        res = requests.get(url, timeout=5).json()
        if res['resultCount'] > 0:
            track = res['results'][0]
            return jsonify({
                "found": True,
                "audio_url": track.get("previewUrl"),
                "track_name": track.get("trackName"),
                "artist": track.get("artistName"),
                "cover_url": track.get("artworkUrl100")
            })
    except Exception as e:
        print(f"Karaoke fetch error: {e}")
    
    return jsonify({"found": False})

# ---------- Stats ----------
@app.route("/api/stats")
@login_required
def stats():
    total = songs_collection.count_documents({})
    with_audio = songs_collection.count_documents({"audio_url": {"$ne": ""}})

    mood_pipeline = [
        {"$group": {"_id": "$mood", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}}
    ]
    lang_pipeline = [
        {"$group": {"_id": "$language", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}}
    ]

    by_mood = {r["_id"]: r["count"] for r in songs_collection.aggregate(mood_pipeline)}
    by_lang = {r["_id"]: r["count"] for r in songs_collection.aggregate(lang_pipeline)}

    model_files = {
        "mood_model": os.path.exists(MOOD_MODEL_PATH),
        "intent_model": os.path.exists(INTENT_MODEL_PATH)
    }

    return jsonify({
        "total_songs": total,
        "songs_with_audio": with_audio,
        "coverage_pct": round(with_audio / total * 100, 1) if total else 0,
        "by_mood": by_mood,
        "by_language": by_lang,
        "model_files_saved": model_files,
        "mood_training_samples": len(mood_texts),
        "mood_labels_used": list(set(mood_labels))
    })

# ---------- Retrain Route (force fresh train + save) ----------
@app.route("/api/retrain", methods=["POST"])
@login_required
def retrain():
    global mood_recommender_model, intent_model
    mood_recommender_model = train_and_evaluate_mood()
    intent_model = train_and_evaluate_intent(mood_texts)
    with open(MOOD_MODEL_PATH, 'wb') as f:
        pickle.dump(mood_recommender_model, f)
    with open(INTENT_MODEL_PATH, 'wb') as f:
        pickle.dump(intent_model, f)
    return jsonify({"success": True, "message": "Models retrained and saved."})

if __name__ == "__main__":
    app.run(port=5000)