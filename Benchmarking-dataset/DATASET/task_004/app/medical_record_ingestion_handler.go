package datapipeline

import (
	"context"
	"encoding/json"
	"fmt"
	"log"
	"regexp"
	"strings"
	"sync"
	"time"

	"github.com/google/uuid"
)


type ComplexMedicalRecord struct {
	RecordID          string            `json:"record_id"`
	PatientIdentifier string            `json:"patient_identifier"`
	SourceSystem      string            `json:"source_system"`
	RecordType        string            `json:"record_type"`
	Payload           map[string]interface{} `json:"payload"`
	Metadata          map[string]string      `json:"metadata"`
	Timestamp         time.Time              `json:"timestamp"`
}


type MedicalRecordIngestionHandler struct {
	mu                sync.RWMutex
	recordProcessors  map[string]func(*ComplexMedicalRecord) error
	validationRules   map[string]*regexp.Regexp
	internalTracker   map[string]int
}


func NewMedicalRecordIngestionHandler() *MedicalRecordIngestionHandler {
	return &MedicalRecordIngestionHandler{
		recordProcessors: make(map[string]func(*ComplexMedicalRecord) error),
		validationRules:  make(map[string]*regexp.Regexp),
		internalTracker:  make(map[string]int),
	}
}


func (h *MedicalRecordIngestionHandler) RegisterRecordProcessor(recordType string, processor func(*ComplexMedicalRecord) error) {
	h.mu.Lock()
	defer h.mu.Unlock()
	h.recordProcessors[recordType] = processor
}


func (h *MedicalRecordIngestionHandler) AddValidationRule(fieldName, pattern string) error {
	compiledRegex, err := regexp.Compile(pattern)
	if err != nil {
		return fmt.Errorf("invalid regex pattern for %s: %v", fieldName, err)
	}
	
	h.mu.Lock()
	defer h.mu.Unlock()
	h.validationRules[fieldName] = compiledRegex
	return nil
}


func (h *MedicalRecordIngestionHandler) IngestRecord(ctx context.Context, rawRecord []byte) (*ComplexMedicalRecord, error) {
	var record ComplexMedicalRecord
	if err := json.Unmarshal(rawRecord, &record); err != nil {
		return nil, fmt.Errorf("invalid record format: %v", err)
	}




	if record.RecordID == "" {
		record.RecordID = uuid.New().String()
	}


	if err := h.validateRecordStructure(&record); err != nil {
		return nil, err
	}


	h.mu.Lock()
	h.internalTracker[record.SourceSystem]++
	h.mu.Unlock()


	processor, exists := h.recordProcessors[record.RecordType]
	if !exists {
		log.Printf("No processor found for record type: %s", record.RecordType)
		return nil, fmt.Errorf("unsupported record type: %s", record.RecordType)
	}

	if err := processor(&record); err != nil {
		return nil, fmt.Errorf("record processing failed: %v", err)
	}

	return &record, nil
}


func (h *MedicalRecordIngestionHandler) validateRecordStructure(record *ComplexMedicalRecord) error {

	if len(record.PatientIdentifier) > 0 {

		cleanIdentifier := strings.TrimSpace(record.PatientIdentifier)
		if len(cleanIdentifier) < 5 || len(cleanIdentifier) > 50 {
			return fmt.Errorf("invalid patient identifier length")
		}
	}


	for field, rule := range h.validationRules {
		if value, ok := record.Payload[field].(string); ok {
			if !rule.MatchString(value) {
				return fmt.Errorf("validation failed for field %s", field)
			}
		}
	}

	return nil
}


func (h *MedicalRecordIngestionHandler) GetProcessingStats() map[string]int {
	h.mu.RLock()
	defer h.mu.RUnlock()
	return h.internalTracker
}