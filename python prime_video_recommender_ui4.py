"""
prime_video_recommender_bollywood_genres_pro_plus.py
🎬 Enhanced Bollywood Prime Video Style Recommender (Pro+)
✨ New Feature:
 - For each recommended movie → User chooses:
   ▫️ Watch Trailer (YouTube)
   ▫️ Watch Movie → Then choose Free / Paid
"""

import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
from io import BytesIO
import requests
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import webbrowser

# =====================================================
# 🎞️ Bollywood Movie Dataset
# =====================================================
CSV_DATA = """movie_id,title,year,genres,description,poster
1,3 Idiots,2009,Comedy|Drama,"Three engineering students learn life lessons beyond textbooks and grades.","https://m.media-amazon.com/images/M/MV5BMTQwMzAyOTQ1MF5BMl5BanBnXkFtZTcwNzYxNjc3NA@@._V1_.jpg"
2,Chak De India,2007,Sports|Drama,"A disgraced hockey player coaches India's women's team to glory.","https://m.media-amazon.com/images/M/MV5BMTI1NjY1MzA5OV5BMl5BanBnXkFtZTcwNjA1OTM0MQ@@._V1_.jpg"
3,Zindagi Na Milegi Dobara,2011,Adventure|Drama|Romance,"Three friends rediscover friendship and love on a road trip across Spain.","https://m.media-amazon.com/images/M/MV5BMjA5MzE3MzYxOF5BMl5BanBnXkFtZTcwNjUxNzM2MDI@._V1_.jpg"
4,Queen,2014,Comedy|Drama,"A young woman goes on her honeymoon alone and discovers independence.","https://m.media-amazon.com/images/M/MV5BMTQ3NDE1NTQyN15BMl5BanBnXkFtZTcwMzQyNTYxMw@@._V1_.jpg"
5,Dangal,2016,Sports|Biography,"A father trains his daughters to become world-class wrestlers.","https://m.media-amazon.com/images/M/MV5BZjdkOTU3MDAtNDJlZS00NDA1LWExZTUtYzAyZGYzZmRkNjM3XkEyXkFqcGc@._V1_.jpg"
6,War,2019,Action|Thriller,"A rogue agent and his mentor face off in an explosive spy showdown.","https://m.media-amazon.com/images/M/MV5BMjI4OTYyNjk1OF5BMl5BanBnXkFtZTgwNzY0NjEwMjE@._V1_.jpg"
7,URI: The Surgical Strike,2019,Action|War,"An elite soldier leads a covert mission after a deadly attack on India.","https://m.media-amazon.com/images/M/MV5BMjI0NjA2NTM0N15BMl5BanBnXkFtZTgwNTc3OTM0MQ@@._V1_.jpg"
8,Pathaan,2023,Action|Thriller,"An exiled RAW agent returns to defend India against a deadly threat.","https://m.media-amazon.com/images/M/MV5BMjE0NDY3NzMyNl5BMl5BanBnXkFtZTgwNzE4NDg0NjM@._V1_.jpg"
9,Kabir Singh,2019,Romance|Drama,"A passionate but self-destructive surgeon spirals after heartbreak.","https://m.media-amazon.com/images/M/MV5BNzkwNjY4NTktMzZlYi00ZjczLWI2NTUtYzAwOTQ5NmVkMTdmXkEyXkFqcGc@._V1_.jpg"
10,Barfi!,2012,Romance|Comedy|Drama,"A mute and deaf man teaches the world about love and life.","https://m.media-amazon.com/images/M/MV5BN2EyZjM3NjktZmE2My00ZjQyLTljYjEtYzA3ZjRiNzY2N2FlXkEyXkFqcGc@._V1_.jpg"
"""

movies_df = pd.read_csv(BytesIO(CSV_DATA.encode()))
movies_df["genres"] = movies_df["genres"].fillna("")
movies_df["description"] = movies_df["description"].fillna("")

# =====================================================
# 🧠 Simple Content-Based Recommender
# =====================================================
class Recommender:
    def __init__(self, df):
        self.movies = df
        self.tfidf = TfidfVectorizer(stop_words="english")
        self.matrix = self.tfidf.fit_transform(df["genres"] + " " + df["description"])
        self.sim = cosine_similarity(self.matrix, self.matrix)

    def get_similar_movies(self, title, top_n=3):
        idx = self.movies[self.movies["title"] == title].index[0]
        scores = list(enumerate(self.sim[idx]))
        scores = sorted(scores, key=lambda x: x[1], reverse=True)[1:top_n+1]
        return [self.movies.iloc[i]["title"] for i, _ in scores]

