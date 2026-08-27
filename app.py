import streamlit as st
import pickle
import pandas as pd
import requests
import os

# ---------------- CONFIG ----------------
try:
    TMDB_API_KEY = st.secrets["TMDB_API_KEY"]
except Exception:
    TMDB_API_KEY = os.environ.get("TMDB_API_KEY", "fc52b709d679b250c1a0d17668fc96db")
POSTER_BASE_URL = "https://image.tmdb.org/t/p/w500"
PLACEHOLDER_IMAGE = "https://via.placeholder.com/500x750?text=No+Image"

# ---------------- PAGE SETUP ----------------
st.set_page_config(
    page_title="Movie Recommender",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- CUSTOM CSS ----------------
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;700;800&family=Open+Sans:wght@400;600&display=swap');

    :root {
        --bg-gradient: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #0f172a 100%);
        --accent-color: #3b82f6;
        --accent-glow: rgba(59, 130, 246, 0.5);
        --card-bg: rgba(255, 255, 255, 0.03);
        --card-border: rgba(255, 255, 255, 0.08);
        --text-primary: #f8fafc;
        --text-secondary: #94a3b8;
    }

    /* Global Styles */
    .stApp {
        background: var(--bg-gradient);
        background-attachment: fixed;
        color: var(--text-primary);
        font-family: 'Open Sans', sans-serif;
    }

    h1, h2, h3, .movie-title {
        font-family: 'Montserrat', sans-serif;
    }

    /* Animations */
    @keyframes fadeInUp {
        from { opacity: 0; transform: translateY(30px); }
        to { opacity: 1; transform: translateY(0); }
    }

    @keyframes glow {
        0% { box-shadow: 0 0 5px var(--accent-glow); }
        50% { box-shadow: 0 0 20px var(--accent-glow); }
        100% { box-shadow: 0 0 5px var(--accent-glow); }
    }

    /* Header Styling */
    .header-container {
        position: sticky;
        top: 0;
        z-index: 999;
        background: rgba(15, 23, 42, 0.8);
        backdrop-filter: blur(12px);
        padding: 1.5rem 2rem;
        border-bottom: 1px solid var(--card-border);
        text-align: center;
        margin-bottom: 2rem;
        animation: fadeInDown 0.8s ease-out;
    }

    /* Movie Card Grid */
    .movie-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
        gap: 2rem;
        padding: 1rem;
    }

    /* Movie Card Styling */
    .movie-card {
        background: var(--card-bg);
        backdrop-filter: blur(10px);
        border: 1px solid var(--card-border);
        border-radius: 20px;
        overflow: hidden;
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        height: 100%;
        display: flex;
        flex-direction: column;
        animation: fadeInUp 0.6s ease-out backwards;
    }

    .movie-card:hover {
        transform: translateY(-10px) scale(1.02);
        background: rgba(255, 255, 255, 0.07);
        border-color: var(--accent-color);
        box-shadow: 0 20px 40px rgba(0, 0, 0, 0.4);
    }

    .movie-poster-wrapper {
        position: relative;
        overflow: hidden;
        aspect-ratio: 2/3;
    }

    .movie-poster {
        width: 100%;
        height: 100%;
        object-fit: cover;
        transition: transform 0.6s ease;
    }

    .movie-card:hover .movie-poster {
        transform: scale(1.1);
    }

    .movie-content {
        padding: 1.25rem;
        flex-grow: 1;
        display: flex;
        flex-direction: column;
        gap: 0.75rem;
    }

    .similarity-badge {
        position: absolute;
        top: 1rem;
        right: 1rem;
        background: rgba(59, 130, 246, 0.9);
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 12px;
        font-size: 0.75rem;
        font-weight: 700;
        backdrop-filter: blur(4px);
        z-index: 2;
    }

    .movie-title {
        font-size: 1.25rem;
        font-weight: 800;
        margin: 0;
        color: var(--text-primary);
        line-height: 1.2;
    }

    .movie-meta {
        font-size: 0.85rem;
        color: var(--text-secondary);
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    .rating-star {
        color: #f59e0b;
        font-weight: bold;
    }

    /* Carousel Customization */
    .carousel-container {
        display: flex;
        overflow-x: auto;
        gap: 1.5rem;
        padding: 1rem 0 2rem;
        scrollbar-width: thin;
        scrollbar-color: var(--accent-color) transparent;
    }

    .carousel-item {
        flex: 0 0 240px;
        border-radius: 16px;
        overflow: hidden;
        transition: transform 0.3s ease;
        border: 1px solid var(--card-border);
    }

    .carousel-item:hover {
        transform: scale(1.05);
        border-color: var(--accent-color);
    }

    /* Responsiveness */
    @media (max-width: 768px) {
        .header-container {
            padding: 1rem;
        }
        .header-container h1 {
            font-size: 1.5rem;
        }
        .movie-grid {
            grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
            gap: 1rem;
        }
        .movie-title {
            font-size: 1rem;
        }
    }

    @media (max-width: 480px) {
        .movie-grid {
            grid-template-columns: 1fr;
        }
    }

    /* Streamlit Overrides */
    .stButton>button {
        background: var(--accent-color) !important;
        color: white !important;
        border-radius: 12px !important;
        border: none !important;
        transition: all 0.3s ease !important;
        font-weight: 600 !important;
    }

    .stButton>button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 5px 15px var(--accent-glow) !important;
    }

    /* Glassmorphic Sidebar */
    [data-testid="stSidebar"] {
        background: rgba(15, 23, 42, 0.95) !important;
        border-right: 1px solid var(--card-border) !important;
    }
