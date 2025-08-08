from youtube_transcript_api import YouTubeTranscriptApi
from newspaper import Article
from transformers import pipeline
import re
import torch
# Load summarization pipeline
summarizer = pipeline("summarization", model="facebook/bart-large-cnn")

def get_youtube_transcript(video_id):
    try:
        transcript = YouTubeTranscriptApi.get_transcript(video_id)
        full_text = " ".join([entry['text'] for entry in transcript])
        return full_text
    except Exception as e:
        return f"Error: {e}"

def summarize_text(text, max_chunk_len=1024):
    chunks = [text[i:i + max_chunk_len] for i in range(0, len(text), max_chunk_len)]
    summary = ""
    for chunk in chunks:
        summarized = summarizer(chunk, max_length=150, min_length=40, do_sample=False)[0]['summary_text']
        summary += summarized + " "
    return summary.strip()

def get_article_text(url):
    try:
        article = Article(url)
        article.download()
        article.parse()
        return article.text
    except Exception as e:
        return f"Error: {e}"

def is_youtube_url(url):
    return "youtube.com" in url or "youtu.be" in url

def extract_youtube_id(url):
    match = re.search(r"(?:v=|youtu\.be/)([a-zA-Z0-9_-]{11})", url)
    return match.group(1) if match else None

# --- MAIN USAGE ---
if __name__ == "__main__":  # <- FIXED THIS LINE
    url = input("Enter YouTube or article URL: ").strip()

    if is_youtube_url(url):
        video_id = extract_youtube_id(url)
        if not video_id:
            print("❌ Could not extract YouTube video ID.")
        else:
            print("\n📽 Fetching YouTube transcript...")
            text = get_youtube_transcript(video_id)
    else:
        print("\n📰 Fetching article content...")
        text = get_article_text(url)

    if text and "Error:" not in text:
        print("\n🧠 Summarizing...")
        summary = summarize_text(text)
        print("\n📝 Summary:\n")
        print(summary)
    else:
        print(text)