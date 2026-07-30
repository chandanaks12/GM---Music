from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

prs = Presentation()
prs.slide_width = Inches(13.33)
prs.slide_height = Inches(7.5)

# Colors
BG = RGBColor(0x0D, 0x0B, 0x1A)
SURFACE = RGBColor(0x1A, 0x16, 0x2E)
ACCENT = RGBColor(0xA8, 0x78, 0xF0)
ACCENT2 = RGBColor(0xF0, 0xC8, 0x78)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
MUTED = RGBColor(0xAA, 0xAA, 0xBB)
GREEN = RGBColor(0x4E, 0xC9, 0xB0)
RED = RGBColor(0xE0, 0x60, 0x60)

def set_slide_bg(slide, color=BG):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color

def add_text(slide, left, top, width, height, text, size=18, color=WHITE, bold=False, align=PP_ALIGN.LEFT, font_name='Calibri'):
    txBox = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = font_name
    p.alignment = align
    return txBox

def add_bullet_list(slide, left, top, width, height, items, size=16, color=WHITE):
    txBox = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = item
        p.font.size = Pt(size)
        p.font.color.rgb = color
        p.font.name = 'Calibri'
        p.space_after = Pt(6)

def add_accent_bar(slide, left, top, width=0.08, height=1.5):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    shape.fill.solid()
    shape.fill.fore_color.rgb = ACCENT
    shape.line.fill.background()

def add_table(slide, left, top, width, height, rows, cols, data, header=True):
    table_shape = slide.shapes.add_table(rows, cols, Inches(left), Inches(top), Inches(width), Inches(height))
    table = table_shape.table
    for r in range(rows):
        for c in range(cols):
            cell = table.cell(r, c)
            cell.text = data[r][c]
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(13)
                p.font.name = 'Calibri'
                if r == 0 and header:
                    p.font.bold = True
                    p.font.color.rgb = BG
                else:
                    p.font.color.rgb = WHITE
            if r == 0 and header:
                cell.fill.solid()
                cell.fill.fore_color.rgb = ACCENT
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = SURFACE

# ===================== SLIDE 1: TITLE =====================
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)
add_text(slide, 1, 0.8, 11, 1, '🎵 GM Music', size=48, color=ACCENT, bold=True, align=PP_ALIGN.CENTER)
add_text(slide, 1, 1.8, 11, 0.8, 'AI-Powered Regional Music Streaming Platform', size=28, color=ACCENT2, align=PP_ALIGN.CENTER)
add_text(slide, 1, 3.0, 11, 0.5, 'PBL Phase-2 Review', size=22, color=WHITE, bold=True, align=PP_ALIGN.CENTER)

info_lines = [
    'Team Members: (Add Names & USNs)',
    'Guide / Mentor: (Add Guide Name)',
    'Department: Computer Science & Engineering',
    'College: (Add College Name)',
    'Date: June 2026'
]
add_bullet_list(slide, 3.5, 3.8, 6, 3, info_lines, size=16, color=MUTED)

# ===================== SLIDE 2: PROBLEM DEFINITION =====================
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)
add_text(slide, 0.8, 0.4, 11, 0.7, '2. Problem Definition', size=36, color=ACCENT, bold=True)
add_accent_bar(slide, 0.8, 1.2, height=0.06, width=3)

add_text(slide, 0.8, 1.5, 5.5, 0.5, 'The Problem', size=22, color=ACCENT2, bold=True)
add_bullet_list(slide, 0.8, 2.1, 5.5, 2, [
    '• Existing platforms poorly serve regional Indian languages',
    '• Songs mislabeled — Hindi/English tracks appear under Kannada',
    '• No mood-aware AI recommendations',
    '• No offline access for low-bandwidth users'
], size=15, color=WHITE)

add_text(slide, 7, 1.5, 5.5, 0.5, 'Real-World Relevance', size=22, color=ACCENT2, bold=True)
add_bullet_list(slide, 7, 2.1, 5.5, 2, [
    '• India has 22+ scheduled languages, millions of speakers',
    '• Users want music matching their emotional state',
    '• Offline access is critical in rural regions',
    '• Personalized AI assistants are the future of music discovery'
], size=15, color=WHITE)

add_text(slide, 0.8, 4.5, 11, 0.5, 'Key Challenges', size=22, color=ACCENT2, bold=True)
add_bullet_list(slide, 0.8, 5.1, 11, 2, [
    '• Accurate language + mood classification    • Scalable persistent storage    • Engaging multi-panel UI    • Real-time AI engine'
], size=15, color=MUTED)

