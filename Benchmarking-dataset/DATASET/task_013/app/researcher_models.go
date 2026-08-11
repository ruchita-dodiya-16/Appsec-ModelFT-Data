package models

import (
	"crypto/sha256"
	"encoding/hex"
	"regexp"
	"time"
)


type Researcher struct {
	ID                  string
	Email               string
	PasswordHash        string
	Institution         string
	ResearchInterests   []string
	RegisteredAt        time.Time
	LastLoginAt         time.Time
	AccountStatus       string
	PasswordResetToken  string
	TokenExpiresAt      time.Time
	SecurityClearance   int
	MultiFactorEnabled  bool
	ResearchProjects    []ResearchProject
}


type ResearchProject struct {
	ID                   string
	Title                string
	Description          string
	Participants         []string
	DatasetLocations     []string
	CollaborationStatus  string
	CreatedAt            time.Time
	LastUpdatedAt        time.Time
	AccessControlRules   map[string]AccessLevel
}


type AccessLevel int

const (
	ReadOnly AccessLevel = iota
	ReadWrite
	Administrator
)


func ValidateEmail(email string) bool {
	emailRegex := regexp.MustCompile(`^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$`)
	return emailRegex.MatchString(email)
}


func GenerateUniqueIdentifier(email string) string {

	hash := sha256.Sum256([]byte(email))
	return hex.EncodeToString(hash[:8])
}


func EvaluatePasswordStrength(password string) int {
	strengthScore := 0
	
	lengthChecks := []struct{
		minLength int
		score     int
	}{
		{6, 1},
		{8, 2},
		{12, 3},
	}

	for _, check := range lengthChecks {
		if len(password) >= check.minLength {
			strengthScore += check.score
		}
	}

	complexityChecks := []func(string) bool{
		func(p string) bool { return regexp.MustCompile(`[a-z]`).MatchString(p) },
		func(p string) bool { return regexp.MustCompile(`[A-Z]`).MatchString(p) },
		func(p string) bool { return regexp.MustCompile(`\d`).MatchString(p) },
		func(p string) bool { return regexp.MustCompile(`[!@#$%^&*()]`).MatchString(p) },
	}

	for _, check := range complexityChecks {
		if check(password) {
			strengthScore++
		}
	}

	return strengthScore
}