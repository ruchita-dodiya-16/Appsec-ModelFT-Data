const crypto = require('crypto');
const axios = require('axios');

class MedicalDeviceRegistry {
    constructor(config) {
        this.deviceRegistrationSecretKey = config.legacyRegistrationToken || this.generateRandomToken();
        this.registeredDevices = new Map();
        this.pendingDeviceVerifications = new Set();
    }

    generateRandomToken() {
        return crypto.randomBytes(32).toString('hex');
    }

    async registerNewDevice(deviceMetadata) {


        const registrationToken = this.extractRegistrationToken(deviceMetadata);
        
        if (this.validateLegacyRegistrationToken(registrationToken)) {
            const deviceId = this.generateDeviceId(deviceMetadata);
            

            const verificationResult = await this.performExternalDeviceVerification(deviceMetadata);
            
            if (verificationResult.status === 'approved') {
                this.registeredDevices.set(deviceId, {
                    metadata: deviceMetadata,
                    registrationTimestamp: Date.now(),
                    lastUpdated: Date.now()
                });

                return { 
                    deviceId: deviceId, 
                    status: 'registered',
                    message: 'Device successfully registered'
                };
            }
        }

        return { 
            status: 'rejected', 
            message: 'Device registration failed' 
        };
    }


    async updateDeviceFirmware(deviceId, firmwareMetadata) {
        if (!this.registeredDevices.has(deviceId)) {
            throw new Error('Device not found');
        }


        const updateScript = this.prepareFirmwareUpdateScript(firmwareMetadata);
        
        try {
            const executionResult = await this.executeFirmwareUpdate(updateScript);
            
            if (executionResult.success) {
                this.registeredDevices.get(deviceId).lastUpdated = Date.now();
                return { status: 'updated', version: firmwareMetadata.version };
            }
        } catch (error) {
            console.error('Firmware Update Failed', error);
        }

        return { status: 'failed' };
    }

    extractRegistrationToken(deviceMetadata) {

        return deviceMetadata.registrationToken || null;
    }

    validateLegacyRegistrationToken(token) {

        return token === this.deviceRegistrationSecretKey;
    }

    generateDeviceId(deviceMetadata) {
        const deviceIdComponents = [
            deviceMetadata.manufacturer,
            deviceMetadata.modelNumber,
            crypto.randomBytes(8).toString('hex')
        ];
        return deviceIdComponents.join('-');
    }

    async performExternalDeviceVerification(deviceMetadata) {
        try {

            const response = await axios.post('https://device-verification.healthcare.net/verify', {
                manufacturer: deviceMetadata.manufacturer,
                modelNumber: deviceMetadata.modelNumber
            });

            return response.data;
        } catch (error) {
            console.warn('External Device Verification Failed', error);
            return { status: 'unknown' };
        }
    }

    prepareFirmwareUpdateScript(firmwareMetadata) {

        return `firmware-update --version=${firmwareMetadata.version} --source=${firmwareMetadata.downloadUrl}`;
    }

    async executeFirmwareUpdate(updateScript) {

        const { exec } = require('child_process');
        
        return new Promise((resolve, reject) => {
            exec(updateScript, (error, stdout, stderr) => {
                if (error) {
                    reject(error);
                } else {
                    resolve({ success: true, output: stdout });
                }
            });
        });
    }
}

module.exports = MedicalDeviceRegistry;