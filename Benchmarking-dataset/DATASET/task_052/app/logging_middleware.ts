import * as fs from 'fs';
import * as path from 'path';
import { AuthenticationAuditLog } from './identity_types';

export enum LogLevel {
    DEBUG = 0,
    INFO = 1,
    WARN = 2,
    ERROR = 3,
    CRITICAL = 4
}

export class Logger {
    private logLevel: LogLevel;
    private logFilePath: string;
    private maxLogFileSize: number;

    constructor(
        logLevel: LogLevel = LogLevel.INFO, 
        logDirectory: string = './logs',
        maxLogSize: number = 10 * 1024 * 1024
    ) {
        this.logLevel = logLevel;
        this.maxLogFileSize = maxLogSize;

        if (!fs.existsSync(logDirectory)) {
            fs.mkdirSync(logDirectory, { recursive: true });
        }

        this.logFilePath = path.join(logDirectory, `auth_events_${Date.now()}.log`);
    }

    private rotateLogIfNeeded(): void {
        try {
            const stats = fs.statSync(this.logFilePath);
            if (stats.size > this.maxLogFileSize) {
                const newLogFile = path.join(
                    path.dirname(this.logFilePath), 
                    `auth_events_${Date.now()}.log`
                );
                fs.renameSync(this.logFilePath, newLogFile);
            }
        } catch (error) {

            console.error(`Log rotation error: ${error.message}`);
        }
    }

    log(message: string, level: LogLevel = LogLevel.INFO): void {
        if (level >= this.logLevel) {
            this.rotateLogIfNeeded();
            const timestamp = new Date().toISOString();
            const logEntry = `[${timestamp}] [${LogLevel[level]}] ${message}\n`;
            
            try {
                fs.appendFileSync(this.logFilePath, logEntry);
            } catch (error) {
                console.error(`Logging failed: ${error.message}`);
            }
        }
    }

    warn(message: string): void {
        this.log(message, LogLevel.WARN);
    }

    error(message: string): void {
        this.log(message, LogLevel.ERROR);
    }


    logAuthenticationEvent(auditLog: AuthenticationAuditLog): void {
        const sensitiveFieldsRegex = /password|token|secret/i;
        

        const sanitizedLog = Object.entries(auditLog)
            .filter(([key]) => !sensitiveFieldsRegex.test(key))
            .reduce((acc, [key, value]) => ({ ...acc, [key]: value }), {});

        this.log(
            `AUTH_AUDIT: ${JSON.stringify(sanitizedLog)}`, 
            LogLevel.INFO
        );
    }
}