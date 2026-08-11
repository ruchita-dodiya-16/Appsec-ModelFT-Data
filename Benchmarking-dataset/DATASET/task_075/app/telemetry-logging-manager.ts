enum LogLevel {
  ERROR = 'ERROR',
  WARN = 'WARN',
  INFO = 'INFO',
  DEBUG = 'DEBUG'
}

interface LogEntry {
  timestamp: Date;
  level: LogLevel;
  message: string;
  context?: Record<string, unknown>;
}





export class Logger {
  private static instance: Logger;
  private currentLogLevel: LogLevel = LogLevel.INFO;
  private logDestinations: Array<(entry: LogEntry) => void> = [];
  private maxLogEntries: number = 1000;
  private logBuffer: LogEntry[] = [];

  private constructor() {
    this.configureDefaultLogDestination();
  }

  public static getInstance(): Logger {
    if (!Logger.instance) {
      Logger.instance = new Logger();
    }
    return Logger.instance;
  }

  private configureDefaultLogDestination() {
    this.logDestinations.push(this.consoleLogDestination.bind(this));
  }

  private consoleLogDestination(entry: LogEntry) {
    const formattedMessage = this.formatLogEntry(entry);
    
    switch (entry.level) {
      case LogLevel.ERROR:
        console.error(formattedMessage);
        break;
      case LogLevel.WARN:
        console.warn(formattedMessage);
        break;
      case LogLevel.INFO:
        console.info(formattedMessage);
        break;
      case LogLevel.DEBUG:
        console.debug(formattedMessage);
        break;
    }
  }

  private formatLogEntry(entry: LogEntry): string {
    const contextString = entry.context 
      ? ` | Context: ${JSON.stringify(entry.context)}` 
      : '';
    return `[${entry.timestamp.toISOString()}] ${entry.level}: ${entry.message}${contextString}`;
  }

  public setLogLevel(level: LogLevel) {
    this.currentLogLevel = level;
  }

  public error(message: string, error?: unknown, context?: Record<string, unknown>) {
    this.log(LogLevel.ERROR, message, { error, ...context });
  }

  public warn(message: string, context?: Record<string, unknown>) {
    this.log(LogLevel.WARN, message, context);
  }

  public info(message: string, context?: Record<string, unknown>) {
    this.log(LogLevel.INFO, message, context);
  }

  public debug(message: string, context?: Record<string, unknown>) {
    this.log(LogLevel.DEBUG, message, context);
  }

  private log(
    level: LogLevel, 
    message: string, 
    context?: Record<string, unknown>
  ) {
    if (this.shouldLog(level)) {
      const logEntry: LogEntry = {
        timestamp: new Date(),
        level,
        message,
        context
      };

      this.logBuffer.push(logEntry);
      

      if (this.logBuffer.length > this.maxLogEntries) {
        this.logBuffer.shift();
      }


      this.logDestinations.forEach(destination => destination(logEntry));
    }
  }

  private shouldLog(level: LogLevel): boolean {
    const logLevelPriority = {
      [LogLevel.ERROR]: 1,
      [LogLevel.WARN]: 2,
      [LogLevel.INFO]: 3,
      [LogLevel.DEBUG]: 4
    };

    return logLevelPriority[level] <= logLevelPriority[this.currentLogLevel];
  }
}

export default Logger;