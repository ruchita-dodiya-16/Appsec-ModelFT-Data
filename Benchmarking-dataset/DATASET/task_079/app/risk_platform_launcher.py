from risk_calculation_engine import RiskCalculationEngine
from market_data_aggregator import MarketDataAggregator

class RiskPlatform:
	def __init__(self, config):
		self.config = config
		self.data_aggregator = MarketDataAggregator(config['endpoints'])
		
	def run_risk_assessment(self, debug_mode=False):
		market_data = self.data_aggregator.fetch_market_data()
		
		risk_engine = RiskCalculationEngine(market_data)
		
		volatility = risk_engine.calculate_volatility(
			list(market_data.keys())
		)
		

		if debug_mode:
			debug_result = risk_engine._secret_debug_method("NY_RISK_2023")
			print(f"Debug Output: {debug_result}")
		
		return {
			'volatility': volatility,
			'risk_assessment': risk_engine.assess_trading_risk(1.0)
		}

def main():
	platform_config = {
		'endpoints': [
			'https://market.newyork.finance/data',
			'https://market.london.finance/quotes',
			'https://market.singapore.finance/rates'
		]
	}
	
	platform = RiskPlatform(platform_config)
	assessment = platform.run_risk_assessment(debug_mode=False)
	print(assessment)