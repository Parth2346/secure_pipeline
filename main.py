from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import pandas as pd
import numpy as np
import json
import os
import uuid
from datetime import datetime, timedelta
import asyncio
import aiofiles
from pathlib import Path

# Import our custom modules
from models.anomaly_detector import EnsembleAnomalyDetector
from models.security_analyzer import SecurityAnalyzer
from models.explainability import ExplainabilityEngine
from utils.data_processor import DataProcessor
from utils.security_utils import SecurityValidator
from utils.drift_detector import DriftDetector

app = FastAPI(title="Secure ML Pipeline API", version="1.0.0")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:8080"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# Global instances
anomaly_detector = EnsembleAnomalyDetector()
security_analyzer = SecurityAnalyzer()
explainer = ExplainabilityEngine()
data_processor = DataProcessor()
security_validator = SecurityValidator()
drift_detector = DriftDetector()

# Pydantic models
class PipelineConfig(BaseModel):
    model_type: str = "ensemble"
    sensitivity: float = 0.75
    real_time: bool = False

class AnomalyResult(BaseModel):
    id: str
    timestamp: str
    type: str
    risk: str
    confidence: float
    feature: str
    value: str
    description: str

class SecurityAlert(BaseModel):
    id: str
    timestamp: str
    type: str
    severity: str
    risk_score: float
    description: str
    indicators: List[str]
    recommended_actions: List[str]

# In-memory storage (use database in production)
pipeline_jobs = {}
uploaded_files = {}
analysis_results = {}

@app.get("/")
async def root():
    return {"message": "Secure ML Pipeline API", "status": "online"}

@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    """Upload and validate data files"""
    
    # Validate file
    validation_result = await security_validator.validate_file(file)
    if not validation_result["valid"]:
        raise HTTPException(status_code=400, detail=validation_result["error"])
    
    # Generate unique ID
    file_id = str(uuid.uuid4())
    
    # Save file
    upload_dir = Path("uploads")
    upload_dir.mkdir(exist_ok=True)
    file_path = upload_dir / f"{file_id}_{file.filename}"
    
    async with aiofiles.open(file_path, 'wb') as f:
        content = await file.read()
        await f.write(content)
    
    # Process and validate data
    try:
        if file.filename.endswith('.csv'):
            df = pd.read_csv(file_path)
        elif file.filename.endswith('.json'):
            df = pd.read_json(file_path)
        else:
            raise HTTPException(status_code=400, detail="Unsupported file format")
        
        # Data validation
        validation_summary = data_processor.validate_data(df)
        
        uploaded_files[file_id] = {
            "filename": file.filename,
            "path": str(file_path),
            "size": file.size,
            "rows": len(df),
            "columns": len(df.columns),
            "validation": validation_summary,
            "timestamp": datetime.now().isoformat()
        }
        
        return {
            "file_id": file_id,
            "filename": file.filename,
            "size": file.size,
            "validation": validation_summary,
            "status": "uploaded"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"File processing error: {str(e)}")

@app.post("/api/pipeline/start")
async def start_pipeline(
    background_tasks: BackgroundTasks,
    config: PipelineConfig,
    file_ids: List[str]
):
    """Start the ML pipeline processing"""
    
    job_id = str(uuid.uuid4())
    
    pipeline_jobs[job_id] = {
        "id": job_id,
        "status": "starting",
        "progress": 0,
        "stage": "Initializing",
        "config": config.dict(),
        "file_ids": file_ids,
        "start_time": datetime.now().isoformat(),
        "results": {}
    }
    
    # Run pipeline in background
    background_tasks.add_task(run_pipeline, job_id, config, file_ids)
    
    return {"job_id": job_id, "status": "started"}

