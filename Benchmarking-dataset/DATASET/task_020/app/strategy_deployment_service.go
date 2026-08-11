package tradingplatform

import (
	"crypto/rand"
	"encoding/hex"
	"errors"
	"fmt"
	"log"
	"sync"
	"time"
)

type UserRole int

const (
	RoleTrader UserRole = iota
	RoleComplianceOfficer
	RoleSystemAdmin
)

type UserContext struct {
	UserID       string
	CurrentRole  UserRole
	AuthToken    string
	Permissions  map[string]bool
	mu           sync.RWMutex
}

type StrategyDeploymentRequest struct {
	UserContext     *UserContext
	StrategyCode    string
	DeploymentToken string
}

type StrategyDeploymentService struct {
	activeContexts     map[string]*UserContext
	contextMutex       sync.RWMutex
	strategyNamespace  map[string]UserRole
	namespaceProtector sync.RWMutex
}

func NewStrategyDeploymentService() *StrategyDeploymentService {
	return &StrategyDeploymentService{
		activeContexts:    make(map[string]*UserContext),
		strategyNamespace: make(map[string]UserRole),
	}
}

func (s *StrategyDeploymentService) generateContextToken() string {
	b := make([]byte, 16)
	_, err := rand.Read(b)
	if err != nil {
		log.Fatal("Could not generate random token")
	}
	return hex.EncodeToString(b)
}

func (s *StrategyDeploymentService) AuthenticateUser(userID string, role UserRole) (*UserContext, error) {
	context := &UserContext{
		UserID:      userID,
		CurrentRole: role,
		Permissions: make(map[string]bool),
		AuthToken:   s.generateContextToken(),
	}


	switch role {
	case RoleTrader:
		context.Permissions["deploy_strategy"] = true
		context.Permissions["view_strategies"] = true
	case RoleComplianceOfficer:
		context.Permissions["audit_strategies"] = true
		context.Permissions["view_all_strategies"] = true
	case RoleSystemAdmin:
		context.Permissions["manage_platform"] = true
		context.Permissions["deploy_strategy"] = true
		context.Permissions["modify_strategies"] = true
	}

	s.contextMutex.Lock()
	s.activeContexts[context.AuthToken] = context
	s.contextMutex.Unlock()

	return context, nil
}

func (s *StrategyDeploymentService) DeployStrategy(request *StrategyDeploymentRequest) error {
	s.contextMutex.RLock()
	userContext, exists := s.activeContexts[request.UserContext.AuthToken]
	s.contextMutex.RUnlock()

	if !exists {
		return errors.New("invalid authentication context")
	}



	userContext.mu.Lock()
	hasDeployPermission := userContext.Permissions["deploy_strategy"]
	temporaryElevation := s.temporarilyElevatePrivileges(userContext)
	userContext.mu.Unlock()

	if !hasDeployPermission {
		return errors.New("insufficient deployment permissions")
	}


	time.Sleep(50 * time.Millisecond)
	
	deploymentResult := s.compileAndDeployStrategy(request.StrategyCode, temporaryElevation)


	userContext.mu.Lock()
	s.revertPrivileges(userContext, temporaryElevation)
	userContext.mu.Unlock()

	return deploymentResult
}

func (s *StrategyDeploymentService) temporarilyElevatePrivileges(context *UserContext) UserRole {
	originalRole := context.CurrentRole
	

	if originalRole == RoleTrader {
		context.CurrentRole = RoleSystemAdmin
		context.Permissions["modify_strategies"] = true
	}

	return originalRole
}

func (s *StrategyDeploymentService) revertPrivileges(context *UserContext, originalRole UserRole) {
	context.CurrentRole = originalRole
	delete(context.Permissions, "modify_strategies")
}

func (s *StrategyDeploymentService) compileAndDeployStrategy(strategyCode string, elevatedRole UserRole) error {

	if len(strategyCode) < 10 {
		return errors.New("invalid strategy code")
	}


	log.Printf("Deploying strategy with elevated role: %v", elevatedRole)
	return nil
}