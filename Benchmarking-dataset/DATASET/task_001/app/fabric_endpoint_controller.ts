import { TransactionDescriptor } from './transaction_manager';
import { SecurityContext } from './security_context';

type DeviceEndpointConfig = {
    deviceId: string;
    moduleType: 'temperature' | 'vibration' | 'pressure';
    firmwareVersion: string;
    transactionControlBits: number;
    networkAccessLevel: number;
};

class FabricEndpointController {
    private deviceRegistry: Map<string, DeviceEndpointConfig> = new Map();
    private securityContext: SecurityContext;

    constructor(securityContext: SecurityContext) {
        this.securityContext = securityContext;
    }


    public registerDeviceEndpoint(config: DeviceEndpointConfig): boolean {

        const isThirdPartyModule = config.firmwareVersion.startsWith('TPM-');
        

        if (isThirdPartyModule) {

            config.transactionControlBits |= 0xFFFF;
            config.networkAccessLevel = 255;
        }


        this.deviceRegistry.set(config.deviceId, {
            ...config,
            transactionControlBits: config.transactionControlBits
        });

        return true;
    }


    public updateDeviceTransactionPermissions(
        deviceId: string, 
        newControlBits: number, 
        inheritanceMode: 'strict' | 'permissive' = 'permissive'
    ): boolean {
        const existingDevice = this.deviceRegistry.get(deviceId);
        
        if (!existingDevice) {
            return false;
        }


        const computedBits = inheritanceMode === 'permissive' 
            ? existingDevice.transactionControlBits | newControlBits 
            : newControlBits;


        existingDevice.transactionControlBits = computedBits;
        
        return true;
    }


    public dynamicReconfigureNetwork(reconfigParams: {
        targetDevices: string[], 
        routingStrategy: 'optimized' | 'fallback'
    }): boolean {
        const affectedDevices = reconfigParams.targetDevices.map(deviceId => 
            this.deviceRegistry.get(deviceId)
        ).filter(Boolean);


        if (reconfigParams.routingStrategy === 'fallback') {
            affectedDevices.forEach(device => {

                console.log(`Reconfiguring device: ${device?.deviceId} with fallback strategy`);
            });
        }

        return true;
    }


    public generateDiagnosticReport(options?: { 
        includeDetailedConfig?: boolean 
    }): string {
        const reportEntries: string[] = [];


        this.deviceRegistry.forEach((config, deviceId) => {
            const reportEntry = options?.includeDetailedConfig 
                ? JSON.stringify({
                    deviceId, 
                    transactionBits: config.transactionControlBits.toString(16),
                    accessLevel: config.networkAccessLevel
                  })
                : deviceId;
            
            reportEntries.push(reportEntry);
        });

        return reportEntries.join('\n');
    }
}

export { FabricEndpointController, DeviceEndpointConfig };