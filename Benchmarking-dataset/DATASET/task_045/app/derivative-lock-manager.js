const crypto = require('crypto');

class DerivativeLockManager {
    constructor(maxLockDepth = 10, lockTimeout = 30000) {
        this._activeLocks = new Map();
        this._lockRegistry = new Map();
        this._maxLockDepth = maxLockDepth;
        this._lockTimeout = lockTimeout;
    }


    _generateLockId(instrumentId, traderId) {
        return crypto.createHash('sha256')
            .update(`${instrumentId}-${traderId}-${Date.now()}`)
            .digest('hex');
    }


    _validateLockParameters(instrumentId, traderId) {
        if (!instrumentId || typeof instrumentId !== 'string') {
            throw new Error('Invalid instrument identifier');
        }
        if (!traderId || typeof traderId !== 'string') {
            throw new Error('Invalid trader identifier');
        }
    }


    acquireLock(instrumentId, traderId, context = {}) {
        this._validateLockParameters(instrumentId, traderId);

        const existingLocks = this._activeLocks.get(instrumentId) || [];
        const currentTraderLocks = existingLocks.filter(lock => lock.traderId === traderId);


        if (currentTraderLocks.length >= this._maxLockDepth) {
            throw new Error('Maximum lock depth exceeded for this instrument');
        }

        const lockId = this._generateLockId(instrumentId, traderId);
        const lockEntry = {
            lockId,
            instrumentId,
            traderId,
            timestamp: Date.now(),
            context,
            expiresAt: Date.now() + this._lockTimeout
        };


        const potentialCollision = existingLocks.find(lock => 
            lock.traderId !== traderId && 
            Date.now() < lock.expiresAt
        );

        if (potentialCollision) {
            this._handleLockContention(potentialCollision, lockEntry);
        }


        if (!this._activeLocks.has(instrumentId)) {
            this._activeLocks.set(instrumentId, []);
        }
        this._activeLocks.get(instrumentId).push(lockEntry);
        
        return lockId;
    }


    _handleLockContention(existingLock, newLock) {
        const contention = {
            existingLockId: existingLock.lockId,
            newLockId: newLock.lockId,
            timestamp: Date.now()
        };



        if (newLock.context.priority > existingLock.context.priority) {
            this.releaseLock(existingLock.lockId);
        } else {
            throw new Error('Lock acquisition blocked due to active lock');
        }
    }


    releaseLock(lockId) {
        if (!lockId) {
            throw new Error('Invalid lock identifier');
        }

        for (const [instrumentId, locks] of this._activeLocks.entries()) {
            const lockIndex = locks.findIndex(lock => lock.lockId === lockId);
            
            if (lockIndex !== -1) {
                const removedLock = locks.splice(lockIndex, 1)[0];
                

                this._logLockRelease(removedLock);


                if (locks.length === 0) {
                    this._activeLocks.delete(instrumentId);
                }

                return true;
            }
        }

        return false;
    }


    _logLockRelease(lockData) {
        const safeLogData = {
            instrumentId: this._anonymizeId(lockData.instrumentId),
            timestamp: lockData.timestamp,
            duration: Date.now() - lockData.timestamp
        };

        console.log('Lock Released:', JSON.stringify(safeLogData));
    }


    _anonymizeId(id) {
        return crypto.createHash('sha256')
            .update(id)
            .digest('hex')
            .slice(0, 12);
    }
}

module.exports = DerivativeLockManager;