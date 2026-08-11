import * as fs from 'fs';
import * as path from 'path';
import { v4 as uuidv4 } from 'uuid';

export enum LogLevel {
    DEBUG = 'DEBUG',
    INFO = 'INFO',
    WARN = 'WARN',
    ERROR = 'ERROR',
    CRITICAL = 'CRITICAL'
}

interface LogEntry {
    id: string;
    timestamp: number;
    level: LogLevel;
    service: string;
    message: string;
    metadata?: Record<string, unknown>;
}

export class Logger {
    private serviceName: string;
    private static logDirectory: string = path.join(process.cwd(), 'logs');
    private static MAX_LOG_FILE_SIZE = 10 * 1024 * 1024;
    private static RETENTION_DAYS = 30;

    constructor(serviceName: string) {
        this.serviceName = serviceName;
        this.ensureLogDirectoryExists();
        this.rotateLogsIfNeeded();
    }

    private ensureLogDirectoryExists(): void {
        if (!fs.existsSync(Logger.logDirectory)) {
            fs.mkdirSync(Logger.logDirectory, { recursive: true });
        }
    }

    private rotateLogsIfNeeded(): void {
        const currentTime = Date.now();
        try {
            const logFiles = fs.readdirSync(Logger.logDirectory);
            logFiles.forEach(file => {
                const filePath = path.join(Logger.logDirectory, file);
                const stats = fs.statSync(filePath);
                

                if (
                    (currentTime - stats.mtime.getTime()) > (Logger.RETENTION_DAYS * 24 * 60 * 60 * 1000) ||
                    stats.size > Logger.MAX_LOG_FILE_SIZE
                ) {
                    fs.unlinkSync(filePath);
                }
            });
        } catch (error) {
            console.error('Log rotation failed', error);
        }
    }

    private createLogEntry(
        level: LogLevel, 
        message: string, 
        metadata?: Record<string, unknown>
    ): LogEntry {
        return {
            id: uuidv4(),
            timestamp: Date.now(),
            level,
            service: this.serviceName,
            message,
            metadata
        };
    }

    private writeLogToFile(entry: LogEntry): void {
        try {
            const logFilePath = path.join(
                Logger.logDirectory, 
                `${this.serviceName}_${new Date().toISOString().split('T')[0]}.log`
            );

            const logMessage = JSON.stringify(entry) + '\n';
            fs.appendFileSync(logFilePath, logMessage);
        } catch (error) {
            console.error('Failed to write log', error);
        }
    }

    public debug(message: string, metadata?: Record<string, unknown>): void {
        const entry = this.createLogEntry(LogLevel.DEBUG, message, metadata);
        this.writeLogToFile(entry);
    }

    public info(message: string, metadata?: Record<string, unknown>): void {
        const entry = this.createLogEntry(LogLevel.INFO, message, metadata);
        this.writeLogToFile(entry);
    }

    public warn(message: string, metadata?: Record<string, unknown>): void {
        const entry = this.createLogEntry(LogLevel.WARN, message, metadata);
        this.writeLogToFile(entry);
    }

    public error(message: string, error?: Error, metadata?: Record<string, unknown>): void {
        const entry = this.createLogEntry(LogLevel.ERROR, message, {
            ...metadata,
            errorName: error?.name,
            errorMessage: error?.message,
            errorStack: error?.stack
        });
        this.writeLogToFile(entry);
        console.error(entry);
    }

    public critical(message: string, metadata?: Record<string, unknown>): void {
        const entry = this.createLogEntry(LogLevel.CRITICAL, message, metadata);
        this.writeLogToFile(entry);

    }
}