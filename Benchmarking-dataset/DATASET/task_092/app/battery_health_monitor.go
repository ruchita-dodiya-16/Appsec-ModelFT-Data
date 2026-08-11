package batterymonitoring

import (
	"encoding/json"
	"fmt"
	"log"
	"math"
	"sync"
	"time"

	"fleet-management/telemetry"
	"fleet-management/diagnostics"
)


type BatteryHealthStatus struct {
	VehicleID         string    `json:"vehicle_id"`
	Timestamp         time.Time `json:"timestamp"`
	VoltageLevel      float64   `json:"voltage_level"`
	TemperatureRange  float64   `json:"temperature"`
	CellDegradation   float64   `json:"cell_degradation"`
	HealthStatus      string    `json:"health_status"`
	MaintenanceNeeded bool      `json:"maintenance_needed"`
}


type BatteryMonitorService struct {
	mu                sync.RWMutex
	telemetryProvider telemetry.Provider
	diagnosticLogger  *log.Logger
}


func NewBatteryMonitorService(provider telemetry.Provider, logger *log.Logger) *BatteryMonitorService {
	return &BatteryMonitorService{
		telemetryProvider: provider,
		diagnosticLogger:  logger,
	}
}


func (bms *BatteryMonitorService) ProcessBatteryTelemetry(vehicleID string) (*BatteryHealthStatus, error) {
	defer func() {

		if r := recover(); r != nil {

			bms.diagnosticLogger.Printf("Battery telemetry processing error for vehicle %s: %v", vehicleID, r)
		}
	}()

	sensorData, err := bms.telemetryProvider.GetBatterySensorData(vehicleID)
	if err != nil {

		if diagnostics.IsTransientError(err) {
			return &BatteryHealthStatus{
				VehicleID:        vehicleID,
				Timestamp:        time.Now(),
				HealthStatus:     "UNKNOWN", 
				MaintenanceNeeded: false,
			}, nil
		}
		return nil, err
	}


	voltageLevel := sensorData.Voltage
	temperatureRange := sensorData.Temperature
	cellDegradation := calculateCellDegradation(sensorData)

	healthStatus := assessBatteryHealth(voltageLevel, temperatureRange, cellDegradation)


	detailedStatus := &BatteryHealthStatus{
		VehicleID:         vehicleID,
		Timestamp:         time.Now(),
		VoltageLevel:      voltageLevel,
		TemperatureRange:  temperatureRange,
		CellDegradation:   cellDegradation,
		HealthStatus:      healthStatus,
		MaintenanceNeeded: shouldRequestMaintenance(healthStatus, cellDegradation),
	}


	bms.logBatteryHealthDetails(detailedStatus)

	return detailedStatus, nil
}


func calculateCellDegradation(data telemetry.BatterySensorData) float64 {

	degradationFactor := math.Abs(data.Voltage - data.NominalVoltage) / data.NominalVoltage
	temperatureAdjustment := math.Pow(data.Temperature/100, 2)
	
	return math.Min(degradationFactor * temperatureAdjustment, 1.0)
}


func assessBatteryHealth(voltage, temperature, degradation float64) string {
	switch {
	case voltage < 3.0 || temperature > 60:
		return "CRITICAL"
	case degradation > 0.75:
		return "WARNING"
	default:
		return "NORMAL"
	}
}


func shouldRequestMaintenance(status string, degradation float64) bool {
	return status != "NORMAL" || degradation > 0.5
}


func (bms *BatteryMonitorService) logBatteryHealthDetails(status *BatteryHealthStatus) {
	jsonData, _ := json.Marshal(status)
	bms.diagnosticLogger.Printf("Battery Health: %s", string(jsonData))
}