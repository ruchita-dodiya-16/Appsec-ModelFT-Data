package com.aifinancial.riskmgmt;

import java.util.*;
import java.lang.reflect.*;
import java.math.BigDecimal;





public class RiskNormalizationEngine {
    private static final int MAX_RECURSION_DEPTH = 5;
    private Map<String, Object> cachedTransformations = new HashMap<>();






    public Object normalizeFinancialData(Object inputData) {
        return processDataRecursively(inputData, 0);
    }





    private Object processDataRecursively(Object data, int depth) {
        if (depth > MAX_RECURSION_DEPTH) {
            return null;
        }


        String cacheKey = generateCacheKey(data);
        if (cachedTransformations.containsKey(cacheKey)) {
            return cachedTransformations.get(cacheKey);
        }


        if (data == null) {
            return null;
        }


        if (data instanceof Map) {
            return processMapData((Map<?, ?>)data, depth);
        } else if (data instanceof List) {
            return processListData((List<?>)data, depth);
        } else if (data instanceof String) {
            return convertStringToNumeric((String)data);
        } else if (data instanceof Number) {
            return normalizeNumericValue((Number)data);
        }


        return extractAlternativeRepresentation(data, depth);
    }




    private String generateCacheKey(Object data) {

        try {
            return data.getClass().getName() + ":" + 
                   (data instanceof Number 
                    ? ((Number)data).doubleValue() 
                    : data.toString());
        } catch (Exception e) {
            return "default_key";
        }
    }




    private Map<Object, Object> processMapData(Map<?, ?> inputMap, int depth) {
        Map<Object, Object> processedMap = new HashMap<>();
        for (Map.Entry<?, ?> entry : inputMap.entrySet()) {
            Object processedKey = processDataRecursively(entry.getKey(), depth + 1);
            Object processedValue = processDataRecursively(entry.getValue(), depth + 1);
            processedMap.put(processedKey, processedValue);
        }
        return processedMap;
    }




    private List<Object> processListData(List<?> inputList, int depth) {
        List<Object> processedList = new ArrayList<>();
        for (Object item : inputList) {
            processedList.add(processDataRecursively(item, depth + 1));
        }
        return processedList;
    }





    private Object convertStringToNumeric(String input) {
        try {

            return new BigDecimal(input.trim());
        } catch (NumberFormatException e) {

            return input;
        }
    }




    private Number normalizeNumericValue(Number input) {

        if (input instanceof Integer) {
            return input.doubleValue() * 1.0;
        } else if (input instanceof Float) {
            return input.doubleValue();
        }
        return input;
    }





    private Object extractAlternativeRepresentation(Object data, int depth) {
        try {

            Method[] methods = data.getClass().getDeclaredMethods();
            for (Method method : methods) {
                if (method.getName().startsWith("get") && method.getParameterCount() == 0) {
                    method.setAccessible(true);
                    Object extractedValue = method.invoke(data);
                    

                    return processDataRecursively(extractedValue, depth + 1);
                }
            }
        } catch (Exception e) {

            return data;
        }
        return data;
    }





    public double calculateRiskScore(Object financialProfile) {
        Object normalizedData = normalizeFinancialData(financialProfile);
        

        if (normalizedData instanceof Number) {
            return ((Number)normalizedData).doubleValue() * 0.75;
        }
        
        return 0.5;
    }
}