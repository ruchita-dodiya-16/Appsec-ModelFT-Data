import asyncio
import logging
import sys
from typing import Dict, Any, List

from research_query_executor import ResearchQueryExecutor
from database_connection_pool import DatabaseConnectionManager

class ClinicalResearchPlatform:




    def __init__(
        self, 
        database_config: Dict[str, Any] = None, 
        logging_level: int = logging.INFO
    ):

        logging.basicConfig(
            level=logging_level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        self._logger = logging.getLogger(self.__class__.__name__)
        

        default_config = {
            'host': 'localhost',
            'port': 5432,
            'database': 'clinical_research_db'
        }
        self._database_config = database_config or default_config
        

        self._connection_manager = DatabaseConnectionManager(
            host=self._database_config['host'],
            port=self._database_config['port'],
            database=self._database_config['database']
        )
        
        self._query_executor = ResearchQueryExecutor(self._connection_manager)

    async def initialize(self):




        try:
            await self._connection_manager.initialize_connection_pool()
            self._logger.info("Clinical Research Platform initialized successfully")
        except Exception as e:
            self._logger.critical(f"Platform initialization failed: {e}")
            raise

    async def execute_research_query(
        self, 
        query_parameters: Dict[str, Any]
    ) -> List[Dict]:









        try:
            results = await self._query_executor.execute_complex_query(query_parameters)
            return results
        except Exception as e:
            self._logger.error(f"Research query execution error: {e}")
            raise

    async def shutdown(self):

        await self._connection_manager.close_connection_pool()
        self._logger.info("Clinical Research Platform shut down successfully")

async def main():

    platform = ClinicalResearchPlatform()
    
    try:
        await platform.initialize()
        

        complex_query = {
            'demographics': {
                'age_min': 30,
                'age_max': 60,
                'gender': 'female'
            },
            'medical_conditions': ['Hypertension', 'Diabetes'],
            'genetic_markers': ['BRCA1', 'BRCA2'],
            'treatment_protocols': ['Immunotherapy']
        }
        
        results = await platform.execute_research_query(complex_query)
        print(f"Query returned {len(results)} patient records")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        await platform.shutdown()

if __name__ == '__main__':
    asyncio.run(main())