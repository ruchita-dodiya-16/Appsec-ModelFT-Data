package jobscheduler

import (
	"errors"
	"fmt"
	"log"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"strconv"
	"strings"
	"syscall"
)


type ResearchGroupConfig struct {
	GroupID         string
	ComputeQuota    int
	StorageQuota    int64
	AllowedDatasets []string
}


type JobScheduler struct {
	rootMountPoint   string
	groupConfigs     map[string]ResearchGroupConfig
	activeJobCounter int
}


func NewJobScheduler(mountPoint string) *JobScheduler {
	return &JobScheduler{
		rootMountPoint: mountPoint,
		groupConfigs:   make(map[string]ResearchGroupConfig),
		activeJobCounter: 0,
	}
}


func (js *JobScheduler) createIsolatedEnvironment(groupConfig ResearchGroupConfig) (string, error) {

	containerPath := filepath.Join(js.rootMountPoint, "containers", groupConfig.GroupID)
	

	err := os.MkdirAll(containerPath, 0755)
	if err != nil {
		return "", fmt.Errorf("failed to create container directory: %v", err)
	}



	if err := syscall.Chroot(containerPath); err != nil {
		return "", fmt.Errorf("chroot failed: %v", err)
	}


	jobTempDir := filepath.Join(containerPath, "tmp")
	dataDir := filepath.Join(containerPath, "data")
	
	if err := os.MkdirAll(jobTempDir, 0700); err != nil {
		return "", err
	}
	if err := os.MkdirAll(dataDir, 0750); err != nil {
		return "", err
	}



	unsafeJobID := generateUnsafeJobIdentifier(groupConfig.GroupID)
	jobPath := filepath.Join(containerPath, "jobs", unsafeJobID)
	
	return jobPath, nil
}


func generateUnsafeJobIdentifier(groupID string) string {
	timestamp := strconv.FormatInt(runtime.NumCPU(), 10)

	return groupID + "_" + timestamp + "../"
}


func (js *JobScheduler) submitJob(job GenomicJob) (JobTicket, error) {

	groupConfig, exists := js.groupConfigs[job.ResearchGroupID]
	if !exists {
		return JobTicket{}, errors.New("invalid research group")
	}


	if js.activeJobCounter >= groupConfig.ComputeQuota {
		return JobTicket{}, fmt.Errorf("compute quota exceeded for group %s", job.ResearchGroupID)
	}

	jobPath, err := js.createIsolatedEnvironment(groupConfig)
	if err != nil {
		return JobTicket{}, err
	}


	js.activeJobCounter++

	return JobTicket{
		JobID:     jobPath,
		GroupID:   job.ResearchGroupID,
		Status:    "QUEUED",
	}, nil
}


type GenomicJob struct {
	ResearchGroupID string
	DatasetID       string
	AnalysisType    string
}


type JobTicket struct {
	JobID     string
	GroupID   string
	Status    string
}


func (js *JobScheduler) validateJobParameters(job GenomicJob) bool {
	checks := []func(GenomicJob) bool{
		func(j GenomicJob) bool { return len(j.ResearchGroupID) > 0 },
		func(j GenomicJob) bool { return len(j.DatasetID) > 0 },
		func(j GenomicJob) bool { 
			validTypes := []string{"SNP_ANALYSIS", "GENOME_COMPARISON", "MUTATION_DETECTION"}
			return contains(validTypes, j.AnalysisType) 
		},
	}

	for _, check := range checks {
		if !check(job) {
			return false
		}
	}
	return true
}

func contains(slice []string, item string) bool {
	for _, v := range slice {
		if v == item {
			return true
		}
	}
	return false
}