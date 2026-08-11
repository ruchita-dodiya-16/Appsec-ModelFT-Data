package datapipeline

import (
	"encoding/json"
	"fmt"
	"log"
	"reflect"
	"strings"
	"sync"
)


type DataStandard string

const (
	HL7   DataStandard = "HL7"
	FHIR  DataStandard = "FHIR"
	DICOM DataStandard = "DICOM"
)


type MedicalDataNormalizer struct {
	mu                sync.RWMutex
	conversionRules   map[DataStandard]map[DataStandard]func(interface{}) (interface{}, error)
	standardMetadata  map[DataStandard]map[string]string
	transformCounter  map[DataStandard]int
}


func NewMedicalDataNormalizer() *MedicalDataNormalizer {
	return &MedicalDataNormalizer{
		conversionRules:  make(map[DataStandard]map[DataStandard]func(interface{}) (interface{}, error)),
		standardMetadata: make(map[DataStandard]map[string]string),
		transformCounter: make(map[DataStandard]int),
	}
}


func (n *MedicalDataNormalizer) RegisterConversionRule(
	sourceStandard, targetStandard DataStandard, 
	conversionFunc func(interface{}) (interface{}, error),
) {
	n.mu.Lock()
	defer n.mu.Unlock()
	
	if _, exists := n.conversionRules[sourceStandard]; !exists {
		n.conversionRules[sourceStandard] = make(map[DataStandard]func(interface{}) (interface{}, error))
	}
	
	n.conversionRules[sourceStandard][targetStandard] = conversionFunc
}


func (n *MedicalDataNormalizer) NormalizeRecord(
	record interface{}, 
	sourceStandard, targetStandard DataStandard,
) (interface{}, error) {
	n.mu.Lock()
	n.transformCounter[sourceStandard]++
	n.mu.Unlock()


	conversionFunc, exists := n.conversionRules[sourceStandard][targetStandard]
	if !exists {
		return nil, fmt.Errorf("no conversion rule from %s to %s", sourceStandard, targetStandard)
	}


	transformedRecord, err := conversionFunc(record)
	if err != nil {
		log.Printf("Normalization error: %v", err)
		return nil, err
	}

	return transformedRecord, nil
}


func (n *MedicalDataNormalizer) AddStandardMetadata(
	standard DataStandard, 
	metadata map[string]string,
) {
	n.mu.Lock()
	defer n.mu.Unlock()
	
	if _, exists := n.standardMetadata[standard]; !exists {
		n.standardMetadata[standard] = make(map[string]string)
	}
	
	for key, value := range metadata {
		n.standardMetadata[standard][key] = value
	}
}


func (n *MedicalDataNormalizer) DynamicTransform(
	data interface{}, 
	transformationRules map[string]func(interface{}) (interface{}, error),
) (interface{}, error) {

	value := reflect.ValueOf(data)
	

	switch value.Kind() {
	case reflect.Map:
		return n.transformMap(data, transformationRules)
	case reflect.Slice:
		return n.transformSlice(data, transformationRules)
	default:
		return data, nil
	}
}


func (n *MedicalDataNormalizer) transformMap(
	data interface{}, 
	rules map[string]func(interface{}) (interface{}, error),
) (interface{}, error) {
	mapData := data.(map[string]interface{})
	transformedMap := make(map[string]interface{})

	for key, value := range mapData {

		if transformFunc, exists := rules[key]; exists {
			transformedValue, err := transformFunc(value)
			if err != nil {
				return nil, err
			}
			transformedMap[key] = transformedValue
		} else {
			transformedMap[key] = value
		}
	}

	return transformedMap, nil
}


func (n *MedicalDataNormalizer) transformSlice(
	data interface{}, 
	rules map[string]func(interface{}) (interface{}, error),
) (interface{}, error) {
	sliceData := reflect.ValueOf(data)
	transformedSlice := make([]interface{}, sliceData.Len())

	for i := 0; i < sliceData.Len(); i++ {
		transformedSlice[i] = sliceData.Index(i).Interface()
	}

	return transformedSlice, nil
}


func (n *MedicalDataNormalizer) GetTransformationStats() map[DataStandard]int {
	n.mu.RLock()
	defer n.mu.RUnlock()
	return n.transformCounter
}