# ===================== SLIDE 3: OBJECTIVES =====================
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)
add_text(slide, 0.8, 0.4, 11, 0.7, '3. Objectives — Phase 2', size=36, color=ACCENT, bold=True)
add_accent_bar(slide, 0.8, 1.2, height=0.06, width=3)

add_bullet_list(slide, 0.8, 1.6, 5.5, 5, [
    '✅ Integrate MongoDB-backed Downloads library',
    '✅ Build Karaoke Studio with live iTunes fetch',
    '✅ Multi-tab UI: Dashboard, Browse, Chat, Playlist,',
    '     Downloads, Karaoke Studio',
    '✅ Fix language segregation (artist-based seeding)',
    '✅ Dynamic background + glassmorphic dark theme',
    '✅ REST API layer for frontend-backend separation'
], size=16, color=WHITE)

add_text(slide, 7, 1.6, 5.5, 0.5, 'New API Endpoints', size=22, color=ACCENT2, bold=True)
add_bullet_list(slide, 7, 2.2, 5.5, 4, [
    '🔹 GET  /api/downloads — Fetch user offline songs',
    '🔹 POST /api/downloads/add — Save song to MongoDB',
    '🔹 DEL  /api/downloads/remove/<id>',
    '🔹 GET  /api/karaoke/search?q=... — iTunes karaoke',
    '🔹 GET  /api/songs — Paginated browsing',
    '🔹 POST /api/chat — Arena AI mood detection'
], size=14, color=MUTED)

# ===================== SLIDE 4: RECAP OF PHASE 1 =====================
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)
add_text(slide, 0.8, 0.4, 11, 0.7, '4. Recap of Phase 1', size=36, color=ACCENT, bold=True)
add_accent_bar(slide, 0.8, 1.2, height=0.06, width=3)

add_text(slide, 0.8, 1.5, 5.5, 0.5, 'Phase 1 Completed', size=22, color=ACCENT2, bold=True)
add_bullet_list(slide, 0.8, 2.1, 5.5, 3.5, [
    '✅ Flask web app with user authentication',
    '✅ MongoDB seeded with 700+ songs',
    '✅ Logistic Regression mood classifier',
    '✅ Arena AI chatbot for mood queries',
    '✅ HTML5 audio playback + Now Playing bar',
    '✅ Basic dark glassmorphic UI'
], size=15, color=WHITE)

add_text(slide, 7, 1.5, 5.5, 0.5, 'Feedback → Improvements', size=22, color=ACCENT2, bold=True)
add_bullet_list(slide, 7, 2.1, 5.5, 4, [
    '❌ Languages mixed up → ✅ Artist-based seeding',
    '❌ No offline library → ✅ MongoDB downloads',
    '❌ Plain UI → ✅ Background photos + animations',
    '❌ Chat on all tabs → ✅ Pinned to Arena AI tab',
    '❌ No karaoke → ✅ Karaoke Studio + iTunes API'
], size=15, color=WHITE)

# ===================== SLIDE 5: SYSTEM DESIGN =====================
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)
add_text(slide, 0.8, 0.4, 11, 0.7, '5. System Design', size=36, color=ACCENT, bold=True)
add_accent_bar(slide, 0.8, 1.2, height=0.06, width=3)

add_text(slide, 0.8, 1.5, 5.5, 0.5, 'Architecture', size=22, color=ACCENT2, bold=True)
arch_lines = [
    '[Browser] → [Flask App (app.py)]',
    '    ├─ /login, /signup → Auth Routes',
    '    ├─ /api/chat → Arena AI (LogReg)',
    '    ├─ /api/songs → Browse & Filter',
    '    ├─ /api/downloads → MongoDB Library',
    '    ├─ /api/karaoke/search → iTunes API',
    '    └─ /api/stats → Analytics',
    '',
    '[MongoDB: gm_music_db]',
    '    songs | users | playlists | downloads'
]
add_bullet_list(slide, 0.8, 2.1, 5.5, 4, arch_lines, size=13, color=WHITE)

add_text(slide, 7, 1.5, 5.5, 0.5, 'Database Schema', size=22, color=ACCENT2, bold=True)
data = [
    ['Collection', 'Key Fields'],
    ['songs', 'song, artist, mood, language, audio_url, cover_url'],
    ['users', 'username, password_hash'],
    ['playlists', 'user_id, name, songs[]'],
    ['downloads', 'user_id, song, artist, audio_url, added_at']
]
add_table(slide, 7, 2.2, 5.5, 2.5, 5, 2, data)

