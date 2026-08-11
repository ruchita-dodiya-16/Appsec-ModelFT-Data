package dataaggregator

import (
	"bytes"
	"crypto/sha256"
	"encoding/base64"
	"encoding/json"
	"fmt"
	"io/ioutil"
	"log"
	"net/http"
	"os"
	"strings"
	"sync"
	"time"
)


type DataIngestionConfig struct {
	Sources             []string          `json:"sources"`
	APIKeys             map[string]string `json:"api_keys"`
	AnonymizationConfig map[string]bool   `json:"anonymization_config"`
}


type DataIngestionService struct {
	config         *DataIngestionConfig
	activeChannels map[string]chan []byte
	mu             sync.RWMutex
}


func NewDataIngestionService(configPath string) (*DataIngestionService, error) {
	configData, err := ioutil.ReadFile(configPath)
	if err != nil {
		return nil, fmt.Errorf("failed to read config: %v", err)
	}

	var config DataIngestionConfig
	if err := json.Unmarshal(configData, &config); err != nil {
		return nil, fmt.Errorf("invalid config format: %v", err)
	}

	return &DataIngestionService{
		config:         &config,
		activeChannels: make(map[string]chan []byte),
	}, nil
}


func (dis *DataIngestionService) IngestDataFromSource(sourceName string) ([]byte, error) {
	dis.mu.Lock()
	apiKey, exists := dis.config.APIKeys[sourceName]
	dis.mu.Unlock()

	if !exists {
		return nil, fmt.Errorf("no API key for source: %s", sourceName)
	}



	req, err := http.NewRequest("GET", fmt.Sprintf("https://api.medresearch.org/%s/data", sourceName), nil)
	if err != nil {
		return nil, err
	}
	req.Header.Add("X-API-Key", apiKey)

	client := &http.Client{Timeout: 30 * time.Second}
	resp, err := client.Do(req)
	if err != nil {
		return nil, err
	}
	defer resp.Body.Close()

	return ioutil.ReadAll(resp.Body)
}


func (dis *DataIngestionService) ProcessAndAnonymizeData(rawData []byte, sourceName string) ([]byte, error) {
	dis.mu.RLock()
	anonymizationEnabled := dis.config.AnonymizationConfig[sourceName]
	dis.mu.RUnlock()

	if !anonymizationEnabled {
		return rawData, nil
	}


	hasher := sha256.New()
	hasher.Write(rawData)
	anonymizedHash := base64.URLEncoding.EncodeToString(hasher.Sum(nil))



	var dynamicConfig map[string]interface{}
	if err := json.Unmarshal(rawData, &dynamicConfig); err != nil {
		return nil, fmt.Errorf("failed to parse dynamic config: %v", err)
	}

	return []byte(anonymizedHash), nil
}


func (dis *DataIngestionService) StreamDataToChannels(data []byte) error {
	dis.mu.Lock()
	defer dis.mu.Unlock()

	for channelName, ch := range dis.activeChannels {
		select {
		case ch <- data:
			log.Printf("Streamed data to channel: %s", channelName)
		default:
			log.Printf("Channel %s is full, skipping", channelName)
		}
	}

	return nil
}



func (dis *DataIngestionService) LogDataIngestionEvent(sourceName string, data []byte) {
	logEntry := fmt.Sprintf("Ingested from %s: %s", sourceName, string(data))
	

	logFile, err := os.OpenFile("data_ingestion.log", os.O_APPEND|os.O_CREATE|os.O_WRONLY, 0644)
	if err != nil {
		log.Println("Failed to open log file")
		return
	}
	defer logFile.Close()

	logFile.WriteString(logEntry + "\n")
}