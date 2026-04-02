# 🎬 Cinematic Movie Recommender System

A high-performance, visually stunning movie recommender built with **Python**, **Streamlit**, and **TMDB API**. Featuring a modern cinematic dark theme, glassmorphism UI, and blazing-fast performance optimizations.

## ✨ Features
- **Cinematic UI**: Modern dark theme with fluid animations and premium typography.
- **AI-Powered Recommendations**: Uses a similarity matrix to suggest relevant films based on your favorites.
- **Integrated Cinema Mode**: Watch trailers directly within the app without redirects.
- **Blazing Fast**: Optimized with Streamlit caching and parallel API execution for sub-second load times.
- **Responsive Design**: Fully functional on Mobile, Tablet, and Desktop.

## 🛠️ Tech Stack
- **Frontend**: Streamlit, Custom CSS
- **Backend**: Python (Pandas, Concurrent Futures)
- **Data**: Scikit-Learn (Vectorization & Similarity)
- **API**: TMDB API for metadata and posters

## 🚀 Setup & Installation

### Local Development
1. Clone the repository:
   ```bash
   git clone https://github.com/NULLPOINTERCODER/Movies-recommeneded-system.git
   cd Movies-recommeneded-system
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the app:
   ```bash
   streamlit run app.py
   ```

### Deployment Note
For production deployment, **Streamlit Cloud** is highly recommended as it handles the 184MB model file natively. Simply connect this repository to [share.streamlit.io](https://share.streamlit.io).

## 📄 License
MIT License