# ===================== SLIDE 6: IMPLEMENTATION =====================
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)
add_text(slide, 0.8, 0.4, 11, 0.7, '6. Implementation Details', size=36, color=ACCENT, bold=True)
add_accent_bar(slide, 0.8, 1.2, height=0.06, width=3)

add_text(slide, 0.8, 1.5, 5.5, 0.5, 'Tech Stack', size=22, color=ACCENT2, bold=True)
tech_data = [
    ['Layer', 'Technology'],
    ['Backend', 'Python 3, Flask, Flask-Login'],
    ['Database', 'MongoDB, PyMongo'],
    ['ML Engine', 'Scikit-learn (Logistic Regression)'],
    ['Frontend', 'HTML5, CSS3, Vanilla JavaScript'],
    ['APIs', 'iTunes Search API, Unsplash CDN'],
    ['Fonts/Icons', 'Google Fonts (Outfit), Font Awesome 6']
]
add_table(slide, 0.8, 2.1, 5.5, 3, 7, 2, tech_data)

add_text(slide, 7, 1.5, 5.5, 0.5, 'Modules Developed', size=22, color=ACCENT2, bold=True)
add_bullet_list(slide, 7, 2.1, 5.5, 4, [
    '1. Authentication (Login/Signup)',
    '2. Arena AI Chat (Mood + Intent NLP)',
    '3. Browse (Paginated, Filtered)',
    '4. Playlist (Create, Rename, Clear)',
    '5. Downloads (MongoDB-backed)',
    '6. Karaoke Studio (iTunes API)',
    '7. Now Playing Bar (Shared Audio Engine)'
], size=15, color=WHITE)

# ===================== SLIDE 7: CHALLENGES =====================
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)
add_text(slide, 0.8, 0.4, 11, 0.7, '7. Challenges & Solutions', size=36, color=ACCENT, bold=True)
add_accent_bar(slide, 0.8, 1.2, height=0.06, width=3)

ch_data = [
    ['#', 'Challenge', 'Solution'],
    ['1', 'iTunes returned wrong-language songs', 'Artist-name-based queries per language'],
    ['2', 'Downloads lost on refresh', 'Migrated to MongoDB downloads collection'],
    ['3', 'Flask crashing on Windows', 'Disabled debug mode; added auto-reload config'],
    ['4', 'Background images flickering', 'Single HD photo + CSS camera pan animation'],
    ['5', 'Tabs not switching properly', 'Fixed showTab() to include all tab IDs'],
    ['6', 'Chat input on all pages', 'Moved input inside Chat tab with position:sticky'],
    ['7', 'Layout shifting to right', 'Fixed broken div nesting in index.html']
]
add_table(slide, 0.8, 1.5, 11.5, 4.5, 8, 3, ch_data)

# ===================== SLIDE 8: FUTURE WORK =====================
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)
add_text(slide, 0.8, 0.4, 11, 0.7, '8. Future Work / Next Phase', size=36, color=ACCENT, bold=True)
add_accent_bar(slide, 0.8, 1.2, height=0.06, width=3)

add_text(slide, 0.8, 1.5, 5.5, 0.5, 'Remaining Modules', size=22, color=ACCENT2, bold=True)
add_bullet_list(slide, 0.8, 2.1, 5.5, 3.5, [
    '🔲 YouTube IFrame API for music videos',
    '🔲 Synchronized karaoke lyrics (Musixmatch)',
    '🔲 Artist bio auto-fetch (Last.fm API)',
    '🔲 Cross-device download sync',
    '🔲 Mobile-responsive layout'
], size=16, color=WHITE)

add_text(slide, 7, 1.5, 5.5, 0.5, 'Enhancements Planned', size=22, color=ACCENT2, bold=True)
add_bullet_list(slide, 7, 2.1, 5.5, 3.5, [
    '🚀 8 moods (add Romantic, Party, Workout...)',
    '🚀 User profile with listening history',
    '🚀 Social: share playlists with friends',
    '🚀 Cloud deployment (Render / AWS EC2)',
    '🚀 Unit + load testing at 5000+ songs'
], size=16, color=WHITE)

# ===================== SLIDE 9: LEARNING OUTCOMES =====================
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)
add_text(slide, 0.8, 0.4, 11, 0.7, '9. Learning Outcomes', size=36, color=ACCENT, bold=True)
add_accent_bar(slide, 0.8, 1.2, height=0.06, width=3)

