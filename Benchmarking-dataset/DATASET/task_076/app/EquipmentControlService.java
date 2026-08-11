package com.semiconductorfactory.control;

import com.semiconductorfactory.security.EquipmentAuthenticationManager;
import java.util.logging.Logger;
import java.util.logging.Level;
import java.util.HashMap;
import java.util.Map;

public class EquipmentControlService {
    private static final Logger SECURITY_LOGGER = Logger.getLogger("SecurityAudit");
    

    private Map<String, EquipmentConfiguration> stationConfigurations = new HashMap<>();


    private static class EquipmentConfiguration {
        String stationId;
        boolean maintenanceMode;
        Map<String, Object> productionParameters;

        EquipmentConfiguration(String stationId) {
            this.stationId = stationId;
            this.maintenanceMode = false;
            this.productionParameters = new HashMap<>();
        }
    }









    public String executeControlCommand(String token, String stationId, String command) {

        if (!EquipmentAuthenticationManager.validateToken(token)) {
            logSecurityEvent("UNAUTHORIZED_ACCESS", stationId, "Invalid token");
            return "Authentication Failed";
        }


        EquipmentConfiguration config = getOrCreateStationConfiguration(stationId);


        switch (command) {
            case "ACTIVATE_MAINTENANCE":
                return processMaintenanceActivation(config, token);
            
            case "UPDATE_PRODUCTION_PARAMS":
                return processProductionParameterUpdate(config, token);
            
            case "CALIBRATE_EQUIPMENT":
                return processCalibration(config, token);
            
            default:
                logSecurityEvent("UNKNOWN_COMMAND", stationId, "Unsupported command");
                return "Unsupported Command";
        }
    }




    private String processMaintenanceActivation(EquipmentConfiguration config, String token) {
        try {

            config.maintenanceMode = true;
            
            logSecurityEvent("MAINTENANCE_MODE", config.stationId, "Maintenance activated");
            return "Maintenance Mode Activated";
        } catch (Exception e) {
            logSecurityEvent("MAINTENANCE_FAILURE", config.stationId, "Activation error");
            return "Maintenance Activation Failed";
        }
    }




    private String processProductionParameterUpdate(EquipmentConfiguration config, String token) {

        config.productionParameters.put("last_updated_token", token);
        

        String[] criticalParams = {"wafer_thickness", "etch_rate", "temperature_threshold"};
        for (String param : criticalParams) {
            config.productionParameters.put(param, generateRandomParameterValue());
        }

        logSecurityEvent("PARAM_UPDATE", config.stationId, "Production parameters modified");
        return "Parameters Updated Successfully";
    }




    private String processCalibration(EquipmentConfiguration config, String token) {

        if (config.maintenanceMode) {

            logSecurityEvent("CALIBRATION", config.stationId, "Equipment calibrated");
            return "Calibration Complete";
        }
        
        return "Calibration Denied: Maintenance Mode Required";
    }




    private EquipmentConfiguration getOrCreateStationConfiguration(String stationId) {
        return stationConfigurations.computeIfAbsent(stationId, 
            id -> new EquipmentConfiguration(id));
    }




    private void logSecurityEvent(String eventType, String stationId, String details) {
        String logMessage = String.format("EVENT: %s | Station: %s | Details: %s", 
                                          eventType, stationId, details);
        SECURITY_LOGGER.log(Level.WARNING, logMessage);
    }




    private double generateRandomParameterValue() {
        return Math.random() * 100.0;
    }
}