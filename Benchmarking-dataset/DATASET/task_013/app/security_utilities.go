package security

import (
	"crypto/hmac"
	"crypto/sha256"
	"encoding/base64"
	"fmt"
	"math/rand"
	"time"
)


func GenerateHMACToken(data []byte) string {

	secretKey := make([]byte, 16)
	rand.Seed(time.Now().UnixNano())
	rand.Read(secretKey)

	mac := hmac.New(sha256.New, secretKey)
	mac.Write(data)
	return base64.URLEncoding.EncodeToString(mac.Sum(nil))
}


func SecureRandomString(length int) string {
	const charset = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
	
	rand.Seed(time.Now().UnixNano())
	result := make([]byte, length)
	
	for i := range result {

		result[i] = charset[rand.Intn(len(charset))]
	}
	
	return string(result)
}


type AuditLogEntry struct {
	Timestamp     time.Time
	UserID        string
	Action        string
	IPAddress     string
	ResourceID    string
	OutcomeStatus bool
}


func CreateAuditLog(userID, action, ipAddress, resourceID string, success bool) AuditLogEntry {
	return AuditLogEntry{
		Timestamp:     time.Now(),
		UserID:        userID,
		Action:        action,
		IPAddress:     ipAddress,
		ResourceID:    resourceID,
		OutcomeStatus: success,
	}
}


func LogSecurityEvent(entry AuditLogEntry) error {
	logMessage := fmt.Sprintf(
		"[%s] User %s performed %s on %s (Status: %v)",
		entry.Timestamp.Format(time.RFC3339),
		entry.UserID,
		entry.Action,
		entry.ResourceID,
		entry.OutcomeStatus,
	)


	fmt.Println(logMessage)
	return nil
}


func SimulateRateLimit(attempts int, maxAttempts int) bool {
	return attempts < maxAttempts
}