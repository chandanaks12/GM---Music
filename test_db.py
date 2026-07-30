from pymongo import MongoClient
db = MongoClient('mongodb://localhost:27017/')['gm_music_db']
songs = db['songs']

print(f"=== TOTAL SONGS: {songs.count_documents({})}")
print()

print("=== SONGS BY LANGUAGE ===")
for lang in sorted(songs.distinct('language')):
    count = songs.count_documents({"language": lang})
    print(f"  {lang}: {count} songs")

print()
print("=== SAMPLE KANNADA SONGS ===")
for s in songs.find({"language": "kannada"}).limit(10):
    print(f"  {s['song']} -- {s['artist']}")

print()
print("=== SAMPLE TELUGU SONGS ===")
for s in songs.find({"language": "telugu"}).limit(5):
    print(f"  {s['song']} -- {s['artist']}")

print()
print("=== SAMPLE TAMIL SONGS ===")
for s in songs.find({"language": "tamil"}).limit(5):
    print(f"  {s['song']} -- {s['artist']}")

print()
print("=== SAMPLE HINDI SONGS ===")
for s in songs.find({"language": "hindi"}).limit(5):
    print(f"  {s['song']} -- {s['artist']}")

print()
print("=== MOODS DISTRIBUTION ===")
for mood in sorted(songs.distinct('mood')):
    count = songs.count_documents({"mood": mood})
    print(f"  {mood}: {count} songs")
