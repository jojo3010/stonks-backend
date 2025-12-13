from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import yfinance as yf
import requests
import os

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

FINNHUB_TOKEN = os.getenv("FINNHUB_TOKEN")

@app.get("/")
def root():
    return {"message": "Stonks backend running"}

# ===============================
# 真實股票價格（Yahoo Finance）
# ===============================
@app.get("/price/{symbol}")
def get_price(symbol: str):
    ticker = yf.Ticker(symbol)
    df = ticker.history(period="7d", interval="1d")

    if df.empty or "Close" not in df:
        raise HTTPException(status_code=404, detail="Invalid stock symbol")

    return {
        "date": df.index.strftime("%Y-%m-%d").tolist(),
        "close": df["Close"].round(2).tolist()
    }

# ===============================
# 新聞情緒（穩定退化設計）
# ===============================
@app.get("/sentiment/{symbol}")
def get_sentiment(symbol: str):
    if not FINNHUB_TOKEN:
        return {
            "available": False,
            "message": "Sentiment service not configured"
        }

    url = "https://finnhub.io/api/v1/news-sentiment"
    r = requests.get(
        url,
        params={"symbol": symbol, "token": FINNHUB_TOKEN},
        timeout=10
    )

    if r.status_code != 200:
        return {
            "available": False,
            "message": "Sentiment data temporarily unavailable"
        }

    data = r.json()
    sentiment = data.get("sentiment")

    if not sentiment:
        return {
            "available": False,
            "message": "No sentiment data"
        }

    return {
        "available": True,
        "bullishPercent": sentiment.get("bullishPercent"),
        "bearishPercent": sentiment.get("bearishPercent"),
        "companyNewsScore": data.get("companyNewsScore")
    }