# =====================================================
# 🎨 Tkinter GUI (Enhanced Prime Video Style)
# =====================================================
class PrimeVideoApp(tk.Tk):
    def __init__(self, recommender):
        super().__init__()
        self.title("🎬 Bollywood Prime Video Recommender")
        self.geometry("1150x780")
        self.config(bg="#0b0c10")
        self.rec = recommender
        self.images = []

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Vertical.TScrollbar", background="#45a29e", troughcolor="#1f2833")

        # Scrollable canvas
        main_frame = tk.Frame(self, bg="#0b0c10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        canvas = tk.Canvas(main_frame, bg="#0b0c10", highlightthickness=0)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollbar.pack(side=tk.RIGHT, fill="y")

        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

        self.content = tk.Frame(canvas, bg="#0b0c10")
        canvas.create_window((0, 0), window=self.content, anchor="nw")

        self.create_genre_rows()

    # -------------------------------------------------
    def create_genre_rows(self):
        genres = ["Action", "Comedy", "Drama", "Romance", "Thriller"]
        for g in genres:
            section = self.movies_by_genre(g)
            if not section.empty:
                self.create_row(g, section)

    def movies_by_genre(self, genre):
        return self.rec.movies[self.rec.movies["genres"].str.contains(genre, case=False, na=False)]

    def create_row(self, genre, df):
        label = tk.Label(self.content, text=f"🎬 {genre} Movies", font=("Helvetica", 20, "bold"),
                         fg="#66fcf1", bg="#0b0c10")
        label.pack(anchor="w", padx=20, pady=(30, 10))

        row = tk.Frame(self.content, bg="#0b0c10")
        row.pack(fill="x", padx=30)

        for _, movie in df.head(4).iterrows():
            frame = tk.Frame(row, bg="#1f2833", padx=10, pady=10, highlightbackground="#45a29e", highlightthickness=1)
            frame.pack(side="left", padx=15)

            # Load poster
            try:
                img_data = requests.get(movie["poster"], timeout=5).content
                img = Image.open(BytesIO(img_data))
            except Exception:
                img = Image.new("RGB", (120, 180), color="gray")
            img = img.resize((120, 180))
            poster = ImageTk.PhotoImage(img)
            self.images.append(poster)

            lbl = tk.Label(frame, image=poster, bg="#1f2833")
            lbl.pack()
            lbl.bind("<Enter>", lambda e, l=lbl: l.config(bg="#45a29e"))
            lbl.bind("<Leave>", lambda e, l=lbl: l.config(bg="#1f2833"))

            tk.Label(frame, text=movie["title"], wraplength=120, bg="#1f2833", fg="white",
                     font=("Poppins", 10, "bold")).pack(pady=5)

            tk.Button(frame, text="🎥 View Details", bg="#45a29e", fg="black",
                      font=("Arial", 9, "bold"),
                      command=lambda t=movie["title"]: self.show_recommendations(t)).pack(pady=3)

    # -------------------------------------------------
    def show_recommendations(self, title):
        recs = self.rec.get_similar_movies(title)
        win = tk.Toplevel(self)
        win.title(f"🎥 {title} - Recommendations")
        win.geometry("500x450")
        win.config(bg="#0b0c10")

        tk.Label(win, text=f"Because you watched: {title}", bg="#1f2833", fg="#66fcf1",
                 font=("Arial", 13, "bold")).pack(fill="x", pady=10)

        # Recommended Movies Section
        tk.Label(win, text="🎯 You may also like:", bg="#0b0c10", fg="#66fcf1",
                 font=("Arial", 12, "bold")).pack(pady=(15, 5))

        for r in recs:
            frame = tk.Frame(win, bg="#1f2833", pady=5)
            frame.pack(fill="x", padx=20, pady=5)

            tk.Label(frame, text=f"• {r}", fg="#45a29e", bg="#1f2833", font=("Poppins", 12)).pack(side="left")

            tk.Button(frame, text="🎬 Watch", bg="#45a29e", fg="black",
                      command=lambda name=r: self.ask_watch_option(name)).pack(side="right", padx=4)
            tk.Button(frame, text="▶️ Trailer", bg="#66fcf1", fg="black",
                      command=lambda name=r: self.open_trailer(name)).pack(side="right", padx=4)

    # -------------------------------------------------
    def ask_watch_option(self, movie_name):
        # Ask if user wants free or paid
        win = tk.Toplevel(self)
        win.title(f"🍿 Watch {movie_name}")
        win.geometry("350x200")
        win.config(bg="#0b0c10")

        tk.Label(win, text=f"Where would you like to watch '{movie_name}'?", bg="#0b0c10",
                 fg="#66fcf1", font=("Arial", 12, "bold")).pack(pady=20)

        tk.Button(win, text="💰 Paid (Netflix)", bg="#e50914", fg="white",
                  font=("Arial", 10, "bold"),
                  command=lambda: self.open_link("https://www.netflix.com/in")).pack(pady=5)

        tk.Button(win, text="💰 Paid (Prime Video)", bg="#00a8e1", fg="white",
                  font=("Arial", 10, "bold"),
                  command=lambda: self.open_link("https://www.primevideo.com")).pack(pady=5)

        tk.Button(win, text="🎬 Free (NetMirror)", bg="#45a29e", fg="black",
                  font=("Arial", 10, "bold"),
                  command=lambda: self.open_link("https://netmirror.in")).pack(pady=5)

    def open_trailer(self, name):
        q = name.replace(" ", "+") + "+official+trailer"
        webbrowser.open(f"https://www.youtube.com/results?search_query={q}")

    def open_link(self, url):
        webbrowser.open(url)

# =====================================================
# 🚀 Run App
# =====================================================
if __name__ == "__main__":
    app = PrimeVideoApp(Recommender(movies_df))
    app.mainloop()
