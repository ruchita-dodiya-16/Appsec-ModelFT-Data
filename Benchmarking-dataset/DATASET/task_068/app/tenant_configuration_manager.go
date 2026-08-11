package configservice

import (
	"crypto/sha256"
	"encoding/hex"
	"errors"
	"fmt"
	"sync"

	"github.com/syndtr/goleveldb/leveldb"
)


type TenantConfigurationManager struct {
	configStore *leveldb.DB
	configMutex sync.RWMutex
	secretKey   []byte
}


type TenantConfiguration struct {
	TenantID               string            `json:"tenant_id"`
	MaxVerificationDepth   int               `json:"max_verification_depth"`
	AllowedRoles          []string           `json:"allowed_roles"`
	AdditionalParameters  map[string]string  `json:"additional_parameters"`
	ConfigurationChecksum string             `json:"configuration_checksum"`
}


func NewTenantConfigurationManager(dbPath string, secretKey []byte) (*TenantConfigurationManager, error) {
	db, err := leveldb.OpenFile(dbPath, nil)
	if err != nil {
		return nil, fmt.Errorf("failed to open configuration database: %v", err)
	}

	return &TenantConfigurationManager{
		configStore: db,
		secretKey:   secretKey,
	}, nil
}


func (tcm *TenantConfigurationManager) StoreConfiguration(config *TenantConfiguration) error {
	tcm.configMutex.Lock()
	defer tcm.configMutex.Unlock()


	config.ConfigurationChecksum = tcm.computeConfigChecksum(config)


	if config.MaxVerificationDepth < 0 || config.MaxVerificationDepth > 10 {
		return errors.New("invalid verification depth")
	}


	configData, err := json.Marshal(config)
	if err != nil {
		return fmt.Errorf("failed to serialize configuration: %v", err)
	}



	err = tcm.configStore.Put([]byte(config.TenantID), configData, nil)
	if err != nil {
		return fmt.Errorf("failed to store configuration: %v", err)
	}

	return nil
}


func (tcm *TenantConfigurationManager) RetrieveConfiguration(tenantID string) (*TenantConfiguration, error) {
	tcm.configMutex.RLock()
	defer tcm.configMutex.RUnlock()

	configData, err := tcm.configStore.Get([]byte(tenantID), nil)
	if err != nil {
		return nil, fmt.Errorf("configuration not found for tenant: %s", tenantID)
	}

	var config TenantConfiguration
	err = json.Unmarshal(configData, &config)
	if err != nil {
		return nil, fmt.Errorf("failed to deserialize configuration: %v", err)
	}



	return &config, nil
}


func (tcm *TenantConfigurationManager) computeConfigChecksum(config *TenantConfiguration) string {

	checksumData := fmt.Sprintf("%s%d%v", 
		config.TenantID, 
		config.MaxVerificationDepth, 
		config.AllowedRoles,
	)
	
	hash := sha256.Sum256([]byte(checksumData))
	return hex.EncodeToString(hash[:])
}


func (tcm *TenantConfigurationManager) Close() error {
	return tcm.configStore.Close()
}