</style>
""", unsafe_allow_html=True)

import concurrent.futures

# ---------------- FETCH MOVIE DETAILS ----------------
@st.cache_data(show_spinner=False)
def fetch_movie_details(movie_id):
    """
    Fetches detailed information about a movie from TMDB API.
    """
    url = f"https://api.themoviedb.org/3/movie/{movie_id}"
    params = {
        "api_key": TMDB_API_KEY,
        "language": "en-US",
        "append_to_response": "credits,videos,images",
        "include_image_language": "en,null"
    }

    try:
        response = requests.get(url, params=params, timeout=5)
        response.raise_for_status()
        data = response.json()

        # Poster
        poster = (
            POSTER_BASE_URL + data["poster_path"]
            if data.get("poster_path")
            else PLACEHOLDER_IMAGE
        )
        
        # Genres
        genres = [g["name"] for g in data.get("genres", [])]
        genres_str = ", ".join(genres[:3]) if genres else "Unknown Genre"
        
        # Runtime
        runtime_min = data.get("runtime", 0)
        runtime = f"{runtime_min // 60}h {runtime_min % 60}m" if runtime_min else "N/A"
        
        # Trailer
        videos = data.get("videos", {}).get("results", [])
        trailer_url = None
        for v in videos:
            if v["site"] == "YouTube" and v["type"] == "Trailer":
                trailer_url = f"https://www.youtube.com/watch?v={v['key']}"
                break
                
        # Cast (Top 5)
        cast = []
        for c in data.get("credits", {}).get("cast", [])[:5]:
            cast.append(c["name"])
            
        # Director
        director = "Unknown"
        for c in data.get("credits", {}).get("crew", []):
            if c["job"] == "Director":
                director = c["name"]
                break

        # Images
        images = []
        if "images" in data and "backdrops" in data["images"]:
            # Sort by importance (vote_average, then vote_count) descending
            sorted_backdrops = sorted(
                data["images"]["backdrops"],
                key=lambda x: (x.get("vote_average", 0), x.get("vote_count", 0)),
                reverse=True
            )
            
            for img in sorted_backdrops[:20]: # Fetch top 20
                if img.get("file_path"):
                    images.append(f"https://image.tmdb.org/t/p/w780{img['file_path']}")
            
            print(f"DEBUG: Fetched {len(images)} images for movie {movie_id}")

        return {
            "id": movie_id, # Added ID
            "poster": poster,
            "title": data.get("title"),
            "overview": data.get("overview", "No description available."),
            "rating": round(data.get("vote_average", 0), 1),
            "release": data.get("release_date", "Unknown"),
            "genres": genres, # List
            "genres_str": genres_str, # String
            "runtime": runtime,
            "trailer": trailer_url,
            "tagline": data.get("tagline", ""),
            "cast": cast,
            "director": director,
            "status": data.get("status", "Unknown"),
            "images": images
        }

    except Exception as e:
        return {
            "id": None,
            "poster": PLACEHOLDER_IMAGE,
            "title": "Error",
            "overview": "Details unavailable.",
            "rating": "N/A",
            "release": "N/A",
            "genres": [],
            "genres_str": "",
            "runtime": "",
            "trailer": None,
            "tagline": "",
            "cast": [],
            "director": "",
            "status": "",
            "images": []
        }

# ---------------- NAVIGATION STATE ----------------
if "page" not in st.session_state:
    st.session_state["page"] = "home"
if "selected_movie_details" not in st.session_state:
    st.session_state["selected_movie_details"] = None
if "show_trailer" not in st.session_state:
    st.session_state["show_trailer"] = False

# Handle Query Params for Navigation
if "movie_id" in st.query_params:
    try:
        qry_movie_id = st.query_params["movie_id"] 
        
        # Check if we are already viewing this movie to avoid resetting state on reruns (like "Show More")
        current_details = st.session_state.get("selected_movie_details")
        if current_details and str(current_details["id"]) == str(qry_movie_id):
            # Already on the correct page, do nothing to preserve state (like num_similar_movies)
            pass
        else:
            # New movie or first load
            movie_data = fetch_movie_details(qry_movie_id)
            if movie_data and movie_data["id"]:
                st.session_state["selected_movie_details"] = movie_data
                st.session_state["page"] = "details"
                st.session_state["num_similar_movies"] = 3 # Reset count
                st.session_state["show_trailer"] = False # Reset trailer

    except Exception as e:
        st.error(f"Error loading movie from URL: {e}")

def go_to_details(movie):
    st.session_state["selected_movie_details"] = movie
    st.session_state["page"] = "details"
    st.session_state["num_similar_movies"] = 3 # Reset count
    st.session_state["show_trailer"] = False # Reset trailer
    st.rerun()

def go_to_details_by_id(movie_id):
    # This might not be used if we use <a> links, but good utility
    pass

def go_to_home():
    st.session_state["page"] = "home"
    st.query_params.clear() # Clear URL params when going home
    st.rerun()

# ---------------- RECOMMEND FUNCTION ----------------
def recommend(movie_name, num_recommendations):
    try:
        movie_index = movies[movies["title"] == movie_name].index[0]
        distances = similarity[movie_index]
        
        movies_list = sorted(
            list(enumerate(distances)),
            reverse=True,
            key=lambda x: x[1]
        )[1:num_recommendations + 1]

        recommendations = []
        
        # Parallel fetch movie details
        def get_movie_data(movie_tuple):
            idx, sim_score = movie_tuple
            movie_row = movies.iloc[idx]
            details = fetch_movie_details(movie_row.movie_id)
            return {
                "title": movie_row.title,
                "similarity": round(sim_score * 100),
                "id": movie_row.movie_id,
                **details
            }

        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            recommendations = list(executor.map(get_movie_data, movies_list))
            
        return recommendations
    except Exception as e:
        st.error(f"Error recommending movies: {e}")
        return []

# ---------------- LOAD DATA ----------------
@st.cache_resource
def load_data():
    """Loads and caches the movie data and similarity matrix."""
    try:
        movie_dict = pickle.load(open("movie_dict.pkl", "rb"))
        movies_df = pd.DataFrame(movie_dict)
        similarity_matrix = pickle.load(open("similarity.pkl", "rb"))
        return movies_df, similarity_matrix
    except FileNotFoundError:
        st.error("Error: 'movie_dict.pkl' or 'similarity.pkl' not found. Please ensure data files are present.")
        st.stop()

# Load the data using the cached function
movies, similarity = load_data()

# ---------------- RENDER FUNCTIONS ----------------

# ---------------- RENDER FUNCTIONS ----------------

def render_header():
    """Renders the sticky header."""
    st.markdown("""
    <div class="header-container">
        <h1 style="margin: 0; font-size: 2.5rem; font-weight: 800; letter-spacing: -1px;">🎬 MOVIE RECOMMENDER</h1>
        <p style="margin: 0.5rem 0 0; font-size: 1.1rem; color: var(--text-secondary); font-weight: 400;">
            Discover your next favorite movie with <span style="color: var(--accent-color); font-weight: 600;">AI Precision</span> ✨
        </p>
    </div>
    """, unsafe_allow_html=True)

def render_sidebar():
    """Renders the sidebar search controls."""
    st.sidebar.markdown("""
    <div style="padding: 1rem 0; border-bottom: 1px solid var(--card-border); margin-bottom: 2rem;">
        <h2 style="margin:0; font-size: 1.25rem;">🔍 Search Options</h2>
    </div>
    """, unsafe_allow_html=True)

    selected_movie_name = st.sidebar.selectbox(
        "Select a movie you like:",
        movies["title"].values,
        index=0
    )

    num_recommendations = st.sidebar.slider(
        "Number of recommendations:",
        min_value=3,
        max_value=12,
        value=6, # Default to 6 for better grid (3x2)
        step=1
    )

    if st.sidebar.button("Recommend Movies", type="primary", use_container_width=True):
        with st.spinner("Analyzing cinematic patterns..."):
            # Store in session state
            st.session_state["recommendations"] = recommend(selected_movie_name, num_recommendations)
            st.session_state["selected_movie"] = selected_movie_name

    st.sidebar.markdown("<br><br>", unsafe_allow_html=True)
    if st.sidebar.button("Clear Cache", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

def render_home():
    render_header()
    render_sidebar()

    # Display Results if they exist in session state
    if "recommendations" in st.session_state and st.session_state["recommendations"]:
        rec_movies = st.session_state["recommendations"]
        source_movie = st.session_state.get("selected_movie", "Selected Movie")
        
        st.markdown(f"""
            <h2 style="margin-bottom: 1.5rem; font-size: 1.8rem;">
                Because you liked <span style="color: var(--accent-color);">"{source_movie}"</span>
            </h2>
        """, unsafe_allow_html=True)
        
        # Start the Grid
        grid_html = '<div class="movie-grid">'
        
        import html
        for movie in rec_movies:
            # Escape strings to prevent HTML breakage or XSS
            title = html.escape(movie['title'])
            genres = html.escape(movie['genres_str'])
            
            # Movie Card HTML structure (ensure no leading 4-space indentation to avoid markdown code blocks)
            grid_html += f'<a href="?movie_id={movie["id"]}" target="_self" class="movie-card-link" style="text-decoration:none;">'
            grid_html += '<div class="movie-card">'
            grid_html += f'<div class="movie-poster-wrapper"><div class="similarity-badge">{movie["similarity"]}% Match</div>'
            grid_html += f'<img src="{movie["poster"]}" class="movie-poster"></div>'
            grid_html += '<div class="movie-content">'
            grid_html += f'<h3 class="movie-title" title="{title}">{title}</h3>'
            grid_html += f'<div class="movie-meta"><span>📅 {movie["release"][:4]}</span><span>⭐ <span class="rating-star">{movie["rating"]}</span></span><span>⏱ {movie['runtime']}</span></div>'
            grid_html += f'<div class="movie-genres" style="font-size: 0.8rem; color: var(--text-secondary);">{genres}</div>'
            grid_html += '</div></div></a>'
        
        # End the Grid
        grid_html += '</div>'
        
        st.markdown(grid_html, unsafe_allow_html=True)
        st.write("") # Spacer

    elif "recommendations" in st.session_state and not st.session_state["recommendations"]:
        st.info("No recommendations found. Try another movie!")
    else:
        # Initial State / Welcome
        st.markdown("""
        <div style="text-align: center; padding: 4rem 2rem; background: var(--card-bg); border-radius: 24px; border: 1px dashed var(--card-border);">
            <div style="font-size: 4rem; margin-bottom: 1rem;">🍿</div>
            <h2 style="margin-bottom: 0.5rem;">Welcome to Movie Recommender!</h2>
            <p style="color: var(--text-secondary); font-size: 1.1rem;">
                Pick a movie from the sidebar to get personalized suggestions.
            </p>
        </div>
        """, unsafe_allow_html=True)

def render_details():
    render_header()
    render_sidebar()
    
    movie = st.session_state["selected_movie_details"]
    
    if not movie:
        go_to_home()
        return

    # Back button with custom styling
    if st.button("← Back to Recommendations"):
        go_to_home()

    # Cinematic Header with backdrop if available
    # Note: TMDB API sometimes provides backdrops in 'images'
    backdrop = movie['images'][0] if movie.get('images') else movie['poster']

    st.markdown(f"""
        <div style="position: relative; border-radius: 30px; overflow: hidden; margin-top: 1rem; animation: fadeInUp 0.8s ease-out;">
            <img src="{backdrop}" style="width: 100%; height: 400px; object-fit: cover; opacity: 0.3; filter: blur(5px);">
            <div style="position: absolute; top: 0; left: 0; width: 100%; height: 100%; background: linear-gradient(to top, #0f172a, transparent); display: flex; align-items: flex-end; padding: 3rem;">
                <div style="display: flex; gap: 2rem; align-items: flex-end; flex-wrap: wrap;">
                    <img src="{movie['poster']}" style="width: 200px; border-radius: 15px; box-shadow: 0 10px 30px rgba(0,0,0,0.5); border: 2px solid var(--card-border);">
                    <div>
                        <h1 style="font-size: 3rem; margin: 0; line-height: 1;">{movie['title']}</h1>
                        <p style="font-size: 1.2rem; color: var(--accent-color); font-weight: 600; margin: 0.5rem 0;">{movie['tagline']}</p>
                        <div class="movie-meta" style="font-size: 1rem; color: var(--text-primary);">
                            <span>⭐ <span class="rating-star">{movie['rating']}</span></span>
                            <span style="color: var(--text-secondary);">|</span>
                            <span>📅 {movie['release']}</span>
                            <span style="color: var(--text-secondary);">|</span>
                            <span>⏱ {movie['runtime']}</span>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown("### 📖 Overview")
        st.write(movie['overview'])
        
        st.markdown("### 🎭 Top Cast")
        if movie['cast']:
            cast_html = '<div style="display: flex; flex-wrap: wrap; gap: 1rem; margin-top: 0.5rem;">'
            for actor in movie['cast']:
                cast_html += f'<span style="background: var(--card-bg); padding: 0.5rem 1rem; border-radius: 100px; border: 1px solid var(--card-border); font-size: 0.9rem;">{actor}</span>'
            cast_html += '</div>'
            st.markdown(cast_html, unsafe_allow_html=True)
        else:
            st.write("No cast information available.")

    with col2:
        st.markdown("### 🔍 Metadata")
        st.markdown(f"**Genre:** {', '.join(movie['genres'])}")
        st.markdown(f"**Status:** {movie['status']}")
        st.markdown(f"**Director:** {movie['director']}")
        
        if movie['trailer']:
            if st.button("▶ Watch Trailer" if not st.session_state["show_trailer"] else "✖ Close Trailer", use_container_width=True, type="primary"):
                st.session_state["show_trailer"] = not st.session_state["show_trailer"]
                st.rerun()

    # Cinema Area (Integrated Trailer)
    if st.session_state.get("show_trailer") and movie.get('trailer'):
        st.markdown("""
            <div style="background: rgba(0,0,0,0.5); padding: 20px; border-radius: 20px; border: 1px solid var(--accent-color); margin-top: 2rem; animation: fadeInUp 0.5s ease-out;">
                <h3 style="margin-top:0; color: var(--accent-color);">🎬 Cinema Mode</h3>
            </div>
        """, unsafe_allow_html=True)
        st.video(movie['trailer'])
        st.write("") # Spacer

    if movie.get('images'):
        st.divider()
        st.subheader("🖼️ Gallery")
        
        carousel_html = '<div class="carousel-container">'
        for img in movie['images']:
            carousel_html += f'<div class="carousel-item"><img src="{img}" style="width: 100%; height: 100%; object-fit: cover;"></div>'
        carousel_html += '</div>'
        
        st.markdown(carousel_html, unsafe_allow_html=True)

    st.divider()
    st.subheader("✨ More like this")
    
    # Initialize session state for recommendation count if not present
    if "num_similar_movies" not in st.session_state:
        st.session_state["num_similar_movies"] = 3
    
    with st.spinner("Analyzing similar titles..."):
        try:
            current_count = st.session_state["num_similar_movies"]
            similar_movies = recommend(movie['title'], current_count)
            
            if similar_movies:
                # Use the same Grid layout for consistency
                import html
                sim_grid_html = '<div class="movie-grid">'
                for sim_movie in similar_movies:
                    # Escape strings
                    sim_title = html.escape(sim_movie['title'])
                    sim_genres = html.escape(sim_movie['genres_str'])

                    sim_grid_html += f'<a href="?movie_id={sim_movie["id"]}" target="_self" class="movie-card-link" style="text-decoration:none;">'
                    sim_grid_html += '<div class="movie-card">'
                    sim_grid_html += f'<div class="movie-poster-wrapper"><div class="similarity-badge">{sim_movie["similarity"]}% Match</div>'
                    sim_grid_html += f'<img src="{sim_movie["poster"]}" class="movie-poster"></div>'
                    sim_grid_html += '<div class="movie-content">'
                    sim_grid_html += f'<h3 class="movie-title" title="{sim_title}">{sim_title}</h3>'
                    sim_grid_html += f'<div class="movie-meta"><span>📅 {sim_movie["release"][:4]}</span><span>⭐ <span class="rating-star">{sim_movie["rating"]}</span></span><span>⏱ {sim_movie["runtime"]}</span></div>'
                    sim_grid_html += f'<div class="movie-genres" style="font-size: 0.8rem; color: var(--text-secondary);">{sim_genres}</div>'
                    sim_grid_html += '</div></div></a>'
                sim_grid_html += '</div>'
                st.markdown(sim_grid_html, unsafe_allow_html=True)
                
                if len(similar_movies) >= current_count and len(similar_movies) < 12:
                     if st.button("Load More Suggestions", use_container_width=True):
                         st.session_state["num_similar_movies"] += 3
                         st.rerun()
            else:
                st.info("No similar movies found.")
        except Exception as e:
            st.error(f"Could not load recommendations: {e}")

# ---------------- MAIN APP LOOP ----------------
if st.session_state["page"] == "home":
    render_home()
elif st.session_state["page"] == "details":
    render_details()
