import pickle
import streamlit as st
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import requests

# Set page config and hide sidebar
st.set_page_config(page_title="Movie Recommender", layout="wide")

# Hide the sidebar
st.markdown("""
    <style>
        section[data-testid="stSidebar"] {
            display: none !important;
        }
        .stApp {
            margin-left: 0 !important;
        }
    </style>
""", unsafe_allow_html=True)

def get_movie_poster(movie_title):
    try:
        # Try to get poster from OMDB API
        api_key = "d9bc550a"
        url = f"http://www.omdbapi.com/?t={movie_title}&apikey={api_key}&plot=short"
        response = requests.get(url)
        data = response.json()
        
        # If we got a poster URL, download and return the image
        if 'Poster' in data and data['Poster'] != 'N/A':
            poster_url = data['Poster']
            img_data = requests.get(poster_url, stream=True).raw
            return Image.open(img_data)
            
    except Exception as e:
        print(f"Error fetching poster from OMDB: {e}")
    
    # Fallback to local generation if API fails
    try:
        width, height = 200, 300
        # Generate a color based on the movie title
        color_seed = sum(ord(c) for c in movie_title)
        r = (color_seed * 17) % 200 + 55
        g = (color_seed * 31) % 200 + 55
        b = (color_seed * 7) % 200 + 55
        
        # Create the image
        img = Image.new('RGB', (width, height), color=(r, g, b))
        d = ImageDraw.Draw(img)
        
        # Add a subtle border
        border_color = (min(255, r + 50), min(255, g + 50), min(255, b + 50))
        d.rectangle([0, 0, width-1, height-1], outline=border_color, width=3)
        
        # Generate initials from title
        words = movie_title.split()[:3]  # Take up to first 3 words
        initials = ''.join([word[0].upper() for word in words if word])
        
        # Use a larger font size
        try:
            font = ImageFont.truetype("arial.ttf", 48)
        except:
            font = ImageFont.load_default()
            font.size = 48
        
        # Calculate text position (center of image)
        text_bbox = d.textbbox((0, 0), initials, font=font)
        text_width = text_bbox[2] - text_bbox[0]
        text_height = text_bbox[3] - text_bbox[1]
        x = (width - text_width) // 2
        y = (height - text_height) // 2
        
        # Draw text with shadow for better visibility
        shadow_color = (r//2, g//2, b//2)
        d.text((x+2, y+2), initials, font=font, fill=shadow_color)
        d.text((x, y), initials, font=font, fill=(255, 255, 255))
        
        return img
        
    except Exception as e:
        # Final fallback if everything fails
        img = Image.new('RGB', (200, 300), color=(100, 100, 100))
        d = ImageDraw.Draw(img)
        d.text((20, 140),  font=ImageFont.load_default(), fill=(255, 255, 255))
        return img

def recommend(movie):
    try:
        index = movies[movies['title'] == movie].index[0]
        distances = sorted(list(enumerate(similarity[index])), reverse=True, key=lambda x: x[1])
        recommended_movies = []
        
        for i in distances[1:6]:  # Get top 5 similar movies
            movie_title = movies.iloc[i[0]]['title']
            recommended_movies.append(movie_title)
            
        return recommended_movies
    except Exception as e:
        print(f"Error in recommendation: {e}")
        # Return some default recommendations if there's an error
        return movies.sample(5)['title'].tolist()

# App title and description
st.title('Movie Recommender System')
st.markdown("""
    <style>
    .main { background-color: #0e1117; }
    h1 { color: #ff4b4b; text-align: center; }
    .stButton>button { 
        background-color: #ff4b4b; 
        color: white; 
        font-weight: bold;
        border: none;
        border-radius: 5px;
        padding: 0.5rem 1rem;
        margin: 1rem 0;
    }
    .stButton>button:hover {
        background-color: #ff6b6b;
        color: white;
    }
    .movie-card {
        background: #1e2130;
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem;
        text-align: center;
        transition: transform 0.2s;
    }
    .movie-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 10px 20px rgba(0,0,0,0.2);
    }
    </style>
""", unsafe_allow_html=True)

# Load the data

# Load the data
with st.spinner('Loading movie data...'):
    try:
        movies = pickle.load(open('model/movie_list.pkl','rb'))
        similarity = pickle.load(open('model/similarity.pkl','rb'))
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        st.stop()

# Movie selection
st.subheader("Find Similar Movies")
movie_list = movies['title'].values
selected_movie = st.selectbox(
    "Choose a movie you like:",
    movie_list,
    index=0,
    help="Select a movie to get recommendations"
)

if st.button('Get Recommendations'):
    with st.spinner('Finding similar movies...'):
        recommended_movies = recommend(selected_movie)
        
        # Create columns for the recommendations
        st.subheader(f"Movies similar to: {selected_movie}")
        cols = st.columns(5)  # 5 columns for 5 recommendations
        
        for i, movie in enumerate(recommended_movies):
            with cols[i % 5]:  # Ensure we don't go out of bounds
                # Create and display the poster
                poster = get_movie_poster(movie)
                st.image(poster, use_container_width=True)
                st.markdown(f"**{movie}**")
