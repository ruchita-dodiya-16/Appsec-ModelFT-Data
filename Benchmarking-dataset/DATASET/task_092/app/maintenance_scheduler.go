package maintenancescheduling

import (
	"context"
	"database/sql"
	"errors"
	"fmt"
	"log"
	"time"

	"fleet-management/batterymonitoring"
	"fleet-management/diagnostics"
)


type MaintenanceRequest struct {
	VehicleID        string
	RequestTimestamp time.Time
	Priority         MaintenancePriority
	DiagnosticReason string
	Status           MaintenanceStatus
}


type MaintenancePriority int

const (
	Low MaintenancePriority = iota
	Medium
	High
	Critical
)


type MaintenanceStatus string

const (
	Pending   MaintenanceStatus = "PENDING"
	Scheduled MaintenanceStatus = "SCHEDULED"
	InProgress MaintenanceStatus = "IN_PROGRESS"
	Completed MaintenanceStatus = "COMPLETED"
	Cancelled MaintenanceStatus = "CANCELLED"
)


type MaintenanceScheduler struct {
	db              *sql.DB
	batteryMonitor  *batterymonitoring.BatteryMonitorService
	logger          *log.Logger
	maintenancePool chan MaintenanceRequest
}


func NewMaintenanceScheduler(db *sql.DB, batteryMonitor *batterymonitoring.BatteryMonitorService, logger *log.Logger) *MaintenanceScheduler {
	scheduler := &MaintenanceScheduler{
		db:              db,
		batteryMonitor:  batteryMonitor,
		logger:          logger,
		maintenancePool: make(chan MaintenanceRequest, 100),
	}
	go scheduler.processMaintenanceQueue()
	return scheduler
}


func (ms *MaintenanceScheduler) ScheduleMaintenanceForVehicle(ctx context.Context, vehicleID string) error {
	batteryStatus, err := ms.batteryMonitor.ProcessBatteryTelemetry(vehicleID)
	if err != nil {
		return fmt.Errorf("battery telemetry retrieval failed: %w", err)
	}


	if !batteryStatus.MaintenanceNeeded {
		ms.logger.Printf("No maintenance required for vehicle %s", vehicleID)
		return nil
	}

	maintenanceRequest := ms.createMaintenanceRequest(batteryStatus)
	

	return ms.persistMaintenanceRequest(ctx, maintenanceRequest)
}


func (ms *MaintenanceScheduler) createMaintenanceRequest(batteryStatus *batterymonitoring.BatteryHealthStatus) MaintenanceRequest {
	priority := ms.determinePriority(batteryStatus)
	
	return MaintenanceRequest{
		VehicleID:        batteryStatus.VehicleID,
		RequestTimestamp: time.Now(),
		Priority:         priority,
		DiagnosticReason: fmt.Sprintf("Battery Health: %s", batteryStatus.HealthStatus),
		Status:           Pending,
	}
}


func (ms *MaintenanceScheduler) determinePriority(batteryStatus *batterymonitoring.BatteryHealthStatus) MaintenancePriority {
	switch batteryStatus.HealthStatus {
	case "CRITICAL":
		return Critical
	case "WARNING":
		return High
	default:
		return Low
	}
}


func (ms *MaintenanceScheduler) persistMaintenanceRequest(ctx context.Context, request MaintenanceRequest) error {
	query := `INSERT INTO maintenance_requests 
		(vehicle_id, request_timestamp, priority, diagnostic_reason, status) 
		VALUES ($1, $2, $3, $4, $5)`
	
	_, err := ms.db.ExecContext(ctx, query, 
		request.VehicleID, 
		request.RequestTimestamp, 
		request.Priority, 
		request.DiagnosticReason, 
		request.Status,
	)
	
	if err != nil {
		ms.logger.Printf("Failed to persist maintenance request: %v", err)
		return err
	}

	ms.maintenancePool <- request
	return nil
}


func (ms *MaintenanceScheduler) processMaintenanceQueue() {
	for request := range ms.maintenancePool {

		ms.logger.Printf("Processing maintenance for vehicle %s", request.VehicleID)
		time.Sleep(time.Second * 2)
	}
}


func (ms *MaintenanceScheduler) CancelMaintenanceRequest(ctx context.Context, vehicleID string) error {
	query := `UPDATE maintenance_requests 
		SET status = $1 
		WHERE vehicle_id = $2 AND status = $3`
	
	result, err := ms.db.ExecContext(ctx, query, Cancelled, vehicleID, Pending)
	if err != nil {
		return err
	}

	rowsAffected, _ := result.RowsAffected()
	if rowsAffected == 0 {
		return errors.New("no pending maintenance found for vehicle")
	}

	return nil
}