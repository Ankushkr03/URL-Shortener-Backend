# 🔗 URL Shortener Backend

A Python + Flask backend service that converts long URLs into short, unique links and redirects users to the original URL.

## ⚙️ Features

| Feature | Description |
|---|---|
| **Shorten URL** | `POST /shorten` — generate a short link for any URL |
| **Redirect** | `GET /<code>` — follow a short link to the original URL |
| **Custom Codes** | Choose your own short code (e.g. `/mylink`) |
| **URL Expiration** | Links can auto-expire after *N* days |
| **Click Tracking** | Every redirect increments a click counter |
| **Analytics** | `GET /analytics` — total links, total clicks, top 10 |

## 🚀 Quick Start

```bash
# 1. Install dependency
pip install flask

# 2. Run the server
python app.py
```

The server starts at **http://localhost:5000**.

## 📡 API Reference

### `POST /shorten`

Create a short URL.

```json
// Request body
{
  "url": "https://example.com/very/long/path",
  "custom_code": "mylink",    // optional
  "expires_in_days": 30        // optional
}
```

```json
// Response (201)
{ "short_url": "http://localhost:5000/aB12x" }
```

### `GET /<short_code>`

Redirects (302) to the original URL. Returns 404 if not found or expired.

### `GET /analytics`

```json
{
  "total_links": 42,
  "total_clicks": 1337,
  "top_links": [ ... ]
}
```

### `GET /analytics/<short_code>`

Returns full details for a single link (click count, creation date, expiry, etc.).

## 📁 Project Structure

```
url-shortener/
├── app.py          # Flask routes & entry point
├── database.py     # SQLite helper functions
├── utils.py        # Short-code generation & URL validation
├── urls.db         # SQLite database (auto-created)
└── README.md
```

## 🛠️ Tech Stack

- **Language:** Python 3
- **Framework:** Flask
- **Database:** SQLite
