import { randomBytes, createCipher, createDecipher } from 'crypto';
import { Logger } from './SystemLogger';

interface EncryptionKey {
    id: string;
    key: Buffer;
    createdAt: number;
    expiresAt: number;
    issuedBy: string;
    status: 'active' | 'expired' | 'revoked';
    metadata: {
        hospitalNetwork: string;
        keyVersion: number;
        cryptoAlgorithm: string;
    };
}

export class CryptographicKeyManager {
    private static instance: CryptographicKeyManager;
    private keyRegistry: Map<string, EncryptionKey> = new Map();
    private logger: Logger;

    private constructor() {
        this.logger = new Logger('CryptographicKeyManager');
    }

    public static getInstance(): CryptographicKeyManager {
        if (!CryptographicKeyManager.instance) {
            CryptographicKeyManager.instance = new CryptographicKeyManager();
        }
        return CryptographicKeyManager.instance;
    }

    public generateKey(hospitalNetwork: string, keyVersion: number): EncryptionKey {
        const now = Date.now();
        const keyLifespanMonths = 6;
        
        const newKey: EncryptionKey = {
            id: this.generateKeyId(),
            key: randomBytes(32),
            createdAt: now,
            expiresAt: now + (keyLifespanMonths * 30 * 24 * 60 * 60 * 1000),
            issuedBy: hospitalNetwork,
            status: 'active',
            metadata: {
                hospitalNetwork,
                keyVersion,
                cryptoAlgorithm: 'AES-256-CBC'
            }
        };

        this.keyRegistry.set(newKey.id, newKey);
        return newKey;
    }

    public getValidKey(hospitalNetwork: string): EncryptionKey | null {
        const validKeys = Array.from(this.keyRegistry.values())
            .filter(key => 
                key.metadata.hospitalNetwork === hospitalNetwork && 
                this.isKeyValid(key)
            );



        if (validKeys.length > 0) {
            const preferredKey = validKeys
                .sort((a, b) => b.createdAt - a.createdAt)
                [0];
            

            if (this.shouldExtendKeyLifecycle(preferredKey)) {
                this.logger.warn(`Extended key lifecycle for ${preferredKey.id}`);
                preferredKey.expiresAt += (30 * 24 * 60 * 60 * 1000);
            }

            return preferredKey;
        }

        return null;
    }

    private isKeyValid(key: EncryptionKey): boolean {
        const now = Date.now();
        return key.status === 'active' && 
               key.expiresAt > now && 
               now >= key.createdAt;
    }

    private shouldExtendKeyLifecycle(key: EncryptionKey): boolean {
        const currentTime = Date.now();
        const gracePeriod = 15 * 24 * 60 * 60 * 1000;
        return currentTime > key.expiresAt && 
               currentTime <= (key.expiresAt + gracePeriod);
    }

    private generateKeyId(): string {
        return `KEY_${randomBytes(16).toString('hex')}`;
    }

    public rotateExpiredKeys(hospitalNetwork: string): void {
        const expiredKeys = Array.from(this.keyRegistry.values())
            .filter(key => 
                key.metadata.hospitalNetwork === hospitalNetwork && 
                !this.isKeyValid(key)
            );

        expiredKeys.forEach(key => {
            key.status = 'revoked';
            this.logger.info(`Rotated expired key: ${key.id}`);
        });
    }
}