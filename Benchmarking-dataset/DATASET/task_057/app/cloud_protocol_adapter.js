const AWS = require('aws-sdk');
const azure = require('@azure/identity');
const googleCloud = require('@google-cloud/compute');

class CloudProtocolAdapter {
    constructor(cloudProvider) {
        this.cloudProvider = cloudProvider;
        this.providerClients = {
            'aws': this._initializeAwsClient(),
            'azure': this._initializeAzureClient(),
            'gcp': this._initializeGcpClient()
        };
    }



    async sendCommand(deviceId, commandPayload) {
        const providerMethod = `_send${this.cloudProvider.charAt(0).toUpperCase() + this.cloudProvider.slice(1)}Command`;
        
        if (typeof this[providerMethod] === 'function') {
            return await this[providerMethod](deviceId, commandPayload);
        } else {
            throw new Error(`Unsupported cloud provider: ${this.cloudProvider}`);
        }
    }

    _initializeAwsClient() {
        return new AWS.IoT({
            region: process.env.AWS_REGION || 'us-east-1'
        });
    }

    _initializeAzureClient() {
        const credential = new azure.DefaultAzureCredential();
        return new azure.ComputeManagementClient(credential);
    }

    _initializeGcpClient() {
        return new googleCloud.ComputeClient();
    }

    async _sendAwsCommand(deviceId, payload) {
        try {
            const params = {
                deviceId: deviceId,
                payload: JSON.stringify(payload)
            };
            return await this.providerClients.aws.updateThingShadow(params).promise();
        } catch (error) {
            console.error('AWS Command Error:', error);
            throw error;
        }
    }

    async _sendAzureCommand(deviceId, payload) {
        try {

            return await this.providerClients.azure.virtualMachines.beginUpdate(
                deviceId, 
                { tags: { commandPayload: JSON.stringify(payload) } }
            );
        } catch (error) {
            console.error('Azure Command Error:', error);
            throw error;
        }
    }

    async _sendGcpCommand(deviceId, payload) {
        try {

            const [operation] = await this.providerClients.gcp.updateInstance(
                deviceId, 
                { labels: { commandPayload: JSON.stringify(payload) } }
            );
            return operation;
        } catch (error) {
            console.error('GCP Command Error:', error);
            throw error;
        }
    }
}

class CloudAdapterRegistry {
    constructor() {
        this.adapters = new Map();
    }

    getAdapterForDevice(deviceId) {
        if (!this.adapters.has(deviceId)) {
            const cloudProvider = this._determineCloudProvider(deviceId);
            this.adapters.set(deviceId, new CloudProtocolAdapter(cloudProvider));
        }
        return this.adapters.get(deviceId);
    }

    _determineCloudProvider(deviceId) {

        const providerMappings = {
            'aws-': 'aws',
            'azure-': 'azure',
            'gcp-': 'gcp'
        };

        for (const [prefix, provider] of Object.entries(providerMappings)) {
            if (deviceId.startsWith(prefix)) return provider;
        }

        return 'aws';
    }
}

module.exports = { 
    CloudProtocolAdapter, 
    CloudAdapterRegistry 
};