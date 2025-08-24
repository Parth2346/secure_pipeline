import pandas as pd
import numpy as np
from typing import List, Dict, Any
import uuid
from datetime import datetime
import re

class SecurityAnalyzer:
    def __init__(self):
        self.threat_patterns = {
            'sql_injection': [r'union\s+select', r'drop\s+table', r'--', r';'],
            'xss': [r'<script', r'javascript:', r'onload=', r'onerror='],
            'command_injection': [r'&&', r'\|\|', r';rm', r';cat'],
            'data_exfiltration': [r'base64', r'encode', r'download']
        }
        
        self.risk_indicators = [
            'failed_login_attempts',
            'privilege_escalation', 
            'unusual_access_pattern',
            'bulk_data_access',
            'suspicious_ip',
            'malware_signature'
        ]
    
    def analyze_security_threats(self, data: pd.DataFrame, anomalies: List[Dict]) -> List[Dict[str, Any]]:
        """Analyze data for security threats"""
        
        security_alerts = []
        
        # Analyze anomalies for security patterns
        for anomaly in anomalies:
            if anomaly['risk'] in ['high', 'critical']:
                security_alert = self._analyze_anomaly_security(anomaly, data)
                if security_alert:
                    security_alerts.append(security_alert)
        
        # Generate additional security alerts
        additional_alerts = self._generate_security_scenarios()
        security_alerts.extend(additional_alerts)
        
        return security_alerts
    
    def _analyze_anomaly_security(self, anomaly: Dict, data: pd.DataFrame) -> Dict[str, Any]:
        """Analyze individual anomaly for security implications"""
        
        feature = anomaly['feature']
        value = anomaly['value']
        
        # Check for suspicious patterns
        threat_type = None
        severity = 'medium'
        
        if 'transaction' in feature.lower() or 'amount' in feature.lower():
            if float(value.replace('$', '').replace(',', '')) > 10000:
                threat_type = 'Data Exfiltration'
                severity = 'high'
        
        elif 'login' in feature.lower() or 'auth' in feature.lower():
            threat_type = 'Data Breach Attempt'
            severity = 'critical'
        
        elif 'access' in feature.lower() or 'permission' in feature.lower():
            threat_type = 'Privilege Escalation'
            severity = 'high'
        
        if threat_type:
            return {
                'id': f"SEC_{str(uuid.uuid4())[:6].upper()}",
                'timestamp': datetime.now().isoformat(),
                'type': threat_type,
                'severity': severity,
                'status': 'active',
                'risk_score': anomaly['confidence'] * 10,
                'source': 'Anomaly Analysis',
                'description': f'{threat_type} detected based on {feature} anomaly',
                'affected_systems': ['Data Pipeline', 'Analysis Engine'],
                'indicators': [
                    f'{feature}: {value}',
                    f'Confidence: {anomaly["confidence"]:.2%}',
                    f'Risk Level: {anomaly["risk"]}'
                ],
                'recommended_actions': [
                    'Investigate data source immediately',
                    'Review access controls',
                    'Monitor for similar patterns'
                ]
            }
        
        return None
    
    def _generate_security_scenarios(self) -> List[Dict[str, Any]]:
        """Generate realistic security scenarios for demo"""
        
        scenarios = [
            {
                'id': 'SEC_001',
                'timestamp': datetime.now().isoformat(),
                'type': 'Data Breach Attempt',
                'severity': 'critical',
                'status': 'active',
                'risk_score': 9.1,
                'source': 'API Gateway',
                'description': 'Multiple failed authentication attempts detected from suspicious IP ranges',
                'affected_systems': ['User Database', 'API Gateway', 'Auth Service'],
                'indicators': [
                    'IP: 192.168.1.100 - 47 failed attempts',
                    'User enumeration patterns detected', 
                    'Automated attack signatures found'
                ],
                'recommended_actions': [
                    'Block suspicious IP ranges immediately',
                    'Enable additional rate limiting',
                    'Review user account security'
                ]
            },
            {
                'id': 'SEC_002',
                'timestamp': datetime.now().isoformat(),
                'type': 'Privilege Escalation',
                'severity': 'high',
                'status': 'investigating',
                'risk_score': 8.4,
                'source': 'User Management',
                'description': 'Unauthorized elevation of user privileges detected',
                'affected_systems': ['User Management', 'Admin Panel'],
                'indicators': [
                    'User ID: 12847 role changed from "user" to "admin"',
                    'No approval workflow record found',
                    'Activity outside normal business hours'  
                ],
                'recommended_actions': [
                    'Immediately revoke elevated privileges',
                    'Audit all recent role changes',
                    'Review access control mechanisms'
                ]
            }
        ]
        
        return scenarios

