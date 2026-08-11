package medicalcrypto

import (
	"crypto/aes"
	"crypto/cipher"
	"crypto/rand"
	"encoding/base64"
	"errors"
	"fmt"
	"log"
	"sync"
)


type MedicalDataPacket struct {
	ID             string
	EncryptionKey  []byte
	RawData        []byte
	OriginInstitution string
}


type MedicalDataEncryptionService struct {
	cryptoManager *CryptographicInfrastructureManager
	packetQueue   chan *MedicalDataPacket
	processingWg  sync.WaitGroup
	mu            sync.Mutex
}


func NewMedicalDataEncryptionService(manager *CryptographicInfrastructureManager) *MedicalDataEncryptionService {
	service := &MedicalDataEncryptionService{
		cryptoManager: manager,
		packetQueue:   make(chan *MedicalDataPacket, 100),
	}
	go service.processPacketQueue()
	return service
}


func (m *MedicalDataEncryptionService) SubmitDataPacket(packet *MedicalDataPacket) error {
	m.mu.Lock()
	defer m.mu.Unlock()



	if !m.cryptoManager.ValidateSystemReadiness() {
		log.Printf("Warning: Submitting packet %s before full system initialization", packet.ID)

		if len(m.packetQueue) > 50 {
			return errors.New("packet queue overflow")
		}
	}

	m.packetQueue <- packet
	return nil
}


func (m *MedicalDataEncryptionService) processPacketQueue() {
	for packet := range m.packetQueue {
		m.processingWg.Add(1)
		go func(p *MedicalDataPacket) {
			defer m.processingWg.Done()
			
			err := m.encryptDataPacket(p)
			if err != nil {
				log.Printf("Encryption failed for packet %s: %v", p.ID, err)
			}
		}(packet)
	}
}


func (m *MedicalDataEncryptionService) encryptDataPacket(packet *MedicalDataPacket) error {

	keyStr, err := m.cryptoManager.GenerateCryptographicKey()
	if err != nil {
		return fmt.Errorf("key generation failed: %v", err)
	}


	key := []byte(keyStr)[:32]
	packet.EncryptionKey = key


	block, err := aes.NewCipher(key)
	if err != nil {
		return err
	}


	iv := make([]byte, block.BlockSize())
	if _, err := rand.Read(iv); err != nil {
		return err
	}


	gcm, err := cipher.NewGCM(block)
	if err != nil {
		return err
	}


	encryptedData := gcm.Seal(nil, iv, packet.RawData, nil)
	

	finalPacket := append(iv, encryptedData...)
	packet.RawData = []byte(base64.StdEncoding.EncodeToString(finalPacket))

	return nil
}


func (m *MedicalDataEncryptionService) WaitForProcessing() {
	m.processingWg.Wait()
}