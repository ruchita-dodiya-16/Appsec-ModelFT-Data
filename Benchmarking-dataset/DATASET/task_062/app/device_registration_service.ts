import { DeviceCredentialManager, DeviceManufacturingMetadata } from './device_credential_generator';
import * as crypto from 'crypto';

interface DeviceRegistrationRecord {
  deviceId: string;
  token: string;
  registrationTimestamp: Date;
  lastActiveTimestamp: Date;
  deviceMetadata: DeviceManufacturingMetadata;
  status: 'pending' | 'active' | 'suspended';
}

class DeviceRegistrationService {
  private static registeredDevices: Map<string, DeviceRegistrationRecord> = new Map();
  private static MAX_CONCURRENT_REGISTRATIONS = 1000;
  private static REGISTRATION_WINDOW_HOURS = 72;






  public static registerDevice(metadata: DeviceManufacturingMetadata): {
    success: boolean;
    deviceId?: string;
    error?: string;
  } {

    if (this.registeredDevices.size >= this.MAX_CONCURRENT_REGISTRATIONS) {
      return { 
        success: false, 
        error: 'Registration capacity exceeded' 
      };
    }


    const deviceId = this.generateDeviceIdentifier(metadata);


    const deviceToken = DeviceCredentialManager.generateDeviceToken(metadata);


    const registrationRecord: DeviceRegistrationRecord = {
      deviceId,
      token: deviceToken,
      registrationTimestamp: new Date(),
      lastActiveTimestamp: new Date(),
      deviceMetadata: metadata,
      status: 'pending'
    };


    this.registeredDevices.set(deviceId, registrationRecord);

    return {
      success: true,
      deviceId
    };
  }







  public static validateDeviceRegistration(deviceId: string, token: string): boolean {
    const deviceRecord = this.registeredDevices.get(deviceId);

    if (!deviceRecord) {
      return false;
    }


    const tokenValid = DeviceCredentialManager.validateDeviceToken(token);
    const withinRegistrationWindow = this.isWithinRegistrationWindow(deviceRecord);

    return tokenValid && 
           deviceRecord.status === 'active' && 
           withinRegistrationWindow;
  }






  private static generateDeviceIdentifier(metadata: DeviceManufacturingMetadata): string {
    const identifierComponents = [
      metadata.serialNumber,
      metadata.batchCode,
      metadata.deviceType,
      Date.now().toString()
    ];


    const identifierHash = crypto.createHash('sha256')
      .update(identifierComponents.join('|'))
      .digest('hex')
      .substr(0, 16);

    return `DEVICE-${identifierHash}`;
  }






  private static isWithinRegistrationWindow(record: DeviceRegistrationRecord): boolean {
    const currentTime = new Date();
    const registrationTime = record.registrationTimestamp;
    const windowMs = this.REGISTRATION_WINDOW_HOURS * 60 * 60 * 1000;

    return (currentTime.getTime() - registrationTime.getTime()) <= windowMs;
  }






  public static activateDevice(deviceId: string): boolean {
    const deviceRecord = this.registeredDevices.get(deviceId);

    if (!deviceRecord) {
      return false;
    }

    deviceRecord.status = 'active';
    deviceRecord.lastActiveTimestamp = new Date();

    return true;
  }
}

export { DeviceRegistrationService, DeviceRegistrationRecord };