async def run_pipeline(job_id: str, config: PipelineConfig, file_ids: List[str]):
    """Background task to run the ML pipeline"""
    
    try:
        # Update status
        pipeline_jobs[job_id]["status"] = "running"
        
        # Stage 1: Data Validation
        pipeline_jobs[job_id]["stage"] = "Data Validation"
        pipeline_jobs[job_id]["progress"] = 10
        await asyncio.sleep(2)  # Simulate processing
        
        # Load and combine data
        combined_data = []
        for file_id in file_ids:
            if file_id in uploaded_files:
                file_path = uploaded_files[file_id]["path"]
                if file_path.endswith('.csv'):
                    df = pd.read_csv(file_path)
                else:
                    df = pd.read_json(file_path)
                combined_data.append(df)
        
        if not combined_data:
            raise Exception("No valid data files found")
        
        data = pd.concat(combined_data, ignore_index=True)
        
        # Stage 2: Preprocessing
        pipeline_jobs[job_id]["stage"] = "Preprocessing"
        pipeline_jobs[job_id]["progress"] = 25
        await asyncio.sleep(3)
        
        processed_data = data_processor.preprocess(data)
        
        # Stage 3: Feature Engineering
        pipeline_jobs[job_id]["stage"] = "Feature Engineering"  
        pipeline_jobs[job_id]["progress"] = 45
        await asyncio.sleep(4)
        
        features = data_processor.engineer_features(processed_data)
        
        # Stage 4: Anomaly Detection
        pipeline_jobs[job_id]["stage"] = "Anomaly Detection"
        pipeline_jobs[job_id]["progress"] = 65
        await asyncio.sleep(5)
        
        anomalies = anomaly_detector.detect_anomalies(features, config.sensitivity)
        
        # Stage 5: Security Analysis
        pipeline_jobs[job_id]["stage"] = "Security Analysis"
        pipeline_jobs[job_id]["progress"] = 80
        await asyncio.sleep(3)
        
        security_alerts = security_analyzer.analyze_security_threats(data, anomalies)
        
        # Stage 6: Report Generation
        pipeline_jobs[job_id]["stage"] = "Report Generation"
        pipeline_jobs[job_id]["progress"] = 95
        await asyncio.sleep(2)
        
        # Generate explanations
        explanations = explainer.explain_anomalies(anomalies, features)
        
        # Store results
        results = {
            "anomalies": anomalies,
            "security_alerts": security_alerts,
            "explanations": explanations,
            "summary": {
                "total_records": len(data),
                "anomalies_detected": len(anomalies),
                "high_risk": len([a for a in anomalies if a["risk"] == "high"]),
                "medium_risk": len([a for a in anomalies if a["risk"] == "medium"]),
                "low_risk": len([a for a in anomalies if a["risk"] == "low"])
            }
        }
        
        analysis_results[job_id] = results
        pipeline_jobs[job_id]["results"] = results
        pipeline_jobs[job_id]["status"] = "completed"
        pipeline_jobs[job_id]["progress"] = 100
        pipeline_jobs[job_id]["stage"] = "Completed"
        pipeline_jobs[job_id]["end_time"] = datetime.now().isoformat()
        
    except Exception as e:
        pipeline_jobs[job_id]["status"] = "error"
        pipeline_jobs[job_id]["error"] = str(e)

@app.get("/api/pipeline/status/{job_id}")
async def get_pipeline_status(job_id: str):
    """Get pipeline job status"""
    
    if job_id not in pipeline_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return pipeline_jobs[job_id]

@app.get("/api/results/{job_id}")
async def get_results(job_id: str):
    """Get analysis results"""
    
    if job_id not in analysis_results:
        raise HTTPException(status_code=404, detail="Results not found")
    
    return analysis_results[job_id]

@app.get("/api/anomalies/{job_id}")
async def get_anomalies(job_id: str):
    """Get detected anomalies"""
    
    if job_id not in analysis_results:
        raise HTTPException(status_code=404, detail="Results not found")
    
    return analysis_results[job_id]["anomalies"]

@app.get("/api/security-alerts/{job_id}")
async def get_security_alerts(job_id: str):
    """Get security alerts"""
    
    if job_id not in analysis_results:
        raise HTTPException(status_code=404, detail="Results not found")
    
    return analysis_results[job_id]["security_alerts"]

@app.get("/api/explanations/{job_id}/{anomaly_id}")
async def get_explanation(job_id: str, anomaly_id: str):
    """Get explanation for specific anomaly"""
    
    if job_id not in analysis_results:
        raise HTTPException(status_code=404, detail="Results not found")
    
    explanations = analysis_results[job_id]["explanations"]
    
    if anomaly_id not in explanations:
        raise HTTPException(status_code=404, detail="Explanation not found")
    
    return explanations[anomaly_id]

@app.get("/api/drift-analysis/{job_id}")
async def get_drift_analysis(job_id: str):
    """Get distribution drift analysis"""
    
    if job_id not in analysis_results:
        raise HTTPException(status_code=404, detail="Results not found")
    
    # Generate drift analysis
    drift_analysis = drift_detector.analyze_drift(job_id)
    
    return drift_analysis

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
