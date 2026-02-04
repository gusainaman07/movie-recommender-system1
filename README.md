# Movie Recommender System

A content-based movie recommendation system that suggests similar movies based on the content of the movie you select. The system uses natural language processing and machine learning to find similarities between movies.

## Features

- **Content-Based Filtering**: Recommends movies based on similarity to the selected movie
- **Real Movie Posters**: Fetches movie posters from OMDB API
- **Responsive Design**: Works on both desktop and mobile devices
- **Fast & Efficient**: Quick recommendations using pre-computed similarity scores

## Tech Stack

- **Python 3.8+**
- **Streamlit** - For the web interface
- **Pillow (PIL Fork)** - For image processing
- **Pandas** - For data manipulation
- **NumPy** - For numerical operations
- **scikit-learn** - For machine learning and similarity calculations
- **Requests** - For making HTTP requests to the OMDB API

## Dataset

The system uses the TMDB 5000 Movie Dataset, which contains:
- 5000+ movies with details like title, overview, genres, cast, and crew
- Movie metadata including budget, revenue, release dates, etc.
- Credit information for cast and crew

## API Integration

The system uses the OMDB API to fetch movie posters. 

**API Key**: `d9bc550a` (included for demonstration purposes)

**API Endpoint**: `http://www.omdbapi.com/`

