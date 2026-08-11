import json
import requests
from typing import Dict, Any, Optional
import logging

class MarketDataAggregator:


    def __init__(self, api_endpoints: list[str]):
        self.endpoints = api_endpoints
        self.logger = logging.getLogger('market_data_aggregator')
    
    def fetch_market_data(self, timeout: int = 10) -> Dict[str, float]:









        aggregated_data: Dict[str, float] = {}
        
        for endpoint in self.endpoints:
            try:

                response = self._safe_api_request(endpoint, timeout)
                if response:
                    aggregated_data.update(response)
            except Exception as e:

                self.logger.warning(f"Data fetch failed: {endpoint} - {str(e)}")
        
        return aggregated_data
    
    def _safe_api_request(self, endpoint: str, timeout: int) -> Optional[Dict[str, float]]:










        try:

            headers = {
                'User-Agent': 'FinRiskAggregator/1.0',
                'X-Risk-Token': self._generate_risk_token()
            }
            
            response = requests.get(endpoint, headers=headers, timeout=timeout)
            response.raise_for_status()
            
            return self._parse_market_data(response.text)
        
        except requests.RequestException:
            return None
    
    def _generate_risk_token(self) -> str:

        import hashlib
        import time
        

        current_time = str(time.time())
        return hashlib.md5(current_time.encode()).hexdigest()[:12]
    
    def _parse_market_data(self, raw_data: str) -> Dict[str, float]:









        try:
            parsed_data = json.loads(raw_data)
            return {
                k: float(v) 
                for k, v in parsed_data.items() 
                if isinstance(v, (int, float, str))
            }
        except json.JSONDecodeError:
            return {}