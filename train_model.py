import pandas as pd
import numpy as np
import ast
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import pickle
import os

def convert(text):
    L = []
    for i in ast.literal_eval(text):
        L.append(i['name'])
    return L

def fetch_director(text):
    L = []
    for i in ast.literal_eval(text):
        if i['job'] == 'Director':
            L.append(i['name'])
    return L

def collapse(L):
    L1 = []
    for i in L:
        L1.append(i.replace(" ", ""))
    return L1

def main():
    print("Loading datasets...")
    # Load the datasets
    print("Loading movies data...")
    movies = pd.read_csv('data/tmdb_5000_movies.csv')
    print("Loading credits data...")
    credits = pd.read_csv('data/tmdb_5000_credits.csv')
    
    print("Processing data...")
    # Display column names for debugging
    print("\nMovies columns:", movies.columns.tolist())
    print("Credits columns:", credits.columns.tolist())
    
    # Merge datasets
    print("\nMerging datasets...")
    movies = movies.merge(credits, left_on='id', right_on='movie_id')
    
    # Select relevant columns - using the correct column names from the error message
    print("\nSelecting relevant columns...")
    movies = movies[['id', 'title_x', 'overview', 'genres', 'keywords', 'cast', 'crew']]
    # Rename the title column for consistency
    movies.rename(columns={'title_x': 'title'}, inplace=True)
    
    # Handle missing values
    movies.dropna(inplace=True)
    
    # Convert string representations of lists to actual lists
    movies['genres'] = movies['genres'].apply(convert)
    movies['keywords'] = movies['keywords'].apply(convert)
    
    # Process cast (take first 3 actors)
    movies['cast'] = movies['cast'].apply(convert)
    movies['cast'] = movies['cast'].apply(lambda x: x[:3])
    
    # Process crew (get directors)
    movies['crew'] = movies['crew'].apply(fetch_director)
    
    # Remove spaces between words for better matching
    movies['cast'] = movies['cast'].apply(collapse)
    movies['crew'] = movies['crew'].apply(collapse)
    movies['genres'] = movies['genres'].apply(collapse)
    movies['keywords'] = movies['keywords'].apply(collapse)
    
    # Create tags by combining overview, genres, keywords, cast, and crew
    movies['overview'] = movies['overview'].apply(lambda x: x.split())
    movies['tags'] = movies['overview'] + movies['genres'] + movies['keywords'] + movies['cast'] + movies['crew']
    
    # Create a new dataframe with just the movie id, title, and tags
    new_df = movies[['id', 'title', 'tags']].copy()
    new_df['tags'] = new_df['tags'].apply(lambda x: " ".join(x))
    
    print("Creating feature vectors...")
    # Create feature vectors using CountVectorizer
    cv = CountVectorizer(max_features=5000, stop_words='english')
    vectors = cv.fit_transform(new_df['tags']).toarray()
    
    print("Calculating similarity scores...")
    # Calculate cosine similarity
    similarity = cosine_similarity(vectors)
    
    # Create necessary directories
    os.makedirs('model', exist_ok=True)
    
    print("Saving model files...")
    # Save the model files
    pickle.dump(new_df, open('model/movie_list.pkl', 'wb'))
    pickle.dump(similarity, open('model/similarity.pkl', 'wb'))
    
    print("Model training and file generation completed successfully!")

if __name__ == "__main__":
    main()
