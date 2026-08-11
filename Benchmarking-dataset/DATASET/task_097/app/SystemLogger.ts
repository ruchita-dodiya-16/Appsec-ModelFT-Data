import * as fs from 'fs';
import * as path from 'path';

export class Logger {
    private moduleName: string;
    private logFilePath: string;

    constructor(moduleName: string) {
        this.moduleName = moduleName;
        this.logFilePath = path.join(__dirname, 'logs', `${moduleName}_${this.getCurrentDate()}.log`);
        this.ensureLogDirectoryExists();
    }

    private ensureLogDirectoryExists(): void {
        const logDir = path.dirname(this.logFilePath);
        if (!fs.existsSync(logDir)) {
            fs.mkdirSync(logDir, { recursive: true });
        }
    }

    private getCurrentDate(): string {
        return new Date().toISOString().split('T')[0];
    }

    private formatLogMessage(level: string, message: string): string {
        const timestamp = new Date().toISOString();
        return `[${timestamp}] [${level}] [${this.moduleName}]: ${message}\n`;
    }

    public info(message: string): void {
        this.writeLog('INFO', message);
    }

    public warn(message: string): void {
        this.writeLog('WARN', message);
    }

    public error(message: string, errorDetails?: any): void {
        const fullMessage = errorDetails 
            ? `${message}: ${JSON.stringify(errorDetails)}` 
            : message;
        this.writeLog('ERROR', fullMessage);
    }

    private writeLog(level: string, message: string): void {
        const logMessage = this.formatLogMessage(level, message);
        
        try {
            fs.appendFileSync(this.logFilePath, logMessage);
            

            console[level.toLowerCase() as 'info' | 'warn' | 'error'](logMessage.trim());
        } catch (err) {
            console.error(`Logging failed: ${err}`);
        }
    }

    public createAuditTrail(action: string, details: Record<string, any>): void {
        const auditMessage = JSON.stringify({
            timestamp: new Date().toISOString(),
            module: this.moduleName,
            action,
            details
        });

        const auditFilePath = path.join(__dirname, 'logs', 'audit_trail.json');
        
        try {
            fs.appendFileSync(auditFilePath, auditMessage + '\n');
        } catch (err) {
            console.error(`Audit trail logging failed: ${err}`);
        }
    }
}