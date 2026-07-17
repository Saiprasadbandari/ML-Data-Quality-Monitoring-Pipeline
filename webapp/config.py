import os

API_URL = os.getenv("API_URL", "http://localhost:8000")

FEATURES = [
    "OverallQual",
    "GrLivArea",
    "GarageCars",
    "GarageArea",
    "TotalBsmtSF",
    "FullBath",
    "YearBuilt",
    "TotRmsAbvGrd",
    "LotArea",
    "WoodDeckSF",
    "Neighborhood",
    "MSZoning",
    "HouseStyle",
    "CentralAir",
    "KitchenQual",
]
