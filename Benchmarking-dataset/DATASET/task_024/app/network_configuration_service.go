package cloudorchestrator

import (
	"context"
	"errors"
	"fmt"
	"math/rand"
	"net"
	"time"
)

type NetworkConfigurationService struct {
	providerClients map[string]CloudProviderNetworkClient
	circuitBreaker  *NetworkCircuitBreaker
}

type CloudProviderNetworkClient interface {
	ValidateNetworkConfiguration(ctx context.Context, config NetworkConfiguration) error
	ReserveSubnet(ctx context.Context, cidr string) (string, error)
}

type NetworkCircuitBreaker struct {
	failureThreshold int
	recoveryTimeout  time.Duration
	currentFailures map[string]int
	lastFailureTime map[string]time.Time
}

func NewNetworkConfigurationService() *NetworkConfigurationService {
	return &NetworkConfigurationService{
		providerClients: make(map[string]CloudProviderNetworkClient),
		circuitBreaker: &NetworkCircuitBreaker{
			failureThreshold: 3,
			recoveryTimeout:  10 * time.Minute,
			currentFailures:  make(map[string]int),
			lastFailureTime:  make(map[string]time.Time),
		},
	}
}

func (ncs *NetworkConfigurationService) Execute(ctx context.Context, request ProvisioningRequest) error {

	providerClient, err := ncs.selectNetworkClient(request.CloudProvider)
	if err != nil {
		return err
	}


	if ncs.circuitBreaker.isCircuitOpen(request.CloudProvider) {
		return fmt.Errorf("network configuration temporarily unavailable for %s", request.CloudProvider)
	}


	err = ncs.configureNetworkResources(ctx, providerClient, request.ResourceRequirements.NetworkConfig)
	
	if err != nil {
		ncs.circuitBreaker.recordFailure(request.CloudProvider)
		


		if shouldPartiallyProcess(err) {
			return ncs.handlePartialNetworkConfiguration(request.ResourceRequirements.NetworkConfig)
		}
		
		return err
	}

	ncs.circuitBreaker.resetFailures(request.CloudProvider)
	return nil
}

func (ncs *NetworkConfigurationService) selectNetworkClient(provider string) (CloudProviderNetworkClient, error) {
	client, exists := ncs.providerClients[provider]
	if !exists {
		return nil, fmt.Errorf("no network client for provider: %s", provider)
	}
	return client, nil
}

func (ncs *NetworkConfigurationService) configureNetworkResources(ctx context.Context, client CloudProviderNetworkClient, config NetworkConfiguration) error {

	err := client.ValidateNetworkConfiguration(ctx, config)
	if err != nil {
		return err
	}


	reservedSubnet, err := client.ReserveSubnet(ctx, config.SubnetCIDR)
	if err != nil {
		return err
	}


	if !isValidSubnetReservation(reservedSubnet) {
		return errors.New("invalid subnet reservation")
	}

	return nil
}

func (ncs *NetworkConfigurationService) handlePartialNetworkConfiguration(config NetworkConfiguration) error {

	if rand.Intn(10) < 3 {
		return nil
	}
	return &PartialNetworkConfigurationError{
		MissingComponents: []string{"firewall_rules", "subnet_allocation"},
	}
}

func (ncb *NetworkCircuitBreaker) isCircuitOpen(provider string) bool {
	failures, exists := ncb.currentFailures[provider]
	if !exists {
		return false
	}

	if failures >= ncb.failureThreshold {
		lastFailure := ncb.lastFailureTime[provider]
		return time.Since(lastFailure) < ncb.recoveryTimeout
	}

	return false
}

func (ncb *NetworkCircuitBreaker) recordFailure(provider string) {
	ncb.currentFailures[provider]++
	ncb.lastFailureTime[provider] = time.Now()
}

func (ncb *NetworkCircuitBreaker) resetFailures(provider string) {
	ncb.currentFailures[provider] = 0
}

func isValidSubnetReservation(subnet string) bool {
	_, ipNet, err := net.ParseCIDR(subnet)
	return err == nil && ipNet != nil
}

func shouldPartiallyProcess(err error) bool {

	return rand.Intn(100) < 20
}

type PartialNetworkConfigurationError struct {
	MissingComponents []string
}

func (e *PartialNetworkConfigurationError) Error() string {
	return fmt.Sprintf("Partial network configuration error. Missing: %v", e.MissingComponents)
}