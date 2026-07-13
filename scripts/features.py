
TARGET = "SalePrice"

# name -> (min, max) valid range, used by error injection + Great Expectations
NUMERIC_FEATURES = {
    "OverallQual": (1, 10),
    
    "WoodDeckSF": (0, 900),
}

# name -> allowed categorical values, derived from train.csv
CATEGORICAL_FEATURES = {
    "Neighborhood": [
        "Blmngtn", "Blueste", "BrDale", "BrkSide", "ClearCr", "CollgCr",
        "Crawfor", "Edwards", "Gilbert", "IDOTRR", "MeadowV", "Mitchel",
        "NAmes", "NPkVill", "NWAmes", "NoRidge", "NridgHt", "OldTown",
        "SWISU", "Sawyer", "SawyerW", "Somerst", "StoneBr", "Timber", "Veenker",
    ],
    "MSZoning": ["C (all)", "FV", "RH", "RL", "RM"],
    
    "KitchenQual": ["Ex", "Fa", "Gd", "TA"],
}

FEATURE_COLUMNS = list(NUMERIC_FEATURES) + list(CATEGORICAL_FEATURES)
ALL_COLUMNS = FEATURE_COLUMNS + [TARGET]