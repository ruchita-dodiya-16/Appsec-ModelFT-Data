package com.semiconductorfactory.simulator;

import com.semiconductorfactory.security.EquipmentAuthenticationManager;
import com.semiconductorfactory.control.EquipmentControlService;

import java.util.ArrayList;
import java.util.List;

public class SemiconductorFactorySimulator {
    private static final List<String> STATION_IDS = new ArrayList<>() {{
        add("LITHO_STATION_01");
        add("ETCHING_STATION_02");
        add("INSPECTION_STATION_03");
    }};

    public static void main(String[] args) {
        EquipmentControlService controlService = new EquipmentControlService();


        for (String stationId : STATION_IDS) {

            String authToken = EquipmentAuthenticationManager.generateAuthToken(stationId);
            

            String[] commands = {
                "ACTIVATE_MAINTENANCE", 
                "UPDATE_PRODUCTION_PARAMS", 
                "CALIBRATE_EQUIPMENT"
            };

            for (String command : commands) {
                String result = controlService.executeControlCommand(authToken, stationId, command);
                System.out.println(String.format(
                    "Station: %s | Command: %s | Result: %s", 
                    stationId, command, result
                ));
            }
        }
    }
}