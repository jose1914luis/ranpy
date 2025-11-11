"""
List of 100 popular tech stocks to analyze
"""

TECH_STOCKS = [
    # FAANG/Mega Cap Tech
    "AAPL", "MSFT", "GOOGL", "AMZN", "META", "NVDA", "TSLA",

    # Semiconductor
    "AMD", "INTC", "QCOM", "AVGO", "TXN", "MU", "ASML", "AMAT", "LRCX",
    "KLAC", "MCHP", "ADI", "NXPI", "MRVL", "ON",

    # Cloud/Enterprise Software
    "CRM", "ORCL", "ADBE", "NOW", "INTU", "WDAY", "SNOW", "DDOG", "PLTR",
    "PANW", "CRWD", "ZS", "NET", "OKTA", "MNDY",

    # E-commerce/Digital Payments
    "SHOP", "PYPL", "SQ", "MELI", "EBAY", "COIN", "HOOD",

    # Social Media/Communication
    "SNAP", "PINS", "RBLX", "U", "MTCH", "BMBL",

    # Streaming/Entertainment
    "NFLX", "SPOT", "DIS", "ROKU",

    # Cybersecurity
    "FTNT", "S", "CHKP", "CYBR",

    # Hardware/Consumer Electronics
    "DELL", "HPQ", "STX", "WDC", "LOGI", "CRSR",

    # Software/SaaS
    "TEAM", "ZM", "DOCN", "TWLO", "DOCU", "BOX", "DBX", "PD", "ESTC",
    "MDB", "PATH",

    # Gaming
    "EA", "TTWO", "ATVI", "U", "RBLX",

    # Rideshare/Gig Economy
    "UBER", "LYFT", "DASH",

    # AI/Machine Learning
    "AI", "BBAI", "SOUN", "UPST",

    # Semiconductor Equipment & Materials
    "ENTG", "MKSI", "UCTT", "CRUS", "SLAB",

    # IT Services
    "IBM", "ACN", "CTSH", "WIT",

    # Data Analytics
    "SPLK",

    # Others
    "UBER", "LYFT", "ABNB", "ZG", "BILL"
]

# Remove duplicates and ensure we have unique tickers
TECH_STOCKS = list(set(TECH_STOCKS))

def get_tech_stocks():
    """Returns the list of tech stocks to analyze"""
    return sorted(TECH_STOCKS)
