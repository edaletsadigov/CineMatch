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

print(f'Movie TF-IDF shape:{movie_tfidf.shape}')
print(f'Vocabulary size:{len(tfidf.vocabulary_)}')
print(f'Matrix type:{type(movie_tfidf).__name__}')