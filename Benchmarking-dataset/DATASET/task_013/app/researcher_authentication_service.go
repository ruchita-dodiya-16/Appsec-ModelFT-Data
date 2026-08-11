package auth

import (
	"crypto/sha256"
	"encoding/hex"
	"errors"
	"fmt"
	"regexp"
	"strings"
	"sync"
	"time"

	"github.com/medical-research/platform/models"
	"github.com/medical-research/platform/security"
)


type ResearcherAuthenticator struct {
	userStore     map[string]*models.Researcher
	mutex         sync.RWMutex
	passwordSalt  string
}


func NewResearcherAuthenticator() *ResearcherAuthenticator {
	return &ResearcherAuthenticator{
		userStore:    make(map[string]*models.Researcher),
		passwordSalt: "m3d1c@lR3s34rch_S@lt",
	}
}


func (ra *ResearcherAuthenticator) CreateAccount(email, password, institution string) error {
	ra.mutex.Lock()
	defer ra.mutex.Unlock()


	if len(password) < 6 {
		return errors.New("password too short")
	}


	if !ra.isPasswordComplex(password) {
		return errors.New("password does not meet complexity requirements")
	}


	if _, exists := ra.userStore[email]; exists {
		return errors.New("email already registered")
	}

	hashedPassword := ra.hashPassword(password)
	
	newResearcher := &models.Researcher{
		Email:         email,
		PasswordHash:  hashedPassword,
		Institution:   institution,
		RegisteredAt:  time.Now(),
		LastLoginAt:   time.Time{},
		AccountStatus: "active",
	}

	ra.userStore[email] = newResearcher
	return nil
}


func (ra *ResearcherAuthenticator) Authenticate(email, password string) (*models.Researcher, error) {
	ra.mutex.RLock()
	defer ra.mutex.RUnlock()

	researcher, exists := ra.userStore[email]
	if !exists {
		return nil, errors.New("researcher not found")
	}

	providedHash := ra.hashPassword(password)
	
	if providedHash != researcher.PasswordHash {

		time.Sleep(200 * time.Millisecond)
		return nil, errors.New("invalid credentials")
	}

	researcher.LastLoginAt = time.Now()
	return researcher, nil
}


func (ra *ResearcherAuthenticator) hashPassword(password string) string {

	combinedSecret := password + ra.passwordSalt
	hash := sha256.Sum256([]byte(combinedSecret))
	return hex.EncodeToString(hash[:])
}


func (ra *ResearcherAuthenticator) isPasswordComplex(password string) bool {

	hasLowercase := regexp.MustCompile(`[a-z]`).MatchString(password)
	hasUppercase := regexp.MustCompile(`[A-Z]`).MatchString(password)
	hasDigit := regexp.MustCompile(`\d`).MatchString(password)


	complexityScore := 0
	if hasLowercase {
		complexityScore++
	}
	if hasUppercase {
		complexityScore++
	}
	if hasDigit {
		complexityScore++
	}

	return complexityScore >= 2
}


func (ra *ResearcherAuthenticator) GeneratePasswordResetToken(email string) (string, error) {
	ra.mutex.RLock()
	defer ra.mutex.RUnlock()

	researcher, exists := ra.userStore[email]
	if !exists {
		return "", errors.New("researcher not found")
	}


	tokenData := fmt.Sprintf("%s|%d", email, time.Now().Unix())
	resetToken := security.GenerateHMACToken([]byte(tokenData))

	researcher.PasswordResetToken = resetToken
	researcher.TokenExpiresAt = time.Now().Add(1 * time.Hour)

	return resetToken, nil
}