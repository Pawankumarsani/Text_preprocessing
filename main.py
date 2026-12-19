import os
import re
import string
import pandas as pd
import requests
from nltk.corpus import stopwords
from textblob import TextBlob
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv())
API_KEY = os.getenv("TMDB_API_KEY")

PAGE = input("Page 1 to 500:")
if not PAGE.isdigit() or not (1 <= int(PAGE) <= 500):
    raise ValueError("Enter a valid whole number from 1 to 500")

EXCLUDE = string.punctuation
STOPWORDS=stopwords.words('english')

Genre_URL = "https://api.themoviedb.org/3/genre/movie/list"
Movie_URL = "https://api.themoviedb.org/3/movie/top_rated"
movie_endpoint = f"{Movie_URL}?api_key={API_KEY}&language=en-US&page={PAGE}"
genre_endpoint = f"{Genre_URL}?api_key={API_KEY}&language=en-US"

genre_data = requests.get(genre_endpoint).json()
genres_map = {g["id"]: g["name"] for g in genre_data["genres"]}
movie_data = requests.get(movie_endpoint).json()
print (f"Page: {movie_data["page"]}")

#    for movie in movie_data["results"]:
#        genre_names = [genres_map.get(gid) for gid in movie["genre_ids"]]
#        print("Genres:", ", ".join(genre_names))
#        print (f"\nTitle: {movie["title"]}")
#        print (f"Overview: {movie["overview"]}")
#        print (f"Genre_ids: {movie["genre_ids"]}")
#        print (f"Poster_Path: {movie["poster_path"]}\n")

df1 = pd.DataFrame(movie_data)
df2 = pd.DataFrame(genre_data)
print (f"Data Frame: \n{df1} \n{df2}\n ")

movies_df = pd.json_normalize(df1["results"])
genre_df = pd.json_normalize(df2["genres"])

genre_map = dict(zip(genre_df["id"], genre_df["name"]))

movies_df["genre_names"] = movies_df["genre_ids"].apply(
    lambda ids: [genre_map.get(i) for i in ids] if isinstance(ids, list) else []
)

print(movies_df[["title", "genre_names"]].head())

movies_df["overview"] = movies_df["overview"].fillna("")
movies_df["title"] = movies_df["title"].fillna("")

genre_df["id"] = genre_df["id"].fillna("")
genre_df["name"] = genre_df["name"].fillna("")

def remove_html_tags(text):
    pattern = re.compile('<.*?>')
    return pattern.sub(r"", text)

def remove_url(text):
    pattern = re.compile(r"https?://\S+|www\.\S+")
    return pattern.sub(r"", text)

def remove_punc(text):
    return text.translate(str.maketrans("", "", EXCLUDE))

def text_correct(text):
    text_file = TextBlob(text)
    text_file.correct().string
    return text_file

def remove_stopwords(text):
    new_text=[]
    
    for word in text.split():
        if word in STOPWORDS:
            new_text.append('')
        else:
            new_text.append(word)
    x=new_text[:]
    new_text.clear()
    return " ".join(x)

for col in ["title", "overview"]:
    movies_df[f"clean_{col}"] = (
        movies_df[col]
        .str.lower()
        .apply(remove_html_tags)
        .apply(remove_url)
        .apply(remove_punc)
        .apply(text_correct)
        .apply(remove_stopwords)
    )
if "name" in genre_df.columns:
    genre_df["clean_name"] = (
        genre_df["name"]
        .fillna("")
        .str.lower()
        .apply(remove_punc)
    )
    
