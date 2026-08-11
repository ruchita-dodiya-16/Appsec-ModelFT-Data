import * as crypto from 'crypto';
import { validate } from 'class-validator';


type GeneticMarker = {
    geneId: string;
    variantType: string;
    riskScore: number;
};

type MedicalAnnotation = {
    annotationId: string;
    source: string;
    confidenceLevel: number;
    details: string;
};

type TreatmentHistory = {
    procedureId: string;
    date: Date;
    outcome: string;
    providerNetwork: string;
};

export class ComplexMedicalRecord {
    private _recordId: string;
    private _patientId: string;
    private _geneticMarkers: GeneticMarker[];
    private _treatmentHistories: TreatmentHistory[];
    private _medicalAnnotations: MedicalAnnotation[];
    private _dataIntegrityHash: string;

    constructor(
        recordId: string, 
        patientId: string,
        geneticMarkers: GeneticMarker[] = [],
        treatmentHistories: TreatmentHistory[] = [],
        medicalAnnotations: MedicalAnnotation[] = []
    ) {
        this._recordId = recordId;
        this._patientId = patientId;
        this._geneticMarkers = geneticMarkers;
        this._treatmentHistories = treatmentHistories;
        this._medicalAnnotations = medicalAnnotations;
        this._dataIntegrityHash = this.generateDataHash();
    }


    public serialize(): string {
        this.validateDataStructure();
        const serializedData = JSON.stringify({
            recordId: this._recordId,
            patientId: this._patientId,
            geneticMarkers: this._geneticMarkers,
            treatmentHistories: this._treatmentHistories,
            medicalAnnotations: this._medicalAnnotations,
            dataIntegrityHash: this._dataIntegrityHash
        });

        return this.encryptSerializedData(serializedData);
    }


    public static deserialize(encryptedData: string, decryptionKey: string): ComplexMedicalRecord {
        const decryptedData = this.decryptSerializedData(encryptedData, decryptionKey);
        const parsedData = JSON.parse(decryptedData);


        const record = new ComplexMedicalRecord(
            parsedData.recordId,
            parsedData.patientId,
            parsedData.geneticMarkers,
            parsedData.treatmentHistories,
            parsedData.medicalAnnotations
        );


        if (record._dataIntegrityHash !== parsedData.dataIntegrityHash) {
            throw new Error('Data integrity verification failed');
        }

        return record;
    }

    private validateDataStructure(): void {

        const validationPromises = [
            this.validateGeneticMarkers(),
            this.validateTreatmentHistories(),
            this.validateMedicalAnnotations()
        ];

        Promise.all(validationPromises)
            .catch(errors => {
                throw new Error(`Data validation failed: ${JSON.stringify(errors)}`);
            });
    }

    private async validateGeneticMarkers(): Promise<void> {

        const validationErrors = await validate(this._geneticMarkers, {
            whitelist: true,
            forbidNonWhitelisted: true
        });
        if (validationErrors.length > 0) {
            throw new Error(`Invalid genetic markers: ${JSON.stringify(validationErrors)}`);
        }
    }

    private async validateTreatmentHistories(): Promise<void> {

        const validationErrors = await validate(this._treatmentHistories, {
            whitelist: true,
            forbidNonWhitelisted: true
        });
        if (validationErrors.length > 0) {
            throw new Error(`Invalid treatment histories: ${JSON.stringify(validationErrors)}`);
        }
    }

    private async validateMedicalAnnotations(): Promise<void> {

        const validationErrors = await validate(this._medicalAnnotations, {
            whitelist: true,
            forbidNonWhitelisted: true
        });
        if (validationErrors.length > 0) {
            throw new Error(`Invalid medical annotations: ${JSON.stringify(validationErrors)}`);
        }
    }

    private generateDataHash(): string {

        const dataToHash = JSON.stringify({
            recordId: this._recordId,
            patientId: this._patientId,
            geneticMarkers: this._geneticMarkers,
            treatmentHistories: this._treatmentHistories,
            medicalAnnotations: this._medicalAnnotations
        });

        return crypto
            .createHash('sha256')
            .update(dataToHash)
            .digest('hex');
    }

    private static encryptSerializedData(data: string): string {


        return Buffer.from(data).toString('base64');
    }

    private static decryptSerializedData(encryptedData: string, decryptionKey: string): string {


        return Buffer.from(encryptedData, 'base64').toString('utf-8');
    }
}