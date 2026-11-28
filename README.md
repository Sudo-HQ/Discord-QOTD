<div align="center">

# Discord QOTD

**A fresh question and quote for every day, delivered to Discord automatically.**

[![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-Automated-2088FF?style=for-the-badge&logo=github-actions&logoColor=white)](https://github.com/features/actions)
[![Discord](https://img.shields.io/badge/Discord-Webhooks-5865F2?style=for-the-badge&logo=discord&logoColor=white)](https://discord.com/developers/docs/resources/webhook)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)

<br>

**Spark conversations. Build community. Never run out of questions.**

</div>

---

## What it does

> One webhook call a day: a random trivia question and a random quote, in a single embed, each in its
> own field.

- Trivia from **The Trivia API**
- Quotes and authors from **ZenQuotes**, with a retry on rate limits and **DummyJSON** as a fallback
- One embed with a `Question` field and a `Quote` field, so both arrive together
- A new forum thread for each day's question
- Dates computed in **Europe/Zurich**
- Runs once a day through GitHub Actions
- Custom bot name and avatar
- Manual runs from the Actions tab

---

## Preview

```text
QOTD
┌──────────────────────────────────────────┐
│            Question of the Day           │
│                                          │
│  Question                                │
│  A random question appears here...       │
│                                          │
│  Quote                                   │
│  A random quote appears here...          │
│  - Author                                │
└──────────────────────────────────────────┘

Forum: QOTD - November 28, 2026
```

> The script makes one GET for the question, one or more GETs for the quote, then one POST. Nothing
> else is sent.

> The embed title is a link. It opens a small rendered page with the category, the two sources, the
> maintainer handles and the date, generated from the embed URL.

---

## Quick Start

### 1. Create a Discord webhook

1. Open your Discord server.
2. Create or select a forum channel.
3. Open **Channel Settings → Integrations → Webhooks**.
4. Create a webhook and copy its URL.

> For a thread per day, point the webhook at a forum channel. In a regular text channel you get the
> message without a thread.

### 2. Add the webhook secret

In this repository, open:

**Settings → Secrets and variables → Actions → New repository secret**

| Name | Value |
|---|---|
| `DISCORD_WEBHOOK` | Your Discord webhook URL |

> The scheduled workflow reads `DISCORD_WEBHOOK`. The manual test workflow reads
> `TEST_DISCORD_WEBHOOK`, so set both if you use it with a separate test channel.

### 3. Enable GitHub Actions

GitHub Actions is enabled by default for public repositories. Open the **Actions** tab and enable
workflows if prompted.

> The workflow runs every day at 17:00 Europe/Zurich and can also be started by hand.

---

## Configuration

### Change the posting schedule

Edit the cron expression in [`.github/workflows/qotd.yaml`](.github/workflows/qotd.yaml):

```yaml
schedule:
  - cron: "0 16 * * *"
```

> GitHub cron is UTC only, and there is no `timezone` key for `schedule`. 17:00 in Zurich is 16:00
> UTC in winter and 15:00 UTC in summer, so the post lands an hour early during daylight saving
> unless you adjust it twice a year. The date in the thread name is always computed in
> Europe/Zurich, so it stays correct either way.

### Change the appearance

Update the Discord payload in [`qotd.py`](qotd.py):

```python
payload = {
    "username": "QOTD",
    "avatar_url": "https://your-image-url.example/avatar.png",
    "thread_name": f"QOTD - {date_text}",
    "embeds": [{
        "title": "Question of the Day",
        "url": markdown_url,
        "color": 0x5865F2,
        "fields": [
            {"name": "Question", "value": question, "inline": False},
            {"name": "Quote", "value": f"*{quote_text}*\n- {quote_author}", "inline": False},
        ],
    }],
}
```

> Both fields are non-inline, so they stack instead of sitting side by side. There is no footer and
> no description: everything lives in the two fields.

> `avatar_url` must be a direct image link. Remove the `url` key if you do not want the title to be
> clickable, and the `info_markdown` and `markdown_url` blocks can go with it.

---

## Rate limits

Both APIs limit by IP, and GitHub runners share IPs, so a run can be limited even though you only
make one request.

> The quote request is retried up to three times, at 0, 3 and 8 seconds, and only on a `429`. If
> every attempt is limited, or ZenQuotes returns nothing usable, the script falls back to
> `dummyjson.com/quotes/random` and the post still goes out. The `Quote source` line in the metadata
> page then reads DummyJSON.

> The trivia request and the Discord post are single-shot. A `429` from The Trivia API fails the run
> for that day, and the next scheduled run starts clean.

---

## Local Development

### Requirements

- Python 3.9 or newer
- A Discord webhook URL

### Run locally

```bash
python -m pip install requests
export DISCORD_WEBHOOK="https://discord.com/api/webhooks/..."
python qotd.py
```

On Windows PowerShell:

```powershell
py -m pip install requests
$env:DISCORD_WEBHOOK="https://discord.com/api/webhooks/..."
py qotd.py
```

> Running the script posts a message right away. Use a test channel the first time.

---

## How it works

```mermaid
flowchart LR
    A[GitHub Actions] -->|Every day| B[Run qotd.py]
    B -->|GET request| C[The Trivia API]
    C -->|Random question| B
    B -->|GET, up to 3 tries| F[ZenQuotes]
    F -->|Random quote| B
    F -->|429 every time| G[DummyJSON]
    G -->|Fallback quote| B
    B -->|Single POST webhook| D[Discord Forum Channel]
    D -->|Create| E[Daily QOTD Thread]
```

1. GitHub Actions checks out the repository.
2. Python 3 and `requests` are installed.
3. A random trivia question is retrieved.
4. A random quote is retrieved, retried on rate limits, then taken from DummyJSON if needed.
5. The script builds one embed with a `Question` field and a `Quote` field.
6. The webhook creates a dated forum thread and posts the embed into it.

---

## Troubleshooting

| Problem | Likely fix |
|---|---|
| `DISCORD_WEBHOOK` is missing | Add the secret under repository Actions settings |
| Webhook request fails | Check that the URL is complete and the webhook still exists |
| No thread is created | Make sure the webhook belongs to a forum channel |
| Workflow does not run | Confirm Actions is enabled and the secrets are set |
| The test workflow fails instantly | It reads `TEST_DISCORD_WEBHOOK`, not `DISCORD_WEBHOOK` |
| The quote looks different one day | ZenQuotes was limited and DummyJSON served the quote |
| The run fails with a 429 | The Trivia API is limited; rerun later, there is no fallback for it |
| Post arrives an hour early in summer | Cron is UTC, so adjust it for daylight saving |
| No credit line for the quote | ZenQuotes' keyless tier asks for attribution; add a credit line to the quote field or an embed `author` |

> To run it immediately, open Actions, select Daily QOTD, then Run workflow.

---

## Contributing

Contributions are welcome.

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Open a pull request

> Small, focused pull requests are the easiest to review.

---

<div align="center">

Made with Python and Discord webhooks

[Report a bug](../../issues) · [Request a feature](../../issues)

</div>
