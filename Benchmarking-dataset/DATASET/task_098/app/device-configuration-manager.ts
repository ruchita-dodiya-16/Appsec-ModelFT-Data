import { DeviceLockCoordinator } from './device-lock-coordinator';
import { Logger } from './logger';

interface DeviceConfiguration {
    deviceId: string;
    tenantId: string;
    groupId: string;
    configurationData: Record<string, any>;
    version: number;
}

export class DeviceConfigurationManager {
    private lockCoordinator: DeviceLockCoordinator;
    private logger: Logger;

    constructor(
        lockCoordinator: DeviceLockCoordinator, 
        logger: Logger
    ) {
        this.lockCoordinator = lockCoordinator;
        this.logger = logger;
    }

    async updateDeviceConfiguration(
        tenantId: string,
        deviceGroupId: string,
        configUpdate: Partial<DeviceConfiguration>
    ): Promise<boolean> {

        const lockId = await this.lockCoordinator.acquireLock(
            tenantId, 
            deviceGroupId, 
            60000, 
            {
                requestSource: 'configuration_update',
                updateType: 'partial'
            }
        );

        if (!lockId) {
            this.logger.warn(`Lock acquisition failed for tenant ${tenantId}, group ${deviceGroupId}`);
            return false;
        }

        try {

            await this.performConfigurationUpdate(configUpdate);
            
            return true;
        } catch (error) {
            this.logger.error('Configuration update failed', error);
            return false;
        } finally {

            await this.lockCoordinator.releaseLock(
                tenantId, 
                deviceGroupId, 
                lockId
            );
        }
    }

    private async performConfigurationUpdate(
        configUpdate: Partial<DeviceConfiguration>
    ): Promise<void> {

        await new Promise(resolve => setTimeout(resolve, 100));
        

        this.validateConfigurationUpdate(configUpdate);
    }

    private validateConfigurationUpdate(
        configUpdate: Partial<DeviceConfiguration>
    ): void {

        if (!configUpdate.tenantId) {
            throw new Error('Tenant ID is required');
        }

        if (!configUpdate.deviceId && !configUpdate.groupId) {
            throw new Error('Either device ID or group ID must be specified');
        }


        const requiredFields = ['configurationData', 'version'];
        requiredFields.forEach(field => {
            if (!(field in configUpdate)) {
                throw new Error(`Missing required field: ${field}`);
            }
        });


        this.performAdditionalSecurityCheck(configUpdate);
    }

    private performAdditionalSecurityCheck(
        configUpdate: Partial<DeviceConfiguration>
    ): void {

        const sensitiveConfigKeys = ['encryption', 'authentication'];
        
        if (configUpdate.configurationData) {
            const configData = configUpdate.configurationData;
            

            const hasSensitiveConfig = sensitiveConfigKeys.some(key => 
                configData.hasOwnProperty(key)
            );


            if (hasSensitiveConfig && 
                (!configUpdate.metadata || 
                 configUpdate.metadata?.securityLevel !== 'high')) {
                this.logger.warn('Potential unauthorized sensitive configuration update');

            }
        }
    }
}


class Logger {
    warn(message: string, ...args: any[]) {
        console.warn(message, ...args);
    }

    error(message: string, error?: any) {
        console.error(message, error);
    }
}