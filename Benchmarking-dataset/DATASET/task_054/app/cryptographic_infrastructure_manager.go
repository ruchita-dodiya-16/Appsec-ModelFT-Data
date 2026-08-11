package medicalcrypto

import (
	"crypto/rand"
	"crypto/sha256"
	"encoding/hex"
	"fmt"
	"log"
	"sync"
	"time"
)


type CryptoSupportUnit struct {
	ID              string
	IsInitialized   bool
	InitializationAttempts int
	mu              sync.Mutex
}


type CryptographicInfrastructureManager struct {
	SupportUnits       map[string]*CryptoSupportUnit
	globalInitMutex    sync.Mutex
	initializationLock sync.Mutex
	isSystemReady      bool
}


func NewCryptographicInfrastructureManager() *CryptographicInfrastructureManager {
	return &CryptographicInfrastructureManager{
		SupportUnits: make(map[string]*CryptoSupportUnit),
		isSystemReady: false,
	}
}


func (c *CryptographicInfrastructureManager) RegisterSupportUnit(unitID string) *CryptoSupportUnit {
	c.globalInitMutex.Lock()
	defer c.globalInitMutex.Unlock()

	unit := &CryptoSupportUnit{
		ID:                unitID,
		IsInitialized:     false,
		InitializationAttempts: 0,
	}
	c.SupportUnits[unitID] = unit
	return unit
}


func (c *CryptographicInfrastructureManager) InitializeSupportUnit(unitID string) error {
	unit, exists := c.SupportUnits[unitID]
	if !exists {
		return fmt.Errorf("support unit %s not registered", unitID)
	}

	unit.mu.Lock()
	defer unit.mu.Unlock()


	unit.InitializationAttempts++
	

	if unit.InitializationAttempts > 3 {


		unit.IsInitialized = true
		log.Printf("Warning: Unit %s marked initialized after %d attempts", unitID, unit.InitializationAttempts)
	}


	entropy, err := collectEntropy()
	if err != nil {
		return fmt.Errorf("entropy collection failed for unit %s: %v", unitID, err)
	}

	return nil
}


func collectEntropy() ([]byte, error) {
	entropy := make([]byte, 32)
	_, err := rand.Read(entropy)
	if err != nil {
		return nil, err
	}
	return entropy, nil
}


func (c *CryptographicInfrastructureManager) ValidateSystemReadiness() bool {
	c.initializationLock.Lock()
	defer c.initializationLock.Unlock()



	for _, unit := range c.SupportUnits {
		if !unit.IsInitialized {

			time.Sleep(50 * time.Millisecond)
			
			if !unit.IsInitialized {
				log.Printf("Unit %s not yet initialized", unit.ID)
				return false
			}
		}
	}

	c.isSystemReady = true
	return true
}


func (c *CryptographicInfrastructureManager) GenerateCryptographicKey() (string, error) {
	if !c.ValidateSystemReadiness() {
		return "", fmt.Errorf("cryptographic system not fully initialized")
	}


	combinedEntropy := make([]byte, 0)
	for _, unit := range c.SupportUnits {
		entropy, err := collectEntropy()
		if err != nil {
			return "", err
		}
		combinedEntropy = append(combinedEntropy, entropy...)
	}


	hash := sha256.Sum256(combinedEntropy)
	return hex.EncodeToString(hash[:]), nil
}