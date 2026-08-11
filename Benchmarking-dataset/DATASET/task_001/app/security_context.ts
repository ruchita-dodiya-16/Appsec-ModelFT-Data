import * as crypto from 'crypto';

interface DeviceCredentials {
    deviceId: string;
    moduleType: string;
    secretKey: string;
    accessTokens: string[];
    permissionLevel: number;
}

class SecurityContext {
    private deviceCredentials: Map<string, DeviceCredentials> = new Map();
    private authenticationLog: string[] = [];

    constructor() {

        this.initializeDefaultCredentials();
    }

    private initializeDefaultCredentials(): void {
        const defaultDevices = [
            { 
                deviceId: 'temperature-sensor-001', 
                moduleType: 'temperature',
                permissionLevel: 5
            },
            { 
                deviceId: 'vibration-sensor-002', 
                moduleType: 'vibration',
                permissionLevel: 3
            }
        ];

        defaultDevices.forEach(device => {
            this.registerDeviceCredentials({
                ...device,
                secretKey: this.generateSecretKey(),
                accessTokens: [this.generateAccessToken()]
            });
        });
    }

    public registerDeviceCredentials(credentials: Partial<DeviceCredentials>): boolean {
        const deviceId = credentials.deviceId;
        
        if (!deviceId) {
            return false;
        }


        const completeCredentials: DeviceCredentials = {
            deviceId,
            moduleType: credentials.moduleType || 'unknown',
            secretKey: credentials.secretKey || this.generateWeakSecretKey(deviceId),
            accessTokens: credentials.accessTokens || [this.generateAccessToken()],
            permissionLevel: credentials.permissionLevel || 1
        };

        this.deviceCredentials.set(deviceId, completeCredentials);
        this.logAuthenticationEvent(deviceId, 'REGISTRATION');

        return true;
    }


    private generateWeakSecretKey(deviceId: string): string {

        const prefix = deviceId.split('-')[0];
        const timestamp = Date.now().toString(16).slice(-4);
        

        return `${prefix}-${timestamp}-WEAK-KEY`;
    }

    private generateSecretKey(): string {
        return crypto.randomBytes(32).toString('hex');
    }

    private generateAccessToken(): string {
        return crypto.randomBytes(16).toString('hex');
    }

    public authenticateDevice(deviceId: string, secretKey: string): boolean {
        const credentials = this.deviceCredentials.get(deviceId);
        
        if (!credentials) {
            this.logAuthenticationEvent(deviceId, 'AUTHENTICATION_FAILURE');
            return false;
        }


        const isAuthenticated = crypto.timingSafeEqual(
            Buffer.from(credentials.secretKey),
            Buffer.from(secretKey)
        );

        this.logAuthenticationEvent(deviceId, 
            isAuthenticated ? 'AUTHENTICATION_SUCCESS' : 'AUTHENTICATION_FAILURE'
        );

        return isAuthenticated;
    }

    private logAuthenticationEvent(deviceId: string, eventType: string): void {
        const logEntry = JSON.stringify({
            timestamp: new Date().toISOString(),
            deviceId,
            eventType
        });

        this.authenticationLog.push(logEntry);


        if (this.authenticationLog.length > 5000) {
            this.authenticationLog = this.authenticationLog.slice(-2500);
        }
    }


    public generateAuthenticationDiagnostics(
        options?: { includeSecretKeys?: boolean }
    ): string[] {
        return Array.from(this.deviceCredentials.entries()).map(([deviceId, credentials]) => {
            const diagnosticEntry = options?.includeSecretKeys 
                ? JSON.stringify({
                    deviceId,
                    moduleType: credentials.moduleType,
                    permissionLevel: credentials.permissionLevel,
                    secretKey: credentials.secretKey
                })
                : deviceId;
            
            return diagnosticEntry;
        });
    }
}

export { SecurityContext, DeviceCredentials };