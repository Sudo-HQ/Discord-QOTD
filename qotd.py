import os
import time
from datetime import datetime
from urllib.parse import urlencode
from zoneinfo import ZoneInfo

import requests

today = datetime.now(ZoneInfo("Europe/Zurich")).date()
date_text = today.strftime("%B %d, %Y")

# fetch a random english trivia question
api_response = requests.get(
    "https://the-trivia-api.com/v2/questions",
    params={"limit": 1},
    timeout=20,
)
api_response.raise_for_status()

questions = api_response.json()
if not questions:
    raise RuntimeError("The Trivia API returned no questions.")

item = questions[0]
question = item["question"]["text"]
category = item.get("category", "Trivia").replace("_", " ").title()

info_markdown = (
    f"# Question of the Day\n\n"
    f"- **Category:** {category}\n"
    f"- **Question source:** The Trivia API\n"
    f"- **Quote source:** ZenQuotes\n"
    f"- **Maintainer:** dc: @sudoamro gh: @sudo-amro\n"
    f"- **Date:** {date_text}\n"
)

markdown_url = (
    "https://kitware.github.io/markdown-viewer/?"
    + urlencode({"md": info_markdown})
)

# fetch a random english quote (zenquotes, no api key)
quote_response = requests.get("https://zenquotes.io/api/random", timeout=20)
quote_response.raise_for_status()

def fetch_quote():
    # zenquotes rate limits by ip, so retry it, then fall back to dummyjson
    for wait in (0, 3, 8):
        time.sleep(wait)
        response = requests.get("https://zenquotes.io/api/random", timeout=20)
        if response.status_code == 429:
            continue
        quotes = response.json() if response.ok else []
        if quotes:
            quote = quotes[0]
            return quote["q"].strip(), quote.get("a") or "Unknown", "ZenQuotes"
        break

    fallback = requests.get("https://dummyjson.com/quotes/random", timeout=20).json()
    return fallback["quote"].strip(), fallback.get("author") or "Unknown", "DummyJSON"


quote_text, quote_author, quote_source = fetch_quote()

info_markdown = (
    f"# Question of the Day\n\n"
    f"- **Category:** {category}\n"
    f"- **Question source:** The Trivia API\n"
    f"- **Quote source:** {quote_source}\n"
    f"- **Maintainer:** dc: @sudoamro gh: @sudo-amro\n"
    f"- **Date:** {date_text}\n"
)

markdown_url = (
    "https://kitware.github.io/markdown-viewer/?"
    + urlencode({"md": info_markdown})
)

payload = {
    "username": "QOTD",
    # replace this with a direct https link to your image:
    "avatar_url": "https://imgs.search.brave.com/Y6Bb3MgOdweqgGS1A6B_hyHWIZHxxP5oq_lcRw890c0/rs:fit:860:0:0:0/g:ce/aHR0cHM6Ly9tZWRp/YS5pc3RvY2twaG90/by5jb20vaWQvMjIy/ODY3Mjk1MC92ZWN0/b3IvYmx1ZS1xdWVz/dGlvbi1tYXJrLWlj/b24taW4tdHJlbmR5/LXN0eWxlLXF1ZXN0/aW9uLWJ1dHRvbi1p/Y29uLWZhcS1pY29u/LXZlY3Rvci1pbGx1/c3RyYXRpb24uanBn/P3M9NjEyeDYxMiZ3/PTAmaz0yMCZjPXYw/STN2Mi0zb2RwUjhP/aWVxdkhqRGN3VGtZ/cHc2dXg3QjlzZFQ2/M25mVUE9",
    # creates a new forum thread on every daily run:
    "thread_name": f"QOTD — {date_text}",
    "embeds": [
        {
            "title": "Question of the Day",
            "url": markdown_url,
            "color": 0x5865F2,
            "fields": [
                {
                    "name": "Question",
                    "value": question,
                    "inline": False,
                },
                {
                    "name": "Quote",
                    "value": f"*{quote_text}*\n— {quote_author}",
                    "inline": False,
                },
            ],
        }
    ],
}

discord_response = requests.post(
    os.environ["DISCORD_WEBHOOK"],
    json=payload,
    timeout=20,
)
discord_response.raise_for_status()
