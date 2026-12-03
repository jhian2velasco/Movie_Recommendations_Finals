
from flask import Flask, render_template, request
import pandas as pd
import os
import ast
import math

from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# Create Flask application
app = Flask(__name__)


# Load movie dataset
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Your uploaded dataset is named movies_metadata.csv
DATA_PATH = os.path.join(BASE_DIR, "dataset", "movies_metadata.csv")


# Read the dataset
if not os.path.exists(DATA_PATH):
    raise FileNotFoundError(
        "Dataset not found! Please put movies_metadata.csv "
        "inside the dataset folder."
    )

movie_data = pd.read_csv(
    DATA_PATH,
    encoding="utf-8",
    low_memory=False
)

# Clean column names
movie_data.columns = movie_data.columns.str.strip().str.lower()

print("Dataset loaded successfully!")
print("Total movies:", len(movie_data))


# Check required columns
if "title" not in movie_data.columns:
    raise ValueError("Title column is missing!")

if "genres" not in movie_data.columns:
    if "genre" in movie_data.columns:
        movie_data.rename(
            columns={"genre": "genres"}, inplace=True
        )
    else:
        raise ValueError("Genres column is missing!")


# Clean movie titles
movie_data = movie_data.dropna(subset=["title"]).copy()

movie_data["title"] = movie_data["title"].astype(str).str.strip()


# Convert genre information into readable text
def get_genres(genre_data):

    try:
        if isinstance(genre_data, list):
            data = genre_data
        else:
            data = ast.literal_eval(str(genre_data))

        if isinstance(data, list):
            return " ".join(
                item["name"]
                for item in data
                if isinstance(item, dict) and item.get("name")
            )

    except (ValueError, SyntaxError, TypeError):
        return ""

    return ""


movie_data["genre"] = movie_data["genres"].apply(get_genres)

# Clean movie poster paths
movie_data["poster_path"] = (
    movie_data["poster_path"]
    .fillna("")
    .astype(str)
    .str.strip()
)

# Remove invalid poster values
movie_data.loc[
    movie_data["poster_path"].str.lower().isin(["nan", "none", "null"]),
    "poster_path"
] = ""

# Clean movie IDs
movie_data["id"] = pd.to_numeric(
    movie_data["id"], errors="coerce"
)

movie_data = movie_data.dropna(subset=["id"]).copy()

movie_data["id"] = movie_data["id"].astype(int)

movie_data = movie_data.drop_duplicates(
    subset=["id"]
).reset_index(drop=True)


print("Movie information prepared successfully!")

# Build full poster URLs (TMDB image address + poster_path)
POSTER_BASE_URL = "https://image.tmdb.org/t/p/w500"

def build_poster_url(path):
    if pd.isna(path):
        return ""

    path = str(path).strip()

    if not path or path.lower() in ["nan", "none", "null"]:
        return ""

    if not path.startswith("/"):
        return ""

    return f"{POSTER_BASE_URL}{path}"

movie_data["poster_url"] = movie_data["poster_path"].apply(build_poster_url)

# Make numeric columns real numbers (popularity is stored as text in this dataset)
for col in ["vote_average", "vote_count", "popularity"]:
    movie_data[col] = pd.to_numeric(movie_data[col], errors="coerce").fillna(0)

movie_data["year"] = movie_data["release_date"].fillna("").astype(str).str[:4]

# Create recommendation system
vectorizer = CountVectorizer()

try:
    genre_matrix = vectorizer.fit_transform(
        movie_data["genre"]
    )

    print("Recommendation system is ready!")

except ValueError:
    genre_matrix = None
    print("No usable genre information found.")


# Movie recommendation function
def recommend_movies(movie_id):

    if genre_matrix is None:
        return []

    # Find the selected movie
    movie_index = movie_data[
        movie_data["id"] == movie_id
    ].index

    if len(movie_index) == 0:
        return []

    movie_index = movie_index[0]

    # Calculate similarity only for the selected movie
    scores = cosine_similarity(
        genre_matrix[movie_index],
        genre_matrix
    ).flatten()

    # Sort movies by similarity
    similar_indices = scores.argsort()[::-1]

    recommendations = []

    for index in similar_indices:

        # Do not recommend the same movie
        if index == movie_index:
            continue

        recommendations.append(
            movie_data.iloc[index].to_dict()
        )

        # Get only the top 5 movies
        if len(recommendations) == 5:
            break

    return recommendations


# Home page
@app.route("/")
def index():
    popular = movie_data.sort_values("popularity", ascending=False).head(10)

    # require enough votes, otherwise obscure movies with one 10/10 vote win
    top_rated = (
        movie_data[movie_data["vote_count"] >= 500]
        .sort_values("vote_average", ascending=False)
        .head(10)
    )

    return render_template(
        "index.html",
        popular_movies=popular.to_dict(orient="records"),
        top_rated_movies=top_rated.to_dict(orient="records"),
    )


# Movies page
MOVIES_PER_PAGE = 60

@app.route("/movies")
def movies():

    search = request.args.get("search", "").strip().lower()
    page = request.args.get("page", 1, type=int)

    # Most popular first
    filtered = movie_data.sort_values("popularity", ascending=False)

    # Search by movie title or genre
    if search:
        mask = (
            filtered["title"].str.lower().str.contains(search, regex=False)
            | filtered["genre"].str.lower().str.contains(search, regex=False)
        )
        filtered = filtered[mask]

    # Work out the pages
    total_movies = len(filtered)
    total_pages = max(1, math.ceil(total_movies / MOVIES_PER_PAGE))

    # Keep the page number between 1 and the last page
    page = max(1, min(page, total_pages))

    start = (page - 1) * MOVIES_PER_PAGE
    movie_list = filtered.iloc[start:start + MOVIES_PER_PAGE].to_dict(orient="records")

    return render_template(
        "movies.html",
        movies=movie_list,
        search=search,
        page=page,
        total_pages=total_pages,
        total_movies=total_movies,
    )


# Movie details page
@app.route("/details/<int:movie_id>")
def details(movie_id):

    selected_movie = movie_data[
        movie_data["id"] == movie_id
    ]

    if selected_movie.empty:
        return "Movie not found!", 404

    movie_info = selected_movie.iloc[0].to_dict()

    # Get similar movies
    recommendations = recommend_movies(movie_id)

    return render_template(
        "details.html",
        movie=movie_info,
        recommendations=recommendations
    )


# Run the application
if __name__ == "__main__":

    app.run(debug=True)