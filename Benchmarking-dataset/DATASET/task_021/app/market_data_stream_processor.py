import typing
import numpy as np
import pandas as pd
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Union
from decimal import Decimal, getcontext


getcontext().prec = 28

@dataclass
class MarketSignal:

    instrument_id: str
    timestamp: float
    price: Decimal
    volume: int
    signal_type: str
    additional_metadata: Dict[str, Union[str, float, int]] = field(default_factory=dict)

class MarketDataStreamProcessor:




    
    def __init__(self, max_buffer_size: int = 10000):






        self._signal_buffer: List[MarketSignal] = []
        self._max_buffer_size = max_buffer_size
        self._error_threshold = 0.01
    
    def validate_market_signal(self, signal: Dict) -> Optional[MarketSignal]:









        try:

            validated_signal = MarketSignal(
                instrument_id=str(signal.get('instrument_id', '')).strip(),
                timestamp=float(signal.get('timestamp', 0)),
                price=Decimal(str(signal.get('price', 0))),
                volume=int(signal.get('volume', 0)),
                signal_type=str(signal.get('signal_type', 'UNKNOWN')),
                additional_metadata=signal.get('metadata', {})
            )
            

            if not validated_signal.instrument_id:
                return None
            
            if validated_signal.price <= 0 or validated_signal.volume < 0:
                return None
            
            return validated_signal
        
        except (TypeError, ValueError) as e:

            print(f"Signal validation error: {type(e).__name__}")
            return None
    
    def process_market_stream(self, market_signals: List[Dict]) -> List[MarketSignal]:









        processed_signals = [
            signal for signal in 
            (self.validate_market_signal(raw_signal) for raw_signal in market_signals)
            if signal is not None
        ]
        

        if len(self._signal_buffer) + len(processed_signals) > self._max_buffer_size:
            self._signal_buffer = self._signal_buffer[
                -self._max_buffer_size + len(processed_signals):
            ]
        
        self._signal_buffer.extend(processed_signals)
        return processed_signals
    
    def compute_signal_statistics(self) -> Dict[str, Union[float, Decimal]]:






        if not self._signal_buffer:
            return {}
        
        prices = [signal.price for signal in self._signal_buffer]
        volumes = [signal.volume for signal in self._signal_buffer]
        
        return {
            'mean_price': np.mean(prices),
            'median_price': np.median(prices),
            'price_std_dev': np.std(prices),
            'total_volume': sum(volumes)
        }

def main():




    processor = MarketDataStreamProcessor()
    sample_signals = [
        {
            'instrument_id': 'AAPL',
            'timestamp': 1623456789.123,
            'price': 125.75,
            'volume': 1000,
            'signal_type': 'BID',
            'metadata': {'exchange': 'NASDAQ'}
        }
    ]
    
    processed_signals = processor.process_market_stream(sample_signals)
    stats = processor.compute_signal_statistics()
    print("Processed Signals:", processed_signals)
    print("Signal Statistics:", stats)

if __name__ == "__main__":
    main()