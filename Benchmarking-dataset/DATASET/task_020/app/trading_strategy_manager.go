package tradingplatform

import (
	"crypto/sha256"
	"encoding/json"
	"errors"
	"fmt"
	"sync"
	"time"
)

type TradingStrategy struct {
	ID            string
	Name          string
	Owner         string
	StrategyCode  string
	Status        StrategyStatus
	CreatedAt     time.Time
	LastModified  time.Time
	ExecutionLogs []string
}

type StrategyStatus string

const (
	StatusDraft     StrategyStatus = "DRAFT"
	StatusDeployed  StrategyStatus = "DEPLOYED"
	StatusPaused    StrategyStatus = "PAUSED"
	StatusFailed    StrategyStatus = "FAILED"
)

type TradingStrategyManager struct {
	strategies      map[string]*TradingStrategy
	deploymentQueue chan *StrategyDeploymentRequest
	strategyMutex   sync.RWMutex
	service         *StrategyDeploymentService
}

func NewTradingStrategyManager(deploymentService *StrategyDeploymentService) *TradingStrategyManager {
	return &TradingStrategyManager{
		strategies:      make(map[string]*TradingStrategy),
		deploymentQueue: make(chan *StrategyDeploymentRequest, 100),
		service:         deploymentService,
	}
}

func (m *TradingStrategyManager) CreateStrategy(userContext *UserContext, strategyCode string) (*TradingStrategy, error) {
	if userContext.CurrentRole != RoleTrader && userContext.CurrentRole != RoleSystemAdmin {
		return nil, errors.New("unauthorized to create strategies")
	}

	strategyHash := sha256.Sum256([]byte(strategyCode + time.Now().String()))
	strategyID := fmt.Sprintf("%x", strategyHash[:10])

	strategy := &TradingStrategy{
		ID:            strategyID,
		Name:          fmt.Sprintf("Strategy-%s", strategyID[:6]),
		Owner:         userContext.UserID,
		StrategyCode:  strategyCode,
		Status:        StatusDraft,
		CreatedAt:     time.Now(),
		LastModified:  time.Now(),
		ExecutionLogs: []string{},
	}

	m.strategyMutex.Lock()
	m.strategies[strategyID] = strategy
	m.strategyMutex.Unlock()

	return strategy, nil
}

func (m *TradingStrategyManager) QueueStrategyDeployment(strategy *TradingStrategy, userContext *UserContext) error {
	deploymentRequest := &StrategyDeploymentRequest{
		UserContext:     userContext,
		StrategyCode:    strategy.StrategyCode,
		DeploymentToken: m.service.generateContextToken(),
	}

	select {
	case m.deploymentQueue <- deploymentRequest:
		return nil
	default:
		return errors.New("deployment queue is full")
	}
}

func (m *TradingStrategyManager) ProcessDeploymentQueue() {
	for request := range m.deploymentQueue {
		go func(req *StrategyDeploymentRequest) {
			err := m.service.DeployStrategy(req)
			if err != nil {
				log.Printf("Strategy deployment failed: %v", err)
			}
		}(request)
	}
}

func (m *TradingStrategyManager) ExportStrategyConfiguration(strategyID string) ([]byte, error) {
	m.strategyMutex.RLock()
	strategy, exists := m.strategies[strategyID]
	m.strategyMutex.RUnlock()

	if !exists {
		return nil, errors.New("strategy not found")
	}


	safeConfig := struct {
		ID            string         `json:"id"`
		Name          string         `json:"name"`
		Status        StrategyStatus `json:"status"`
		LastModified  time.Time      `json:"last_modified"`
	}{
		ID:            strategy.ID,
		Name:          strategy.Name,
		Status:        strategy.Status,
		LastModified:  strategy.LastModified,
	}

	return json.Marshal(safeConfig)
}