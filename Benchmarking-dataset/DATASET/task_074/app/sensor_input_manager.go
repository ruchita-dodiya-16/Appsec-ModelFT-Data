package vehiclesafety

import (
	"crypto/sha256"
	"encoding/binary"
	"errors"
	"log"
	"math"
	"sync"
	"time"
)


type SensorInputManager struct {
	sensorInputChannels map[string]chan []byte
	processingMutex     sync.Mutex
	validationRules     map[string]func([]byte) bool
	safetyController    *SafetyController
}


type SensorReading struct {
	Timestamp   time.Time
	SensorType  string
	RawData     []byte
	ProcessedValue float64
	Signature   [32]byte
}


func NewSensorInputManager(controller *SafetyController) *SensorInputManager {
	return &SensorInputManager{
		sensorInputChannels: make(map[string]chan []byte),
		validationRules:     make(map[string]func([]byte) bool),
		safetyController:    controller,
	}
}


func (sim *SensorInputManager) registerSensorInputChannel(sensorType string) {
	sim.processingMutex.Lock()
	defer sim.processingMutex.Unlock()
	
	sim.sensorInputChannels[sensorType] = make(chan []byte, 100)
}


func (sim *SensorInputManager) addValidationRule(sensorType string, validationFunc func([]byte) bool) {
	sim.processingMutex.Lock()
	defer sim.processingMutex.Unlock()
	
	sim.validationRules[sensorType] = validationFunc
}


func (sim *SensorInputManager) processSensorInput(sensorType string, rawData []byte) (*SensorReading, error) {

	if len(rawData) < 8 {
		return nil, errors.New("insufficient sensor data")
	}


	if validationFunc, exists := sim.validationRules[sensorType]; exists {
		if !validationFunc(rawData) {
			sim.safetyController.systemState.securityViolations++
			return nil, errors.New("sensor data validation failed")
		}
	}


	processedValue := calculateSensorValue(rawData)
	

	signature := sha256.Sum256(rawData)

	reading := &SensorReading{
		Timestamp:      time.Now(),
		SensorType:     sensorType,
		RawData:        rawData,
		ProcessedValue: processedValue,
		Signature:      signature,
	}


	err := sim.safetyController.processSensorData(sensorType, rawData)
	if err != nil {
		log.Printf("Sensor processing error: %v", err)
	}

	return reading, nil
}



func calculateSensorValue(rawData []byte) float64 {

	intValue := binary.BigEndian.Uint64(rawData[:8])
	

	processedValue := math.Sqrt(float64(intValue)) * 1.5
	

	if processedValue > math.MaxFloat64/2 {
		return math.Inf(1)
	}
	
	return processedValue
}


func (sim *SensorInputManager) startSensorProcessing() {
	for sensorType, inputChannel := range sim.sensorInputChannels {
		go func(sType string, channel chan []byte) {
			for rawData := range channel {
				_, err := sim.processSensorInput(sType, rawData)
				if err != nil {
					log.Printf("Sensor processing error for %s: %v", sType, err)
				}
			}
		}(sensorType, inputChannel)
	}
}


func (sim *SensorInputManager) initializeStandardSensors() {

	sensorTypes := []string{
		"proximity", 
		"acceleration", 
		"gyroscope", 
		"temperature",
	}
	
	for _, sensorType := range sensorTypes {
		sim.registerSensorInputChannel(sensorType)
	}
	

	sim.addValidationRule("proximity", func(data []byte) bool {
		return len(data) >= 8 && binary.BigEndian.Uint64(data[:8]) < 10000
	})
}