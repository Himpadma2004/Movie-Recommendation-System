import pickle
import streamlit as st
import requests
import os

st.set_page_config(page_title="🎬 Movie Recommender", page_icon="🎥", layout="wide")
st.title("🎥 Movie Recommender System")
st.markdown("Select a movie and get 5 similar movie recommendations instantly with posters and info!")

OMDB_API_KEY = "b207cec6"  

def fetch_movie_info(movie_name):
    """Fetch movie info from OMDb API"""
    try:
        url = f"http://www.omdbapi.com/?t={movie_name}&apikey={OMDB_API_KEY}"
        response = requests.get(url).json()
        if response.get("Response") == "True":
            return {
                "Title": response.get("Title"),
                "Year": response.get("Year"),
                "Genre": response.get("Genre"),
                "Actors": response.get("Actors"),
                "Poster": response.get("Poster") if response.get("Poster") != "N/A" else "https://via.placeholder.com/500x750.png?text=No+Image"
            }
        else:
            return {
                "Title": movie_name,
                "Year": "-",
                "Genre": "-",
                "Actors": "-",
                "Poster": "https://via.placeholder.com/500x750.png?text=No+Image"
            }
    except:
        return {
            "Title": movie_name,
            "Year": "-",
            "Genre": "-",
            "Actors": "-",
            "Poster": "https://via.placeholder.com/500x750.png?text=Error"
        }

MOVIE_FILE = "movie_list.pkl"
SIM_FILE = "similarity.pkl"

if os.path.exists(MOVIE_FILE) and os.path.exists(SIM_FILE):
    movies = pickle.load(open(MOVIE_FILE, "rb"))
    similarity = pickle.load(open(SIM_FILE, "rb"))
else:
    st.error("❌ Required files not found. Make sure 'movie_list.pkl' and 'similarity.pkl' exist.")
    st.stop()

def recommend(movie_name):
    if movie_name not in movies["title"].values:
        st.error("⚠️ Movie not found in dataset!")
        return []
    
    idx = movies[movies["title"] == movie_name].index[0]
    sim_scores = list(enumerate(similarity[idx]))
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
    
    recommended_movies = []
    for i in sim_scores[1:6]:  # top 5 similar movies
        movie_title = movies.iloc[i[0]]['title']
        movie_info = fetch_movie_info(movie_title)
        recommended_movies.append(movie_info)
    
    return recommended_movies

movie_list = movies["title"].values
selected_movie = st.selectbox("🎬 Type or select a movie:", movie_list)

if st.button("🔍 Show Recommendations"):
    recommended = recommend(selected_movie)
    
    if recommended:
        cols = st.columns(5)
        for i, col in enumerate(cols):
            with col:
                st.image(recommended[i]['Poster'], use_container_width=True)  # updated parameter
                st.markdown(f"**{recommended[i]['Title']}**")
                st.text(f"Year: {recommended[i]['Year']}")
                st.text(f"Genre: {recommended[i]['Genre']}")
                st.text(f"Actors: {recommended[i]['Actors']}")
    else:
        st.warning("⚠️ No recommendations found. Try another movie.")
