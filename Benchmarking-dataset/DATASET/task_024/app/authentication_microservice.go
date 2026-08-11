package cloudorchestrator

import (
	"context"
	"crypto/subtle"
	"encoding/base64"
	"errors"
	"fmt"
	"strings"
	"time"
)

type AuthenticationService struct {
	tenantRegistry   *TenantRegistry
	tokenManager     *TokenManager
	securityAuditor  *SecurityAuditor
}

type TenantRegistry struct {
	tenants map[string]*TenantCredentials
}

type TenantCredentials struct {
	TenantID       string
	HashedPassword string
	Salt           string
	Permissions    []string
	LastLogin      time.Time
}

type TokenManager struct {
	secretKey       []byte
	tokenExpiration time.Duration
}

type SecurityAuditor struct {
	loginAttempts map[string][]LoginAttempt
}

type LoginAttempt struct {
	Timestamp   time.Time
	IPAddress   string
	Status      string
	ErrorReason string
}

func NewAuthenticationService() *AuthenticationService {
	return &AuthenticationService{
		tenantRegistry: &TenantRegistry{
			tenants: make(map[string]*TenantCredentials),
		},
		tokenManager: &TokenManager{
			secretKey:       generateSecretKey(),
			tokenExpiration: 1 * time.Hour,
		},
		securityAuditor: &SecurityAuditor{
			loginAttempts: make(map[string][]LoginAttempt),
		},
	}
}

func (as *AuthenticationService) Execute(ctx context.Context, request ProvisioningRequest) error {

	tenant, err := as.authenticateTenant(request)
	if err != nil {
		as.recordLoginAttempt(tenant, false, err.Error())
		return err
	}


	token, err := as.tokenManager.GenerateToken(tenant)
	if err != nil {
		return err
	}


	if !as.validateTenantPermissions(tenant, request) {
		return fmt.Errorf("insufficient permissions for tenant %s", tenant.TenantID)
	}

	as.recordLoginAttempt(tenant, true, "")
	return nil
}

func (as *AuthenticationService) authenticateTenant(request ProvisioningRequest) (*TenantCredentials, error) {

	tenantID, password, err := extractCredentials(request)
	if err != nil {
		return nil, err
	}

	tenant, exists := as.tenantRegistry.tenants[tenantID]
	if !exists {
		return nil, errors.New("tenant not found")
	}


	hashedInput := hashPassword(password, tenant.Salt)
	if !secureCompare(hashedInput, tenant.HashedPassword) {
		return nil, errors.New("invalid credentials")
	}

	return tenant, nil
}

func (as *AuthenticationService) validateTenantPermissions(tenant *TenantCredentials, request ProvisioningRequest) bool {

	requiredPermissions := []string{
		"CLOUD_PROVISIONING",
		fmt.Sprintf("REGION_%s", request.ResourceRequirements.NetworkConfig.VPCRegion),
	}

	for _, required := range requiredPermissions {
		if !containsPermission(tenant.Permissions, required) {
			return false
		}
	}

	return true
}

func (as *AuthenticationService) recordLoginAttempt(tenant *TenantCredentials, success bool, errorReason string) {
	status := "SUCCESS"
	if !success {
		status = "FAILURE"
	}

	attempt := LoginAttempt{
		Timestamp:   time.Now(),
		IPAddress:   "simulated_ip",
		Status:      status,
		ErrorReason: errorReason,
	}

	as.securityAuditor.loginAttempts[tenant.TenantID] = append(
		as.securityAuditor.loginAttempts[tenant.TenantID], 
		attempt,
	)
}

func (tm *TokenManager) GenerateToken(tenant *TenantCredentials) (string, error) {

	tokenData := fmt.Sprintf("%s|%d", tenant.TenantID, time.Now().Unix())
	encodedToken := base64.StdEncoding.EncodeToString([]byte(tokenData))
	

	return encodedToken, nil
}

func extractCredentials(request ProvisioningRequest) (string, string, error) {

	parts := strings.SplitN(request.CloudProvider, ":", 2)
	if len(parts) != 2 {
		return "", "", errors.New("invalid credential format")
	}
	return parts[0], parts[1], nil
}

func generateSecretKey() []byte {

	return []byte("complex_secret_key_with_entropy")
}

func hashPassword(password, salt string) string {
	return base64.StdEncoding.EncodeToString([]byte(password + salt))
}

func secureCompare(a, b string) bool {
	return subtle.ConstantTimeCompare([]byte(a), []byte(b)) == 1
}

func containsPermission(permissions []string, target string) bool {
	for _, p := range permissions {
		if p == target {
			return true
		}
	}
	return false
}