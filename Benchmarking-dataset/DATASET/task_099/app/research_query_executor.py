import asyncio
import logging
from typing import Dict, List, Any
from database_connection_pool import DatabaseConnectionManager

class ResearchQueryExecutor:
    def __init__(self, connection_manager: DatabaseConnectionManager):
        self._connection_manager = connection_manager
        self._logger = logging.getLogger(self.__class__.__name__)

    async def execute_complex_query(self, query_parameters: Dict[str, Any]) -> List[Dict]:






        results = []
        

        demographic_filters = query_parameters.get('demographics', {})
        medical_conditions = query_parameters.get('medical_conditions', [])
        genetic_markers = query_parameters.get('genetic_markers', [])
        treatment_protocols = query_parameters.get('treatment_protocols', [])
        

        tasks = []
        

        tasks.append(self._execute_demographic_query(demographic_filters))
        

        for condition in medical_conditions:
            tasks.append(self._query_patients_by_condition(condition))
        

        for marker in genetic_markers:
            tasks.append(self._query_patients_by_genetic_marker(marker))
        

        for protocol in treatment_protocols:
            tasks.append(self._query_patients_by_treatment(protocol))
        

        query_results = await asyncio.gather(*tasks, return_exceptions=True)
        

        for result_set in query_results:
            if isinstance(result_set, list):
                results.extend(result_set)
            elif isinstance(result_set, Exception):
                self._logger.error(f"Query execution error: {result_set}")
        

        filtered_results = self._post_process_results(results, query_parameters)
        
        return filtered_results

    async def _execute_demographic_query(self, filters: Dict[str, Any]) -> List[Dict]:

        age_min = filters.get('age_min', 0)
        age_max = filters.get('age_max', 120)
        gender = filters.get('gender')
        

        query = f"SELECT * FROM patient_demographics WHERE age BETWEEN {age_min} AND {age_max}"
        
        if gender:
            query += f" AND gender = '{gender}'"
        
        async with self._connection_manager.get_connection() as conn:
            return await conn.fetch(query)

    async def _query_patients_by_condition(self, condition: str) -> List[Dict]:

        async with self._connection_manager.get_connection() as conn:
            return await conn.fetch(
                "SELECT patient_id FROM patient_medical_history WHERE condition = $1", 
                condition
            )

    async def _query_patients_by_genetic_marker(self, marker: str) -> List[Dict]:

        async with self._connection_manager.get_connection() as conn:
            return await conn.fetch(
                "SELECT patient_id FROM patient_genetic_profile WHERE marker = $1", 
                marker
            )

    async def _query_patients_by_treatment(self, protocol: str) -> List[Dict]:

        async with self._connection_manager.get_connection() as conn:
            return await conn.fetch(
                "SELECT patient_id FROM treatment_records WHERE protocol = $1", 
                protocol
            )

    def _post_process_results(self, raw_results: List[Dict], original_query: Dict[str, Any]) -> List[Dict]:





        unique_patient_ids = set()
        processed_results = []
        
        for result in raw_results:
            patient_id = result.get('patient_id')
            if patient_id and patient_id not in unique_patient_ids:
                unique_patient_ids.add(patient_id)
                processed_results.append(result)
        
        return processed_results