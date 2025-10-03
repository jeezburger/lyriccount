from flask import Flask, render_template, request
import requests
from bs4 import BeautifulSoup
import re

app = Flask(__name__)

GENIUS_API_TOKEN = "w9Fn9dPoqdmlW6Ofub1HuvoVGAbBcoMQayq_U1g1-3OTSep4RbQUSD3ncoEA2cDJ"  # Replace with your token


def search_song(song_title, artist, top_n=5):
    """Search Genius API and return top results"""
    search_url = "https://api.genius.com/search"
    headers = {"Authorization": f"Bearer {GENIUS_API_TOKEN}"}
    params = {"q": f"{song_title} {artist}"}

    response = requests.get(search_url, headers=headers, params=params)
    response.raise_for_status()
    hits = response.json()["response"]["hits"]

    results = []
    for hit in hits[:top_n]:
        song_info = hit["result"]
        results.append(
            {
                "title": song_info["title"],
                "artist": song_info["primary_artist"]["name"],
                "url": song_info["url"],
            }
        )
    return results


def get_song_lyrics(url):
    """Scrape lyrics from Genius page"""
    page = requests.get(url)
    soup = BeautifulSoup(page.text, "html.parser")
    containers = soup.find_all("div", class_=lambda c: c and "Lyrics__Container" in c)
    if not containers:
        return None
    lyrics = " ".join(div.get_text(" ", strip=True) for div in containers)
    lyrics = re.sub(r"[-\n]", " ", lyrics)
    lyrics = re.sub(r"\s+", " ", lyrics)
    return lyrics


def count_word(lyrics, word):
    lyrics_clean = re.sub(r"[^\w\s]", "", lyrics)
    words = lyrics_clean.lower().split()
    return sum(1 for w in words if w == word.lower())


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        song = request.form.get("song")
        artist = request.form.get("artist")
        word = request.form.get("word").lower()

        try:
            results = search_song(song, artist)
        except requests.exceptions.HTTPError as e:
            return f"API Error: {e}"

        return render_template("results.html", results=results, word=word)

    return render_template("index.html")


@app.route("/count", methods=["POST"])
def count():
    song_url = request.form.get("song_url")
    word = request.form.get("word").lower()

    lyrics = get_song_lyrics(song_url)
    if lyrics:
        count = count_word(lyrics, word)
    else:
        count = None

    return render_template("count.html", count=count, word=word)


if __name__ == "__main__":
    app.run(debug=True)
