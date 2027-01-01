## Are FAANG stocks more sensitive to Fed rate changes than the S&P 500?

With the rising hype around technology and artificial intelligence, tech companies are receiving more attention.
The FAANG companies (Meta(Facebook), Apple, Amazon, Netflix, and Google) are among the biggest players in the industry.  
The goal is to see whether their stocks react differently from what their relationship with the S&P 500, often used as a reference for the market portfolio, would predict when interest rates change.

### Method:
- Data: daily stock prices from https://www.kaggle.com/datasets/rudraprasadbhuyan/faang-finance-dataset?resource=download and S&P 500 prices from Yahoo Finance, January 2005 to October 2024 (Meta from May 2012).
- Events: 48 Fed rate changes, using announcement dates based on the Federal Reserve's website.
- Model: each stock's beta is estimated on all other days, then used to predict its daily return.
- Test: a Mann-Whitney test compares the size of the prediction errors on rate-change days and other days, at a 5% significance level.

### Results:
I found no statistically significant evidence that FAANG stocks moved more than usual, relative to the market, on Fed rate-change days.
This doesn't rule out an effect, since expected decisions may already be priced in.
![Average beta-adjusted moves](fed_chart.png)

### Limits:
- This includes only days when rates changed, not meetings where the Fed held them steady.
- It doesn't separate surprise decisions from expected ones.
- Five successful companies don't represent the whole tech sector.
- It uses a single beta per stock for the whole period.

### How to run
1. Download FAANG.csv from the dataset source above.
2. pip install yfinance pandas scipy numpy matplotlib
3. python download.py
4. python fed_faang.py

## Dashboard
![Power BI dashboard](dashboard.png)
