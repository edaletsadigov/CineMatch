import polars as pl
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from db import get_engine
engine = get_engine()

with engine.connect() as connection:
    movies = pl.read_database(
        "SELECT tmdb_id, title, search_text FROM gold.movie_features",
        connection
    )

    tv_shows = pl.read_database(
        "SELECT tmdb_id, name, search_text FROM gold.tv_show_features",
        connection
    )

engine.dispose()

print("Movies:", movies.shape)
print("TV Shows:", tv_shows.shape)



# Remove rows with empty search text
movies  = movies.filter(
    pl.col('search_text').is_not_null()
    & (pl.col('search_text').str.strip_chars() != "")
)

# Initialize TF-IDF vectorizer

tfidf = TfidfVectorizer(
    stop_words='english',
    max_features= 100000,
    ngram_range=(1,2),
    min_df=2,
    dtype=np.float32
)

# Creat TF-IDF matrix

movie_tfidf = tfidf.fit_transform(movies['search_text'].to_list())

# For similar movies
def get_similar_movies(movie_id, top_n=10):
    movie_indices = movies.with_row_index('index').filter(pl.col('tmdb_id') == movie_id)['index']

    if movie_indices.is_empty():
        return pl.DataFrame()

    movie_index = movie_indices[0]

    similarity_scores = cosine_similarity(movie_tfidf[movie_index],movie_tfidf).flatten()

    similar_indices = similarity_scores.argsort()[::-1]

    similar_indices = [
        index for index in similar_indices
        if index != movie_index][:top_n]

    recomendations = movies[similar_indices].with_columns(
        pl.Series('similarity_score',similarity_scores[similar_indices])
    )

    return recomendations

# Testing

test_movie_id = movies["tmdb_id"][0]

test_movie = movies.filter(
    pl.col("tmdb_id") == test_movie_id
).select("tmdb_id", "title")

print("Selected movie:")
print(test_movie)

recommendations = get_similar_movies(
    movie_id=test_movie_id,
    top_n=10
)

print("Recommendations:")
print(recommendations.select(
    "tmdb_id",
    "title",
    "similarity_score"
))













print(f'Movie TF-IDF shape:{movie_tfidf.shape}')
print(f'Vocabulary size:{len(tfidf.vocabulary_)}')
print(f'Matrix type:{type(movie_tfidf).__name__}')



