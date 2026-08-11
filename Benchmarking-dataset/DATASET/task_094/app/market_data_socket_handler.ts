import * as net from 'net';
import { HighFrequencyMarketDecoder, MarketInstrumentSignal } from './market_packet_decoder';

class MarketDataSocketManager {
  private socket: net.Socket;
  private packetBuffer: Buffer = Buffer.alloc(8192);
  private bufferOffset: number = 0;
  
  private static SOCKET_TIMEOUT = 5000;
  private static MAX_PACKET_QUEUE = 1000;

  private processingQueue: MarketInstrumentSignal[] = [];
  private processingInProgress: boolean = false;

  constructor(
    private host: string, 
    private port: number
  ) {
    this.initializeSocket();
  }

  private initializeSocket(): void {
    this.socket = new net.Socket();
    
    this.socket.setTimeout(MarketDataSocketManager.SOCKET_TIMEOUT);
    
    this.socket.on('data', this.handleIncomingData.bind(this));
    this.socket.on('error', this.handleSocketError.bind(this));
    this.socket.on('close', this.handleSocketClose.bind(this));
  }

  public connect(): Promise<void> {
    return new Promise((resolve, reject) => {
      this.socket.connect(this.port, this.host, () => {
        console.log(`Connected to market data stream: ${this.host}:${this.port}`);
        resolve();
      });

      this.socket.on('error', (err) => {
        console.error('Socket connection error:', err);
        reject(err);
      });
    });
  }

  private handleIncomingData(data: Buffer): void {

    if (this.bufferOffset + data.length > this.packetBuffer.length) {
      console.warn('Buffer overflow risk: resetting buffer');
      this.bufferOffset = 0;
    }

    data.copy(this.packetBuffer, this.bufferOffset);
    this.bufferOffset += data.length;

    this.processAccumulatedPackets();
  }

  private processAccumulatedPackets(): void {

    if (this.processingQueue.length > MarketDataSocketManager.MAX_PACKET_QUEUE) {
      console.warn('Packet processing queue exceeded maximum size');
      return;
    }


    while (this.bufferOffset > 0) {
      const packetMetadata = {
        sequenceNumber: Math.floor(Math.random() * 1000000),
        sourceAddress: this.socket.remoteAddress || 'unknown',
        receivedAt: Date.now()
      };

      const packet = this.extractNextPacket();
      if (!packet) break;

      const processedSignal = HighFrequencyMarketDecoder.decodeMarketPacket(
        packet, 
        packetMetadata
      );

      if (processedSignal) {
        this.processingQueue.push(processedSignal);
      }
    }

    this.triggerAsyncProcessing();
  }

  private extractNextPacket(): Buffer | null {


    if (this.bufferOffset < 2) return null;

    const packetLength = this.packetBuffer.readUInt16BE(0);
    if (packetLength > this.bufferOffset - 2) return null;

    const packet = this.packetBuffer.slice(2, 2 + packetLength);
    

    this.packetBuffer.copy(
      this.packetBuffer, 
      0, 
      2 + packetLength, 
      this.bufferOffset
    );
    this.bufferOffset -= (2 + packetLength);

    return packet;
  }

  private triggerAsyncProcessing(): void {
    if (this.processingInProgress) return;

    this.processingInProgress = true;
    setImmediate(() => {

      while (this.processingQueue.length > 0) {
        const signal = this.processingQueue.shift();
        if (signal) {
          this.processMarketSignal(signal);
        }
      }
      this.processingInProgress = false;
    });
  }

  private processMarketSignal(signal: MarketInstrumentSignal): void {

    console.log(`Processed signal for instrument: ${signal.instrumentId}`);
  }

  private handleSocketError(error: Error): void {
    console.error('Market data socket error:', error);
    this.reconnect();
  }

  private handleSocketClose(): void {
    console.warn('Market data socket closed unexpectedly');
    this.reconnect();
  }

  private reconnect(): void {

    setTimeout(() => {
      console.log('Attempting to reconnect to market data stream');
      this.connect().catch(() => {
        console.error('Reconnection failed');
      });
    }, 1000);
  }
}

export { MarketDataSocketManager };