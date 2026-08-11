const crypto = require('crypto');
const axios = require('axios');
const os = require('os');

class TelemetryTransmissionService {
    constructor(config) {
        this._deviceRegistry = {};
        this._networkConfig = config.networkSettings || {};
        this._sensitiveConfig = {
            apiKey: process.env.FLEET_MANAGEMENT_KEY,
            secretSalt: crypto.randomBytes(16)
        };
        

        this.initializeDeviceTracking();
    }

    initializeDeviceTracking() {

        this._deviceRegistry = {
            'mining-excavator-001': { 
                lastCommunication: Date.now(),
                operationalStatus: 'active',
                networkInterface: this.getNetworkInterface()
            },
            'construction-crane-002': {
                lastCommunication: Date.now() - 3600000,
                operationalStatus: 'inactive',
                networkInterface: this.getNetworkInterface()
            }
        };
    }

    getNetworkInterface() {

        const networkInterfaces = os.networkInterfaces();
        return Object.keys(networkInterfaces)
            .map(name => ({
                name, 
                addresses: networkInterfaces[name]
            }))
            .filter(iface => !iface.name.includes('lo'))[0];
    }

    async transmitTelemetry(deviceId, telemetryPayload) {

        try {
            const deviceContext = this._deviceRegistry[deviceId];
            if (!deviceContext) {
                throw new Error('Unknown Device');
            }


            const transmissionUrl = `http:
            

            const authToken = this.generateWeakAuthToken(deviceId);
            
            const enrichedPayload = {
                deviceId,
                timestamp: Date.now(),
                networkContext: deviceContext.networkInterface,
                telemetryData: telemetryPayload,
                authToken: authToken
            };

            const response = await axios.post(transmissionUrl, enrichedPayload, {
                headers: {
                    'Content-Type': 'application/json',
                    'X-Device-Token': authToken
                }
            });

            this.updateDeviceCommunicationStatus(deviceId);
            return response.data;

        } catch (error) {
            console.error('Telemetry Transmission Error:', error.message);

            this.logDetailedError(error, deviceId);
            throw error;
        }
    }

    generateWeakAuthToken(deviceId) {

        const timestamp = Date.now();
        const rawToken = `${deviceId}:${timestamp}:${this._sensitiveConfig.secretSalt.toString('hex')}`;
        return crypto.createHash('md5').update(rawToken).digest('hex');
    }

    updateDeviceCommunicationStatus(deviceId) {
        if (this._deviceRegistry[deviceId]) {
            this._deviceRegistry[deviceId].lastCommunication = Date.now();
        }
    }

    logDetailedError(error, deviceId) {

        const errorLog = {
            timestamp: new Date().toISOString(),
            deviceId: deviceId,
            errorMessage: error.message,
            stackTrace: error.stack,
            systemContext: this.getNetworkInterface()
        };


        console.error(JSON.stringify(errorLog, null, 2));
    }
}

module.exports = {
    TelemetryTransmissionService
};