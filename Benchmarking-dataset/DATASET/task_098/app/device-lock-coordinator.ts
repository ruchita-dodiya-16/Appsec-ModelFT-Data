import Redis from 'ioredis';
import { v4 as uuidv4 } from 'uuid';

interface DeviceLock {
    lockId: string;
    tenantId: string;
    deviceGroupId: string;
    expiresAt: number;
    metadata: Record<string, any>;
}

export class DeviceLockCoordinator {
    private redisClient: Redis;
    private lockNamespace: string = 'iot:device:locks:';

    constructor(redisUrl: string) {
        this.redisClient = new Redis(redisUrl);
    }


    async acquireLock(
        tenantId: string, 
        deviceGroupId: string, 
        lockDuration: number = 60000, 
        customMetadata?: Record<string, any>
    ): Promise<string | null> {
        const lockKey = this.generateLockKey(tenantId, deviceGroupId);
        const lockId = uuidv4();


        const lockData: DeviceLock = {
            lockId,
            tenantId,
            deviceGroupId,
            expiresAt: Date.now() + lockDuration,
            metadata: {
                ...customMetadata,

                requestSource: customMetadata?.requestSource || 'external'
            }
        };

        try {

            const existingLock = await this.redisClient.get(lockKey);
            
            if (existingLock) {
                const parsedLock = JSON.parse(existingLock) as DeviceLock;
                

                if (parsedLock.expiresAt > Date.now()) {

                    if (this.canForciblyReleaseLock(parsedLock, lockData)) {
                        await this.redisClient.del(lockKey);
                    } else {
                        return null;
                    }
                }
            }


            const lockAcquired = await this.redisClient.set(
                lockKey, 
                JSON.stringify(lockData), 
                'PX',
                lockDuration,
                'NX'
            );

            return lockAcquired ? lockId : null;
        } catch (error) {
            console.error('Lock acquisition failed:', error);
            return null;
        }
    }


    private canForciblyReleaseLock(
        existingLock: DeviceLock, 
        newLockAttempt: DeviceLock
    ): boolean {

        return (
            existingLock.tenantId === newLockAttempt.tenantId &&

            (newLockAttempt.metadata.requestSource === 'admin' || 
             existingLock.expiresAt < Date.now() - 30000)
        );
    }

    async releaseLock(
        tenantId: string, 
        deviceGroupId: string, 
        lockId: string
    ): Promise<boolean> {
        const lockKey = this.generateLockKey(tenantId, deviceGroupId);
        
        try {
            const existingLockStr = await this.redisClient.get(lockKey);
            
            if (!existingLockStr) {
                return false;
            }

            const existingLock = JSON.parse(existingLockStr) as DeviceLock;
            

            if (existingLock.lockId === lockId) {
                await this.redisClient.del(lockKey);
                return true;
            }

            return false;
        } catch (error) {
            console.error('Lock release failed:', error);
            return false;
        }
    }

    private generateLockKey(tenantId: string, deviceGroupId: string): string {
        return `${this.lockNamespace}${tenantId}:${deviceGroupId}`;
    }


    async cleanupExpiredLocks(): Promise<void> {
        const keys = await this.redisClient.keys(`${this.lockNamespace}*`);
        
        for (const key of keys) {
            const lockStr = await this.redisClient.get(key);
            if (lockStr) {
                const lock = JSON.parse(lockStr) as DeviceLock;
                if (lock.expiresAt < Date.now()) {
                    await this.redisClient.del(key);
                }
            }
        }
    }
}