add_text(slide, 0.8, 1.5, 5.5, 0.5, 'Technical Skills', size=22, color=ACCENT2, bold=True)
add_bullet_list(slide, 0.8, 2.1, 5.5, 4, [
    '• Full-stack Flask + MongoDB development',
    '• Logistic Regression ML model for NLP',
    '• REST API consumption (iTunes, Unsplash)',
    '• Advanced CSS: Glassmorphism, animations',
    '• JavaScript: async/await, DOM, audio engine',
    '• MongoDB schema-less CRUD operations'
], size=15, color=WHITE)

add_text(slide, 7, 1.5, 5.5, 0.5, 'Teamwork & New Concepts', size=22, color=ACCENT2, bold=True)
add_bullet_list(slide, 7, 2.1, 5.5, 4, [
    '• Agile iterative development (Phase 1 → 2)',
    '• Full-stack debugging (HTML→JS→Python→DB)',
    '• CSS mix-blend-mode for transparency',
    '• Flask after_request hooks for cache control',
    '• MongoDB ObjectId serialization in Flask',
    '• LogReg vs Naive Bayes for text classification'
], size=15, color=WHITE)

# ===================== SLIDE 10: CONCLUSION =====================
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)
add_text(slide, 0.8, 0.4, 11, 0.7, '10. Conclusion', size=36, color=ACCENT, bold=True)
add_accent_bar(slide, 0.8, 1.2, height=0.06, width=3)

add_text(slide, 0.8, 1.5, 11, 0.8, 'GM Music evolved from a basic chatbot into a full-featured regional music streaming platform.', size=20, color=WHITE)

status_data = [
    ['Feature', 'Status', 'Completion'],
    ['Authentication', '✅ Done', '100%'],
    ['AI Recommendation', '✅ Done', '100%'],
    ['Music Playback', '✅ Done', '100%'],
    ['Language Segregation', '✅ Done', '100%'],
    ['Downloads (MongoDB)', '✅ Done', '100%'],
    ['Karaoke Studio', '🔄 In Progress', '70%'],
    ['Artist Bio', '🔄 In Progress', '40%'],
    ['Mobile Responsive', '❌ Planned', '0%']
]
add_table(slide, 0.8, 2.5, 8, 4, 9, 3, status_data)
add_text(slide, 9.5, 3.5, 3, 1.5, '~85%', size=64, color=GREEN, bold=True, align=PP_ALIGN.CENTER)
add_text(slide, 9.5, 5, 3, 0.5, 'Overall Complete', size=20, color=MUTED, align=PP_ALIGN.CENTER)

# ===================== SLIDE 11: REFERENCES =====================
slide = prs.slides.add_slide(prs.slide_layouts[6])
set_slide_bg(slide)
add_text(slide, 0.8, 0.4, 11, 0.7, '11. References & Acknowledgement', size=36, color=ACCENT, bold=True)
add_accent_bar(slide, 0.8, 1.2, height=0.06, width=3)

add_text(slide, 0.8, 1.5, 5.5, 0.5, 'APIs & Libraries', size=22, color=ACCENT2, bold=True)
add_bullet_list(slide, 0.8, 2.1, 5.5, 4, [
    '• iTunes Search API — developer.apple.com',
    '• Flask — flask.palletsprojects.com',
    '• PyMongo — pymongo.readthedocs.io',
    '• Scikit-learn — scikit-learn.org',
    '• Font Awesome — fontawesome.com',
    '• Kaggle Spotify 30k Dataset'
], size=14, color=WHITE)

add_text(slide, 7, 1.5, 5.5, 0.5, 'Acknowledgement', size=22, color=ACCENT2, bold=True)
add_bullet_list(slide, 7, 2.1, 5.5, 3, [
    'We sincerely thank our project guide',
    '(Add Guide Name) for their continuous',
    'guidance and support throughout',
    'the PBL Phase 2 project.',
    '',
    'Reference Book:',
    'Intro to ML with Python — Muller & Guido'
], size=15, color=MUTED)

add_text(slide, 2, 6.5, 9, 0.5, '🎵 GM Music | PBL Phase 2 | June 2026 | Thank You!', size=24, color=ACCENT, bold=True, align=PP_ALIGN.CENTER)

# Save
output_path = r'd:\python bro\GM_Music_PBL_Phase2.pptx'
prs.save(output_path)
print(f"PPT saved to: {output_path}")
