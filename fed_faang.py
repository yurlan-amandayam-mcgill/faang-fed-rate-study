"""Are FAANG stocks more sensitive to Fed rate changes than the S&P 500?
Fed dates: federalreserve.gov/monetarypolicy/openmarket.htm (rate changes only)."""

import pandas as pd
from scipy import stats
import numpy as np
import sys
import matplotlib.pyplot as plt



FAANG_FILE = "FAANG.csv"  # Replace with your FAANG CSV file path 
SP500_FILE = "SP500.csv"

HIKES = """2005-02-02 2005-03-22 2005-05-03 2005-06-30 2005-08-09 2005-09-20 2005-11-01 2005-12-13
2006-01-31 2006-03-28 2006-05-10 2006-06-29 2015-12-17 2016-12-15 2017-03-16 2017-06-15 2017-12-14
2018-03-22 2018-06-14 2018-09-27 2018-12-20 2022-03-17 2022-05-05 2022-06-16 2022-07-28 2022-09-22
2022-11-03 2022-12-15 2023-02-02 2023-03-23 2023-05-04 2023-07-27""".split()
CUTS = """2007-09-18 2007-10-31 2007-12-11 2008-01-22 2008-01-30 2008-03-18 2008-04-30 2008-10-08
2008-10-29 2008-12-16 2019-08-01 2019-09-19 2019-10-31 2020-03-04 2020-03-16 2024-09-19""".split()

def announcement(d):
    """From 2015 the Fed table lists the effective date, one day after the announcement.
    A Sunday announcement (15 Mar 2020) is moved to Monday later."""
    d = pd.Timestamp(d)
    return d - pd.Timedelta(days=1) if d.year >= 2015 else d


# Load files using the defined file path variables
stocks = pd.read_csv(FAANG_FILE, parse_dates=["Date"])
prices = stocks.pivot(index="Date", columns="Ticker", values="Adj Close")
sp = pd.read_csv(SP500_FILE, parse_dates=["Date"]).set_index("Date")["Adj Close"]
print("S&P file:", SP500_FILE, "| ends:", sp.index.max()) #end of new dataset 
prices = prices.join(sp.rename("SP500"), how="inner").sort_index()
ret = prices.pct_change(fill_method=None).iloc[1:] * 100


events = {}
for label, dates in (("hike", HIKES), ("cut", CUTS)):
    for d in dates:
        i = ret.index.searchsorted(announcement(d))  # first trading day on/after
        if i < len(ret):
            events[ret.index[i]] = label
kind = pd.Series(events).reindex(ret.index).fillna("other")

print(f"Sample: {ret.index.min():%Y-%m-%d} to {ret.index.max():%Y-%m-%d}")
print(kind.value_counts().to_string())

# Market-adjusted return: stock return minus S&P 500 return (market-adjusted return)
abn = ret.drop(columns="SP500").sub(ret["SP500"], axis=0)
event = kind != "other"
rows = []
for t in abn:
    a, b = abn.loc[event, t].dropna().abs(), abn.loc[~event, t].dropna().abs()
    rows.append({"ticker": t, "events": len(a),
                 "abs_move_fed_days": a.mean(), "abs_move_other_days": b.mean(),
                 "p_value": stats.mannwhitneyu(a, b).pvalue,
                 "avg_vs_market_hike": abn.loc[kind == "hike", t].mean(),
                 "avg_vs_market_cut": abn.loc[kind == "cut", t].mean()})
out = pd.DataFrame(rows).round(3)



print("\nBeta-adjusted results")
for t in prices.columns.drop("SP500"):
    d = ret[[t, "SP500"]].dropna()          # skips days before Meta's IPO
    fed = kind.loc[d.index] != "other"      # True on rate-change days

    # Estimate beta and alpha using non-Fed days only
    beta, alpha = np.polyfit(d.loc[~fed, "SP500"], d.loc[~fed, t], 1)

    # Size of the gap between actual and predicted return (based on the market model)
    gap = (d[t] - (alpha + beta * d["SP500"])).abs()

    p = stats.mannwhitneyu(gap[fed], gap[~fed]).pvalue
    print(f"{t}: beta={beta:.2f}, Fed days={gap[fed].mean():.2f}, "
          f"other days={gap[~fed].mean():.2f}, p={p:.2f}")


print("\n" + out.to_string(index=False))
sp_abs = ret["SP500"].abs()
print(f"\nS&P 500 average absolute move: Fed days {sp_abs[event].mean():.2f}%, other days {sp_abs[~event].mean():.2f}%")
out.to_csv("results.csv", index=False)

#import yfinance as yf
# df = yf.download("^GSPC", start="2005-01-01", end="2024-10-19",
       #auto_adjust=False, multi_level_index=False)
#df.to_csv("SP500.csv")


chart = {}
for t in prices.columns.drop("SP500"):
    d = ret[[t, "SP500"]].dropna()
    fed = kind.loc[d.index] != "other"
    beta, alpha = np.polyfit(d.loc[~fed, "SP500"], d.loc[~fed, t], 1)
    gap = (d[t] - (alpha + beta * d["SP500"])).abs()
    chart[t] = {"Rate-change days": gap[fed].mean(),
                "Other days": gap[~fed].mean()}

ax = pd.DataFrame(chart).T.plot(kind="bar", rot=0, figsize=(9, 5))
ax.set_title(f"FAANG beta-adjusted daily moves, "
             f"{ret.index.min().year}-{ret.index.max().year}")
ax.set_xlabel("")
ax.set_ylabel("Average absolute gap (percentage points)")
plt.tight_layout()
plt.savefig("fed_chart.png", dpi=200)
plt.show()