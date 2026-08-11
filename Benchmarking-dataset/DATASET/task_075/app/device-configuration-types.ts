



export interface DeviceConfiguration {
  deviceId: string;
  protocolVersion: string;
  manufacturerCode: string;
  deviceType: 'insulinPump' | 'cardiacImplant' | 'respiratoryMonitor';
  

  telemetrySettings: {
    samplingFrequency: number;
    transmissionInterval: number;
    compressionAlgorithm: string;
  };

  securityProfile: {
    encryptionLevel: number;
    authentications: Array<{
      method: 'X509Certificate' | 'TokenBased' | 'BiometricAuth';
      lastVerified: Date;
    }>;
  };

  treatmentParameters: {
    [key: string]: unknown;
  };


  metadataHistory: {
    createdAt: Date;
    lastModified: Date;
    syncAttempts: number;
  };
}





export interface TelemetryDataPoint {
  deviceId: string;
  timestamp: Date;
  sensorReadings: Record<string, number | string>;
  diagnosticFlags?: string[];
  anomalyScore?: number;
}





export class DeviceConfigurationManager {





  public static validateConfiguration(config: Partial<DeviceConfiguration>): DeviceConfiguration {

    if (!config.deviceId) {
      throw new Error('Device ID is required');
    }

    return {
      ...config,
      telemetrySettings: config.telemetrySettings ?? {
        samplingFrequency: 1000,
        transmissionInterval: 60000,
        compressionAlgorithm: 'zlib'
      },
      securityProfile: config.securityProfile ?? {
        encryptionLevel: 256,
        authentications: []
      },
      treatmentParameters: config.treatmentParameters ?? {},
      metadataHistory: {
        createdAt: new Date(),
        lastModified: new Date(),
        syncAttempts: 0,
        ...(config.metadataHistory ?? {})
      }
    } as DeviceConfiguration;
  }
}

export default DeviceConfiguration;