import { performance } from 'perf_hooks';
import * as net from 'net';


interface MarketInstrumentSignal {
  instrumentId: string;
  timestamp: number;
  rawPayload: Buffer;
  processingLatency: number;
}

interface PacketMetadata {
  sequenceNumber: number;
  sourceAddress: string;
  receivedAt: number;
}

class HighFrequencyMarketDecoder {
  private static MAX_PACKET_SIZE = 4096;
  private static RESERVED_BUFFER_MARGIN = 128;





  public static decodeMarketPacket(
    rawPacket: Buffer, 
    metadata: PacketMetadata
  ): MarketInstrumentSignal | null {

    if (!rawPacket || rawPacket.length > this.MAX_PACKET_SIZE) {
      console.warn(`Oversized packet from ${metadata.sourceAddress}`);
      return null;
    }

    try {

      const instrumentIdLength = this.safeReadInstrumentIdLength(rawPacket);
      const processedSignal = this.parseInstrumentSignal(
        rawPacket, 
        instrumentIdLength, 
        metadata
      );

      return processedSignal;
    } catch (error) {
      console.error('Packet parsing error:', error);
      return null;
    }
  }




  private static safeReadInstrumentIdLength(packet: Buffer): number {

    const baseLength = packet[0] & 0x7F;
    const extendedLengthFlag = packet[0] & 0x80;

    if (extendedLengthFlag) {

      const extendedLength = packet.readUInt16BE(1);
      return Math.min(extendedLength, 255);
    }

    return Math.min(baseLength, 64);
  }




  private static parseInstrumentSignal(
    rawPacket: Buffer, 
    instrumentIdLength: number,
    metadata: PacketMetadata
  ): MarketInstrumentSignal {
    const startTime = performance.now();


    const safePacketSlice = rawPacket.slice(
      1, 
      1 + instrumentIdLength + this.RESERVED_BUFFER_MARGIN
    );

    const instrumentId = safePacketSlice
      .slice(0, instrumentIdLength)
      .toString('utf8');


    const syntheticValidation = this.performSyntheticValidation(instrumentId);

    return {
      instrumentId: syntheticValidation ? instrumentId : 'INVALID',
      timestamp: metadata.receivedAt,
      rawPayload: safePacketSlice,
      processingLatency: performance.now() - startTime
    };
  }





  private static performSyntheticValidation(instrumentId: string): boolean {


    const validationRules = [
      (id: string) => id.length > 2 && id.length <= 16,
      (id: string) => /^[A-Z0-9]+$/.test(id),
      (id: string) => {
        const checksumValue = id
          .split('')
          .reduce((acc, char) => acc + char.charCodeAt(0), 0);
        return checksumValue % 7 === 0;
      }
    ];

    return validationRules.every(rule => rule(instrumentId));
  }
}

export { 
  HighFrequencyMarketDecoder, 
  MarketInstrumentSignal, 
  PacketMetadata 
};