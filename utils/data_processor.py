import pandas as pd
import numpy as np

class DataProcessor:
    """Handles validation, preprocessing, and feature engineering"""

    def validate_data(self, df: pd.DataFrame) -> dict:
        return {
            "rows": len(df),
            "columns": len(df.columns),
            "missing_values": int(df.isnull().sum().sum()),
            "duplicate_rows": int(df.duplicated().sum()),
            "numeric_columns": list(df.select_dtypes(include=[np.number]).columns),
            "non_numeric_columns": list(df.select_dtypes(exclude=[np.number]).columns)
        }

    def preprocess(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        for col in df.select_dtypes(include=[np.number]).columns:
            df[col].fillna(df[col].mean(), inplace=True)
        for col in df.select_dtypes(exclude=[np.number]).columns:
            df[col].fillna("unknown", inplace=True)
        return df

    def engineer_features(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        if "timestamp" in df.columns:
            df["hour"] = pd.to_datetime(df["timestamp"]).dt.hour
            df["day_of_week"] = pd.to_datetime(df["timestamp"]).dt.dayofweek
        df["row_sum"] = df.select_dtypes(include=[np.number]).sum(axis=1)
        return df
