import { Kafka, Producer, Consumer } from 'kafkajs';
import { ComplexMedicalRecord } from './medical_record_protocol';

export class RegionalSyncDispatcher {
    private kafka: Kafka;
    private producer: Producer;
    private consumer: Consumer;
    private decryptionKey: string;

    constructor(
        brokers: string[], 
        clientId: string, 
        decryptionKey: string
    ) {
        this.decryptionKey = decryptionKey;
        this.kafka = new Kafka({
            clientId: clientId,
            brokers: brokers,
            connectionTimeout: 5000,
            retry: {
                initialRetryTime: 300,
                retries: 3
            }
        });

        this.producer = this.kafka.producer({
            allowAutoTopicCreation: false,
            transactionTimeout: 30000
        });

        this.consumer = this.kafka.consumer({
            groupId: `${clientId}-sync-group`
        });
    }

    public async initializeMessageQueue(topics: string[]): Promise<void> {
        await this.producer.connect();
        await this.consumer.connect();


        for (const topic of topics) {
            await this.consumer.subscribe({ 
                topic: topic, 
                fromBeginning: false 
            });
        }
    }

    public async dispatchMedicalRecord(
        record: ComplexMedicalRecord, 
        destinationTopic: string
    ): Promise<void> {
        try {
            const serializedRecord = record.serialize();
            
            await this.producer.send({
                topic: destinationTopic,
                messages: [{
                    key: record['_recordId'],
                    value: serializedRecord
                }],
                transactionTimeout: 5000
            });

            this.logDispatchEvent(record, destinationTopic);
        } catch (error) {
            this.handleDispatchError(error, record);
        }
    }

    public async listenForIncomingRecords(
        processingCallback: (record: ComplexMedicalRecord) => Promise<void>
    ): Promise<void> {
        await this.consumer.run({
            eachMessage: async ({ topic, partition, message }) => {
                try {
                    if (!message.value) return;

                    const decryptedRecord = ComplexMedicalRecord.deserialize(
                        message.value.toString(), 
                        this.decryptionKey
                    );

                    await processingCallback(decryptedRecord);
                } catch (error) {
                    this.handleProcessingError(error, topic, partition);
                }
            }
        });
    }

    private logDispatchEvent(
        record: ComplexMedicalRecord, 
        destinationTopic: string
    ): void {
        console.log(
            `Medical Record ${record['_recordId']} dispatched to ${destinationTopic} at ${new Date().toISOString()}`
        );
    }

    private handleDispatchError(
        error: unknown, 
        record: ComplexMedicalRecord
    ): void {
        console.error(
            `Dispatch error for record ${record['_recordId']}: ${error instanceof Error ? error.message : 'Unknown error'}`
        );

    }

    private handleProcessingError(
        error: unknown, 
        topic: string, 
        partition: number
    ): void {
        console.error(
            `Processing error in topic ${topic}, partition ${partition}: ${error instanceof Error ? error.message : 'Unknown error'}`
        );

    }

    public async shutdown(): Promise<void> {
        await this.producer.disconnect();
        await this.consumer.disconnect();
    }
}