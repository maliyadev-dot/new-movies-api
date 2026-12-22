import os
from pymongo import MongoClient
from bson import ObjectId

# 1) Connect using your env variable
client = MongoClient(os.environ["MONGODB_URI"])

# 2) Pick a database and collection
db = client["movies_db"]          # database name (you choose it)
movies = db["movies"]             # collection name (like a table)

# 3) One movie document to insert
movie_doc = {
    "title": "Inception",
    "year": 2010,
    "director": "Christopher Nolan"
}

# 4) Insert one document
result = movies.insert_one(movie_doc)

# 5) Print the generated _id
print("Inserted movie with _id:", result.inserted_id)

# 6) Find the movie we just inserted by title
found_movies = movies.find({"title": "Inception"})

print("Movies with title 'Inception':")
for m in found_movies:
    print(m)

# 7) Update ONE movie by its _id to add a runtime
target_id = ObjectId('6b2aa63c5037901b75d61132')  # <-- paste one of your _id values here

update_result = movies.update_one(
    {"_id": target_id},                 # filter: match this exact document
    {"$set": {"runtime": 148}}         # update: add/change the runtime field
)

print("Matched:", update_result.matched_count, "Modified:", update_result.modified_count)

# 8) Verify the change
updated_movie = movies.find_one({"_id": target_id})
print("After update:", updated_movie)

# 9) Delete that same movie by _id
delete_result = movies.delete_one({"_id": target_id})
print("Deleted count:", delete_result.deleted_count)

# 10) Verify it's gone
check_again = movies.find_one({"_id": target_id})
print("Exists after delete:", check_again)