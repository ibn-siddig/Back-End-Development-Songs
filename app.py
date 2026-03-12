from flask import Flask, jsonify, request
from pymongo import MongoClient

app = Flask(__name__)

# 1. الاتصال بقاعدة بيانات MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client['songs_db']
songs_collection = db['songs']

# 2. إضافة بيانات تجريبية إذا كانت القاعدة فارغة
if songs_collection.count_documents({}) == 0:
    sample_songs = [
        {"id": 1, "title": "Song A", "artist": "Artist A", "album": "Album A", "release_year": 2021},
        {"id": 2, "title": "Song B", "artist": "Artist B", "album": "Album B", "release_year": 2022}
    ]
    songs_collection.insert_many(sample_songs)

@app.route("/health")
def health():
    return jsonify({"status": "OK"}), 200

# 3. جلب كل الأغاني (يدعم /song و /songs)
@app.route("/song", methods=['GET'])
@app.route("/songs", methods=['GET'])
def get_songs():
    all_songs = list(songs_collection.find({}, {"_id": 0}))
    return jsonify({"songs": all_songs}), 200

# 4. جلب أغنية محددة بالـ id
@app.route("/song/<int:id>", methods=['GET'])
def get_song(id):
    song = songs_collection.find_one({"id": id}, {"_id": 0})
    if song:
        return jsonify(song), 200
    return jsonify({"message": "song not found"}), 404

# 5. إضافة أغنية جديدة (Task 10)
@app.route("/song", methods=['POST'])
def add_song():
    new_song = request.get_json()
    # التأكد من عدم تكرار الـ ID
    if songs_collection.find_one({"id": new_song['id']}):
        return jsonify({"message": f"Song with id {new_song['id']} already exists"}), 409
    
    songs_collection.insert_one(new_song)
    # استبعاد الـ _id من الرد
    new_song.pop('_id', None)
    return jsonify(new_song), 201

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)