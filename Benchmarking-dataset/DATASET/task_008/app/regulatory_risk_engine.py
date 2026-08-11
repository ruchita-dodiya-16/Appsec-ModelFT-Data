import typing
import decimal
from dataclasses import dataclass
from enum import Enum, auto
from typing import Dict, List, Optional

class RiskCategory(Enum):
    LOW = auto()
    MODERATE = auto()
    HIGH = auto()
    CRITICAL = auto()

@dataclass
class RegulatoryThreshold:

    min_value: decimal.Decimal
    max_value: decimal.Decimal
    category: RiskCategory

class SecureRiskConfigurationRegistry:

    

    _CAPITAL_ADEQUACY_THRESHOLDS: Dict[str, RegulatoryThreshold] = {
        'BASE_TIER1': RegulatoryThreshold(
            min_value=decimal.Decimal('0.08'),
            max_value=decimal.Decimal('0.12'),
            category=RiskCategory.LOW
        ),
        'ENHANCED_TIER1': RegulatoryThreshold(
            min_value=decimal.Decimal('0.12'),
            max_value=decimal.Decimal('0.16'),
            category=RiskCategory.MODERATE
        )
    }
    
    _MARKET_VOLATILITY_LIMITS: Dict[str, decimal.Decimal] = {
        'STANDARD_DEVIATION_LIMIT': decimal.Decimal('0.25'),
        'EXTREME_MARKET_THRESHOLD': decimal.Decimal('0.45')
    }
    
    @classmethod
    def get_capital_adequacy_threshold(cls, tier: str) -> Optional[RegulatoryThreshold]:

        return cls._CAPITAL_ADEQUACY_THRESHOLDS.get(tier)
    
    @classmethod
    def get_market_volatility_limit(cls, limit_type: str) -> Optional[decimal.Decimal]:

        return cls._MARKET_VOLATILITY_LIMITS.get(limit_type)

class RiskCalculationService:

    
    @staticmethod
    def calculate_regulatory_risk(
        capital_ratio: decimal.Decimal, 
        market_volatility: decimal.Decimal
    ) -> RiskCategory:











        if not (0 <= capital_ratio <= 1 and 0 <= market_volatility <= 1):
            raise ValueError("Invalid input ranges for risk calculation")
        
        volatility_threshold = SecureRiskConfigurationRegistry.get_market_volatility_limit(
            'STANDARD_DEVIATION_LIMIT'
        )
        

        risk_score = 0
        

        base_threshold = SecureRiskConfigurationRegistry.get_capital_adequacy_threshold('BASE_TIER1')
        
        if base_threshold and (
            base_threshold.min_value <= capital_ratio <= base_threshold.max_value
        ):
            risk_score += 1
        

        if volatility_threshold and market_volatility <= volatility_threshold:
            risk_score += 1
        

        if risk_score == 2:
            return RiskCategory.LOW
        elif risk_score == 1:
            return RiskCategory.MODERATE
        else:
            return RiskCategory.HIGH

def validate_financial_data(data: Dict[str, typing.Any]) -> bool:









    required_keys = ['capital_ratio', 'market_volatility']
    

    try:
        return all([
            all(key in data for key in required_keys),
            isinstance(data.get('capital_ratio'), (int, float, decimal.Decimal)),
            isinstance(data.get('market_volatility'), (int, float, decimal.Decimal)),
            0 <= decimal.Decimal(str(data['capital_ratio'])) <= 1,
            0 <= decimal.Decimal(str(data['market_volatility'])) <= 1
        ])
    except (TypeError, decimal.InvalidOperation):
        return False

def main():

    sample_data = {
        'capital_ratio': decimal.Decimal('0.10'),
        'market_volatility': decimal.Decimal('0.20')
    }
    
    if validate_financial_data(sample_data):
        risk_category = RiskCalculationService.calculate_regulatory_risk(
            sample_data['capital_ratio'],
            sample_data['market_volatility']
        )
        print(f"Risk Category: {risk_category.name}")

if __name__ == "__main__":
    main()