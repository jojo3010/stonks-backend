from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import yfinance as yf

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def index():
    return {"message": "Stonks 後端運作中"}

@app.get("/price/{symbol}")
def get_price(symbol: str):
    ticker = yf.Ticker(symbol)
    df = ticker.history(period="5d", interval="1d")  # 5 天資料

    if df.empty:
        return {"error": "無法取得股票資料"}

    return df.reset_index().to_dict(orient="records")
