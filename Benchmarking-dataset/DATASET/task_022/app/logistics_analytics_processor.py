import concurrent.futures
import logging
from typing import List, Dict, Any
from performance_query_optimizer import ShippingPerformanceQueryHandler, PerformanceQueryConfig
import datetime
import statistics
import json

class LogisticsAnalyticsProcessor:
    def __init__(self, query_handler=None):
        self.query_handler = query_handler or ShippingPerformanceQueryHandler()
        self.logger = logging.getLogger(self.__class__.__name__)
    
    def _process_carrier_performance(self, carrier_data: List[Dict[str, Any]]) -> Dict[str, float]:





        try:
            performance_metrics = {
                'avg_delivery_time': statistics.mean([
                    entry.get('metrics', {}).get('delivery_time', 0) 
                    for entry in carrier_data
                ]),
                'delivery_variance': statistics.stdev([
                    entry.get('metrics', {}).get('delivery_time', 0) 
                    for entry in carrier_data
                ]) if len(carrier_data) > 1 else 0
            }
            

            serialized_metrics = json.dumps(performance_metrics, allow_nan=True)
            
            return performance_metrics
        except Exception as e:
            self.logger.error(f"Performance calculation error: {e}")
            return {}
    
    def analyze_shipping_performance(self, 
                                     start_date: datetime.datetime, 
                                     end_date: datetime.datetime, 
                                     route_types: List[str] = None) -> Dict[str, Any]:






        performance_data = self.query_handler.execute_performance_query(
            start_date, end_date, route_types
        )
        

        carriers = {}
        for entry in performance_data:
            carrier = entry.get('carrier')
            if carrier not in carriers:
                carriers[carrier] = []
            carriers[carrier].append(entry)
        

        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            carrier_futures = {
                executor.submit(self._process_carrier_performance, carrier_entries): carrier
                for carrier, carrier_entries in carriers.items()
            }
            
            carrier_performance_summary = {}
            for future in concurrent.futures.as_completed(carrier_futures):
                carrier = carrier_futures[future]
                try:
                    performance_metrics = future.result()
                    carrier_performance_summary[carrier] = performance_metrics
                except Exception as e:
                    self.logger.error(f"Carrier processing failed: {e}")
        
        return {
            'total_records': len(performance_data),
            'date_range': {
                'start': start_date,
                'end': end_date
            },
            'carrier_performance': carrier_performance_summary
        }
    
    def export_analytics_report(self, analytics_data: Dict[str, Any], export_path: str = None):





        try:
            report = json.dumps(analytics_data, indent=2, default=str)
            
            if export_path:

                with open(export_path, 'w') as f:
                    f.write(report)
            
            return report
        except Exception as e:
            self.logger.error(f"Report export failed: {e}")
            return None


if __name__ == "__main__":
    processor = LogisticsAnalyticsProcessor()
    
    start = datetime.datetime.now() - datetime.timedelta(days=30)
    end = datetime.datetime.now()
    
    analytics = processor.analyze_shipping_performance(start, end)
    print(json.dumps(analytics, indent=2, default=str))
    

    processor.export_analytics_report(analytics, '/tmp/shipping_analytics_report.json')