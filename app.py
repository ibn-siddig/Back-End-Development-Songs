from flask import Flask, jsonify, request
from pymongo import MongoClient

app = Flask(__name__)

# 1. الاتصال بقاعدة بيانات MongoDB
# استخدمنا الرابط الذي ذكرته سابقاً
client = MongoClient("mongodb://localhost:27017/")
db = client['songs_db']  # اسم قاعدة البيانات
songs_collection = db['songs']  # اسم المجموعة (Collection)

# 2. إضافة بيانات تجريبية إذا كانت القاعدة فارغة (اختياري)
if songs_collection.count_documents({}) == 0:
    sample_songs = [
        {"id": 1, "song": "Song A", "lyrics": "la la la"},
        {"id": 2, "song": "Song B", "lyrics": "do re mi"}
    ]
    songs_collection.insert_many(sample_songs)

@app.route("/health")
def health():
    return {"status": "OK"}

# 3. جلب كل الأغاني من MongoDB
@app.route("/songs")
def get_songs():
    # نستخدم find() لجلب البيانات ونستبعد حقل _id الخاص بـ MongoDB لتسهيل القراءة
    all_songs = list(songs_collection.find({}, {"_id": 0}))
    return jsonify(all_songs)

# 4. جلب أغنية محددة بالـ id
@app.route("/songs/<int:id>")
def get_song(id):
    song = songs_collection.find_one({"id": id}, {"_id": 0})
    if song:
        return jsonify(song)
    return jsonify({"message": "not found"}), 404

if __name__ == "__main__":
    # تشغيل التطبيق على بورت 5000
    app.run(host="0.0.0.0", port=5000)