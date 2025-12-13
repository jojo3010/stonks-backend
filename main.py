from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import yfinance as yf
import os
import requests

# ===============================
# App 初始化（一定要最上面）
# ===============================
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ===============================
# 環境變數
# ===============================
FINNHUB_TOKEN = os.getenv("FINNHUB_TOKEN")

# ===============================
# Root
# ===============================
@app.get("/")
def index():
    return {"message": "Stonks 後端運作中"}

# ===============================
# 真實股票價格（Yahoo Finance）
# 回傳格式：date / close（給前端 Chart.js 用）
# ===============================
@app.get("/price/{symbol}")
def get_price(symbol: str):
    ticker = yf.Ticker(symbol)
    df = ticker.history(period="7d", interval="1d")

    if df.empty:
        raise HTTPException(status_code=404, detail="找不到股票資料")

    return {
        "date": df.index.strftime("%Y-%m-%d").tolist(),
        "close": df["Close"].round(2).tolist()
    }

# ===============================
# 真實新聞情緒分析（Finnhub）
# ===============================
@app.get("/sentiment/{symbol}")
def get_news_sentiment(symbol: str):
    if not FINNHUB_TOKEN:
        raise HTTPException(status_code=500, detail="FINNHUB_TOKEN not set")

    url = "https://finnhub.io/api/v1/news-sentiment"
    r = requests.get(
        url,
        params={"symbol": symbol, "token": FINNHUB_TOKEN},
        timeout=15
    )

    if r.status_code != 200:
        raise HTTPException(status_code=502, detail=r.text)

    data = r.json()

    sentiment = data.get("sentiment", {})

    return {
        "symbol": symbol,
        "bullishPercent": sentiment.get("bullishPercent"),
        "bearishPercent": sentiment.get("bearishPercent"),
        "companyNewsScore": data.get("companyNewsScore")
    }
