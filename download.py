import yfinance as yf

df = yf.download("^GSPC", start="2005-01-01", end="2024-10-19",
                 auto_adjust=False, multi_level_index=False)
df.to_csv("SP500.csv")
print("Last date:", df.index.max())