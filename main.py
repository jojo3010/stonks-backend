from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import yfinance as yf
import requests
import os

# ===============================
# App 初始化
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
def root():
    return {"message": "Stonks backend running"}

# ===============================
# 真實股票價格（Yahoo Finance）
# ===============================
@app.get("/price/{symbol}")
def get_price(symbol: str):
    ticker = yf.Ticker(symbol)
    df = ticker.history(period="7d", interval="1d")

    # 嚴格驗證
    if df.empty or "Close" not in df:
        raise HTTPException(status_code=404, detail="Invalid stock symbol")

    return {
        "date": df.index.strftime("%Y-%m-%d").tolist(),
        "close": df["Close"].round(2).tolist()
    }

# ===============================
# 真實新聞情緒（Finnhub）
# ===============================
@app.get("/sentiment/{symbol}")
def get_sentiment(symbol: str):
    if not FINNHUB_TOKEN:
        raise HTTPException(status_code=500, detail="FINNHUB_TOKEN not set")

    url = "https://finnhub.io/api/v1/news-sentiment"
    r = requests.get(
        url,
        params={"symbol": symbol, "token": FINNHUB_TOKEN},
        timeout=15
    )

    if r.status_code != 200:
        raise HTTPException(status_code=502, detail="Finnhub API error")

    data = r.json()
    sentiment = data.get("sentiment", {})

    # Finnhub 對無效代碼有時會回空資料
    if not sentiment:
        raise HTTPException(status_code=404, detail="No sentiment data")

    return {
        "bullishPercent": sentiment.get("bullishPercent"),
        "bearishPercent": sentiment.get("bearishPercent"),
        "companyNewsScore": data.get("companyNewsScore")
    }
