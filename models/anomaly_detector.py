import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.svm import OneClassSVM
from sklearn.neighbors import LocalOutlierFactor
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from typing import List, Dict, Any
import uuid
from datetime import datetime

class EnsembleAnomalyDetector:
    def __init__(self):
        self.models = {
            'isolation_forest': IsolationForest(contamination=0.1, random_state=42),
            'one_class_svm': OneClassSVM(nu=0.1),
            'local_outlier': LocalOutlierFactor(n_neighbors=20, contamination=0.1)
        }
        self.scaler = StandardScaler()
        self.is_fitted = False
    
    def detect_anomalies(self, data: pd.DataFrame, sensitivity: float = 0.75) -> List[Dict[str, Any]]:
        """Detect anomalies using ensemble of models"""
        
        # Preprocess data
        X = self.scaler.fit_transform(data.select_dtypes(include=[np.number]))
        
        anomaly_scores = {}
        predictions = {}
        
        # Run each model
        for name, model in self.models.items():
            if name == 'local_outlier':
                # LOF returns predictions directly
                pred = model.fit_predict(X)
                anomaly_scores[name] = model.negative_outlier_factor_
            else:
                model.fit(X)
                pred = model.predict(X)
                if name == 'isolation_forest':
                    anomaly_scores[name] = model.decision_function(X)
                else:
                    anomaly_scores[name] = model.decision_function(X)
            
            predictions[name] = pred
        
        # Ensemble voting
        ensemble_predictions = np.zeros(len(X))
        for pred in predictions.values():
            ensemble_predictions += (pred == -1).astype(int)
        
        # Determine anomalies based on sensitivity
        threshold = max(1, int(len(self.models) * (1 - sensitivity)))
        anomaly_mask = ensemble_predictions >= threshold
        
        # Generate anomaly records
        anomalies = []
        anomaly_indices = np.where(anomaly_mask)[0]
        
        for idx in anomaly_indices:
            # Determine the most significant feature
            row = data.iloc[idx]
            feature_scores = {}
            
            for col in data.select_dtypes(include=[np.number]).columns:
                value = row[col]
                col_data = data[col].dropna()
                if len(col_data) > 1:
                    z_score = abs((value - col_data.mean()) / col_data.std())
                    feature_scores[col] = z_score
            
            top_feature = max(feature_scores.items(), key=lambda x: x[1])
            
            # Determine risk level based on ensemble score
            ensemble_score = ensemble_predictions[idx] / len(self.models)
            if ensemble_score > 0.8:
                risk = "high"
            elif ensemble_score > 0.5:
                risk = "medium"
            else:
                risk = "low"
            
            # Determine anomaly type
            anomaly_type = self._classify_anomaly_type(row, data, top_feature[0])
            
            anomaly = {
                "id": f"ANO_{str(uuid.uuid4())[:6].upper()}",
                "timestamp": datetime.now().isoformat(),
                "type": anomaly_type,
                "risk": risk,
                "confidence": min(0.99, max(0.5, ensemble_score)),
                "feature": top_feature[0],
                "value": str(row[top_feature[0]]),
                "expected": f"{data[top_feature[0]].mean():.2f} ± {data[top_feature[0]].std():.2f}",
                "deviation": f"{top_feature[1]:.1f}σ",
                "description": self._generate_description(anomaly_type, top_feature[0], top_feature[1]),
                "affected_records": 1,
                "source": "uploaded_data.csv"
            }
            
            anomalies.append(anomaly)
        
        return anomalies
    
    def _classify_anomaly_type(self, row: pd.Series, data: pd.DataFrame, top_feature: str) -> str:
        """Classify the type of anomaly"""
        
        value = row[top_feature]
        col_data = data[top_feature].dropna()
        
        if len(col_data) > 1:
            z_score = abs((value - col_data.mean()) / col_data.std())
            
            if z_score > 5:
                return "Statistical Outlier"
            elif z_score > 3:
                return "Distribution Drift"
            else:
                return "Pattern Anomaly"
        
        return "Data Quality Issue"
    
    def _generate_description(self, anomaly_type: str, feature: str, z_score: float) -> str:
        """Generate description for anomaly"""
        
        descriptions = {
            "Statistical Outlier": f"{feature} value is {z_score:.1f} standard deviations from normal range",
            "Distribution Drift": f"{feature} shows significant deviation from expected distribution",
            "Pattern Anomaly": f"Unusual pattern detected in {feature} values",
            "Data Quality Issue": f"Data quality concerns identified in {feature}"
        }
        
        return descriptions.get(anomaly_type, f"Anomaly detected in {feature}")
