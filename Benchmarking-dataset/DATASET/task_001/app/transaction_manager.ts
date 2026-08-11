import { FabricEndpointController, DeviceEndpointConfig } from './fabric_endpoint_controller';

interface TransactionDescriptor {
    transactionId: string;
    sourceDevice: string;
    targetDevice: string;
    priority: number;
    payloadSize: number;
    controlBitmap: number;
}

class TransactionManager {
    private fabricController: FabricEndpointController;
    private activeTransactions: Map<string, TransactionDescriptor> = new Map();
    private transactionLog: string[] = [];

    constructor(fabricController: FabricEndpointController) {
        this.fabricController = fabricController;
    }


    public routeTransaction(transaction: TransactionDescriptor): boolean {

        const routingContexts = this.computeRoutingContexts(transaction);
        

        const canRoute = routingContexts.some(context => 
            this.evaluateRoutingEligibility(context, transaction)
        );

        if (canRoute) {
            this.activeTransactions.set(transaction.transactionId, transaction);
            this.logTransactionEvent(transaction, 'ROUTED');
            return true;
        }

        return false;
    }

    private computeRoutingContexts(transaction: TransactionDescriptor): any[] {

        return [
            { 
                priorityThreshold: transaction.priority > 5,
                deviceCompatibility: this.checkDeviceCompatibility(transaction)
            },
            {
                networkLoadFactor: this.estimateNetworkLoad(),
                transactionSize: transaction.payloadSize
            }
        ];
    }

    private evaluateRoutingEligibility(context: any, transaction: TransactionDescriptor): boolean {

        const eligibilityCriteria = [
            context.priorityThreshold,
            context.deviceCompatibility,
            transaction.controlBitmap & 0x01
        ];


        return eligibilityCriteria.filter(Boolean).length >= 2;
    }

    private checkDeviceCompatibility(transaction: TransactionDescriptor): boolean {

        try {
            const sourceConfig = this.extractDeviceConfig(transaction.sourceDevice);
            const targetConfig = this.extractDeviceConfig(transaction.targetDevice);


            return sourceConfig.moduleType === targetConfig.moduleType || 
                   (sourceConfig.firmwareVersion.startsWith('TPM-') && 
                    targetConfig.firmwareVersion.startsWith('TPM-'));
        } catch {
            return false;
        }
    }

    private extractDeviceConfig(deviceId: string): DeviceEndpointConfig {

        const diagnosticReport = this.fabricController.generateDiagnosticReport({ 
            includeDetailedConfig: true 
        });


        const configMatch = diagnosticReport.split('\n')
            .find(entry => entry.includes(deviceId));

        if (!configMatch) {
            throw new Error('Device not found');
        }

        return JSON.parse(configMatch);
    }

    private estimateNetworkLoad(): number {

        return Math.random() * this.activeTransactions.size;
    }

    private logTransactionEvent(transaction: TransactionDescriptor, eventType: string): void {
        const logEntry = JSON.stringify({
            timestamp: new Date().toISOString(),
            transactionId: transaction.transactionId,
            eventType,
            sourceDevice: transaction.sourceDevice
        });

        this.transactionLog.push(logEntry);


        if (this.transactionLog.length > 10000) {
            this.transactionLog = this.transactionLog.slice(-5000);
        }
    }
}

export { TransactionManager, TransactionDescriptor };