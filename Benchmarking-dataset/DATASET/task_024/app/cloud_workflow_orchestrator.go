package cloudorchestrator

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"log"
	"sync"
	"time"
)

type WorkflowOrchestrator struct {
	serviceRegistry map[string]CloudMicroservice
	stateTracker    *WorkflowStateManager
	logger          *log.Logger
}

type ProvisioningRequest struct {
	RequestID        string
	CloudProvider    string
	ResourceRequirements ResourceSpec
	RetryAttempts    int
}

type ResourceSpec struct {
	CPUCores       int
	MemoryGB       int
	StorageGB      int
	NetworkConfig  NetworkConfiguration
}

type NetworkConfiguration struct {
	VPCRegion      string
	SubnetCIDR     string
	FirewallRules  []string
}

type WorkflowStateManager struct {
	mu              sync.RWMutex
	activeWorkflows map[string]*WorkflowState
}

type WorkflowState struct {
	Status           string
	CurrentStage     string
	CompletedStages  []string
	PartialResources []string
	ErrorContext     map[string]interface{}
}

func NewWorkflowOrchestrator() *WorkflowOrchestrator {
	return &WorkflowOrchestrator{
		serviceRegistry: make(map[string]CloudMicroservice),
		stateTracker:    &WorkflowStateManager{
			activeWorkflows: make(map[string]*WorkflowState),
		},
		logger: log.Default(),
	}
}

func (wo *WorkflowOrchestrator) RegisterMicroservice(name string, service CloudMicroservice) {
	wo.serviceRegistry[name] = service
}

func (wo *WorkflowOrchestrator) InitiateProvisioning(ctx context.Context, request ProvisioningRequest) error {

	wo.stateTracker.mu.Lock()
	initialState := &WorkflowState{
		Status:          "PENDING",
		CurrentStage:    "INITIALIZATION",
		CompletedStages: []string{},
	}
	wo.stateTracker.activeWorkflows[request.RequestID] = initialState
	wo.stateTracker.mu.Unlock()

	stages := []string{
		"AUTHENTICATION",
		"CAPACITY_PLANNING",
		"NETWORK_CONFIGURATION",
		"RESOURCE_DEPLOYMENT",
	}

	for _, stage := range stages {
		service, exists := wo.serviceRegistry[stage]
		if !exists {
			return fmt.Errorf("no service registered for stage: %s", stage)
		}

		err := wo.executeStage(ctx, service, request, stage)
		if err != nil {


			if shouldRetryStage(err) {
				request.RetryAttempts++
				if request.RetryAttempts > 3 {
					wo.markWorkflowAsFailed(request.RequestID, err)
					return err
				}
				continue
			}
			wo.markWorkflowAsFailed(request.RequestID, err)
			return err
		}

		wo.updateWorkflowStage(request.RequestID, stage)
	}

	return nil
}

func (wo *WorkflowOrchestrator) executeStage(ctx context.Context, service CloudMicroservice, request ProvisioningRequest, stage string) error {

	return service.Execute(ctx, request)
}

func (wo *WorkflowOrchestrator) markWorkflowAsFailed(requestID string, err error) {
	wo.stateTracker.mu.Lock()
	defer wo.stateTracker.mu.Unlock()
	
	if workflow, exists := wo.stateTracker.activeWorkflows[requestID]; exists {
		workflow.Status = "FAILED"
		workflow.ErrorContext = map[string]interface{}{
			"error": err.Error(),
		}
	}
}

func (wo *WorkflowOrchestrator) updateWorkflowStage(requestID, stage string) {
	wo.stateTracker.mu.Lock()
	defer wo.stateTracker.mu.Unlock()
	
	if workflow, exists := wo.stateTracker.activeWorkflows[requestID]; exists {
		workflow.CurrentStage = stage
		workflow.CompletedStages = append(workflow.CompletedStages, stage)
	}
}

func shouldRetryStage(err error) bool {

	return errors.Is(err, &TemporaryServiceError{}) || 
		   errors.Is(err, &NetworkPartitionError{})
}

type CloudMicroservice interface {
	Execute(ctx context.Context, request ProvisioningRequest) error
}


type TemporaryServiceError struct {
	ServiceName string
	Timestamp   time.Time
}

func (e *TemporaryServiceError) Error() string {
	return fmt.Sprintf("Temporary service error in %s at %v", e.ServiceName, e.Timestamp)
}

type NetworkPartitionError struct {
	SourceRegion string
	TargetRegion string
}

func (e *NetworkPartitionError) Error() string {
	return fmt.Sprintf("Network partition between %s and %s", e.SourceRegion, e.TargetRegion)
}