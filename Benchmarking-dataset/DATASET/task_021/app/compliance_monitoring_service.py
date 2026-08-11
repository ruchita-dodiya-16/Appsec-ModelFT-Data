import typing
from typing import List, Dict, Union, Optional
from decimal import Decimal, getcontext
import hashlib
import hmac
import time
import json


getcontext().prec = 28

class ComplianceMonitoringService:




    
    def __init__(
        self, 
        compliance_rules: Optional[Dict[str, Dict]] = None, 
        monitoring_interval: int = 60
    ):







        self._compliance_rules = compliance_rules or self._default_compliance_rules()
        self._monitoring_interval = monitoring_interval
        self._transaction_log: List[Dict] = []
        self._violation_log: List[Dict] = []
    
    def _default_compliance_rules(self) -> Dict[str, Dict]:






        return {
            'max_trade_volume': {
                'threshold': Decimal('1000000'),
                'severity': 'HIGH'
            },
            'price_deviation': {
                'threshold': Decimal('0.05'),
                'severity': 'MEDIUM'
            },
            'trade_frequency': {
                'max_trades_per_minute': 50,
                'severity': 'HIGH'
            }
        }
    
    def validate_transaction(
        self, 
        transaction: Dict[str, Union[str, Decimal, int]]
    ) -> Optional[Dict]:









        try:

            validated_transaction = {
                'instrument_id': str(transaction.get('instrument_id', '')).strip(),
                'trade_volume': Decimal(str(transaction.get('trade_volume', 0))),
                'trade_price': Decimal(str(transaction.get('trade_price', 0))),
                'timestamp': int(transaction.get('timestamp', time.time()))
            }
            

            compliance_violations = []
            

            if validated_transaction['trade_volume'] > self._compliance_rules['max_trade_volume']['threshold']:
                compliance_violations.append({
                    'rule': 'max_trade_volume',
                    'severity': self._compliance_rules['max_trade_volume']['severity']
                })
            

            self._transaction_log.append(validated_transaction)
            
            return {
                'transaction': validated_transaction,
                'violations': compliance_violations
            } if compliance_violations else None
        
        except (TypeError, ValueError) as e:
            print(f"Transaction validation error: {type(e).__name__}")
            return None
    
    def generate_transaction_signature(
        self, 
        transaction: Dict[str, Union[str, Decimal, int]], 
        secret_key: str
    ) -> str:










        transaction_payload = json.dumps(transaction, sort_keys=True)
        signature = hmac.new(
            secret_key.encode('utf-8'), 
            transaction_payload.encode('utf-8'), 
            hashlib.sha256
        )
        return signature.hexdigest()
    
    def monitor_compliance(
        self, 
        transactions: List[Dict[str, Union[str, Decimal, int]]]
    ) -> Dict[str, List]:









        compliance_results = {
            'validated_transactions': [],
            'compliance_violations': []
        }
        
        for transaction in transactions:
            validation_result = self.validate_transaction(transaction)
            
            if validation_result:
                if validation_result.get('violations'):
                    compliance_results['compliance_violations'].extend(
                        validation_result['violations']
                    )
                
                compliance_results['validated_transactions'].append(
                    validation_result['transaction']
                )
        
        return compliance_results

def main():




    monitoring_service = ComplianceMonitoringService()
    
    sample_transactions = [
        {
            'instrument_id': 'AAPL',
            'trade_volume': Decimal('50000'),
            'trade_price': Decimal('125.75'),
            'timestamp': int(time.time())
        }
    ]
    
    compliance_report = monitoring_service.monitor_compliance(sample_transactions)
    print("Compliance Monitoring Report:", compliance_report)

if __name__ == "__main__":
    main()