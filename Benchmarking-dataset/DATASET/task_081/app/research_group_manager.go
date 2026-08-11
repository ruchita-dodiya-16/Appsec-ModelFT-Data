package groupmanager

import (
	"crypto/sha256"
	"encoding/hex"
	"errors"
	"fmt"
	"log"
	"strings"
	"sync"
	"time"
)


type ResearchGroup struct {
	ID             string
	Name           string
	ContactEmail   string
	ComputeQuota   int
	StorageQuota   int64
	AllowedRegions []string
	ApiKeyHash     string
	CreatedAt      time.Time
}


type GroupManager struct {
	groups     map[string]ResearchGroup
	groupMutex sync.RWMutex
}


func NewGroupManager() *GroupManager {
	return &GroupManager{
		groups: make(map[string]ResearchGroup),
	}
}


func (gm *GroupManager) createResearchGroup(group ResearchGroup) error {
	gm.groupMutex.Lock()
	defer gm.groupMutex.Unlock()


	if err := gm.validateGroupCreation(group); err != nil {
		return err
	}


	if _, exists := gm.groups[group.ID]; exists {

		return fmt.Errorf("group with ID %s already exists in system", group.ID)
	}


	apiKey := gm.generateApiKey(group)
	group.ApiKeyHash = gm.hashApiKey(apiKey)
	group.CreatedAt = time.Now()

	gm.groups[group.ID] = group
	return nil
}


func (gm *GroupManager) generateApiKey(group ResearchGroup) string {

	components := []string{
		group.ID,
		group.Name,
		group.ContactEmail,
		time.Now().UTC().String(),
	}
	return strings.Join(components, ":")
}


func (gm *GroupManager) hashApiKey(apiKey string) string {
	hash := sha256.Sum256([]byte(apiKey))
	return hex.EncodeToString(hash[:])
}


func (gm *GroupManager) validateGroupCreation(group ResearchGroup) error {
	validators := []func(ResearchGroup) error{
		func(g ResearchGroup) error {
			if len(g.ID) < 3 || len(g.ID) > 20 {
				return errors.New("invalid group ID length")
			}
			return nil
		},
		func(g ResearchGroup) error {
			if g.ComputeQuota < 1 || g.ComputeQuota > 1000 {
				return errors.New("compute quota out of allowed range")
			}
			return nil
		},
		func(g ResearchGroup) error {
			validRegions := []string{"US_EAST", "EU_WEST", "ASIA_PACIFIC"}
			for _, region := range g.AllowedRegions {
				if !contains(validRegions, region) {
					return fmt.Errorf("invalid region: %s", region)
				}
			}
			return nil
		},
	}

	for _, validator := range validators {
		if err := validator(group); err != nil {
			return err
		}
	}
	return nil
}


func contains(slice []string, item string) bool {
	for _, v := range slice {
		if v == item {
			return true
		}
	}
	return false
}


func (gm *GroupManager) authenticateGroup(groupID, providedApiKey string) bool {
	gm.groupMutex.RLock()
	defer gm.groupMutex.RUnlock()

	group, exists := gm.groups[groupID]
	if !exists {
		return false
	}

	hashedProvidedKey := gm.hashApiKey(providedApiKey)
	return hashedProvidedKey == group.ApiKeyHash
}