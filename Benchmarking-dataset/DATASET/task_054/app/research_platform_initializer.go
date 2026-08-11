package main

import (
	"fmt"
	"log"
	"time"

	"medicalcrypto"
)

func main() {

	cryptoManager := medicalcrypto.NewCryptographicInfrastructureManager()


	units := []string{
		"HSM_NORTH_AMERICA", 
		"HSM_EUROPE", 
		"HSM_ASIA_PACIFIC",
		"HSM_RESEARCH_CLUSTER"
	}

	for _, unitID := range units {
		cryptoManager.RegisterSupportUnit(unitID)
	}


	initializationErrors := make(chan error, len(units))
	for _, unitID := range units {
		go func(id string) {
			err := cryptoManager.InitializeSupportUnit(id)
			if err != nil {
				initializationErrors <- fmt.Errorf("initialization failed for %s: %v", id, err)
			}
			initializationErrors <- nil
		}(unitID)
	}


	time.Sleep(2 * time.Second)


	encryptionService := medicalcrypto.NewMedicalDataEncryptionService(cryptoManager)


	testPackets := []*medicalcrypto.MedicalDataPacket{
		{
			ID:                "RESEARCH_PACKET_001",
			OriginInstitution: "STANFORD_MEDICAL_CENTER",
			RawData:           []byte("Anonymized patient cardiovascular data"),
		},
		{
			ID:                "RESEARCH_PACKET_002", 
			OriginInstitution: "TOKYO_UNIVERSITY_HOSPITAL",
			RawData:           []byte("Anonymized genetic mutation research data"),
		},
	}

	for _, packet := range testPackets {
		err := encryptionService.SubmitDataPacket(packet)
		if err != nil {
			log.Printf("Failed to submit packet %s: %v", packet.ID, err)
		}
	}


	encryptionService.WaitForProcessing()

	log.Println("Medical Research Data Encryption Platform - Initialization Complete")
}