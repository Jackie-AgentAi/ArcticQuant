export type SignalType = 'BUY' | 'SELL' | 'HOLD';
export type RiskLevel = 'LOW' | 'MEDIUM' | 'HIGH';

export interface AgentScore {
  score: number;
  recommendation: SignalType;
  confidence: number;
  details?: Record<string, unknown>;
}

export interface AISignal {
  code: string;
  signalType: SignalType;
  signalStrength: number;
  
  factorScore: number;
  factorConfidence: number;
  factorDetails?: Record<string, number>;
  
  lstmPrediction: 0 | 1 | 2;  // 0=下跌, 1=震荡, 2=上涨
  lstmProb: [number, number, number];
  lstmConfidence: number;
  
  sentimentScore: number;
  sentimentCount: number;
  
  consensusScore: number;
  thresholdMet: boolean;
  
  riskLevel: RiskLevel;
  positionSuggestion: number;
  
  createdAt: string;
}

export interface ConsensusResult {
  code: string;
  finalScore: number;
  finalRecommendation: SignalType;
  confidence: number;
  thresholdMet: boolean;
  agents: {
    factor: AgentScore;
    lstm: AgentScore;
    sentiment: AgentScore;
  };
}

export interface ModelStatus {
  status: 'ready' | 'training' | 'error';
  version: string;
  lastUpdate: string;
}

export interface ModelsStatus {
  xgboostFactor: ModelStatus;
  lstmTrend: ModelStatus;
  finbertSentiment: ModelStatus;
}
