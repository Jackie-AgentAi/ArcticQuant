import React from 'react';
import { Card } from '../common/Card';
import { Button } from '../common/Button';
import './SignalCard.css';

interface AgentScore {
  score: number;
  recommendation: string;
}

interface SignalCardProps {
  code: string;
  score: number;
  recommendation: string;
  confidence: number;
  agents: {
    factor: AgentScore;
    lstm: AgentScore;
    sentiment: AgentScore;
  };
}

export const SignalCard: React.FC<SignalCardProps> = ({
  code,
  score,
  recommendation,
  confidence,
  agents,
}) => {
  const getRecommendationColor = (rec: string) => {
    switch (rec) {
      case 'BUY': return 'arctic-signal--buy';
      case 'SELL': return 'arctic-signal--sell';
      default: return 'arctic-signal--hold';
    }
  };

  const formatScore = (s: number) => (s * 100).toFixed(0) + '%';

  return (
    <div className="arctic-signal-card">
      <div className="arctic-signal-card__header">
        <span className="arctic-signal-card__code">{code}</span>
        <span className={`arctic-signal-card__recommendation ${getRecommendationColor(recommendation)}`}>
          {recommendation}
        </span>
      </div>

      <div className="arctic-signal-card__score">
        <div className="arctic-signal-card__score-value">{formatScore(score)}</div>
        <div className="arctic-signal-card__score-label">综合评分</div>
        <div className="arctic-signal-card__confidence">
          置信度: {(confidence * 100).toFixed(0)}%
        </div>
      </div>

      <div className="arctic-signal-card__agents">
        <div className="arctic-signal-card__agent">
          <span className="arctic-signal-card__agent-name">多因子</span>
          <div className="arctic-signal-card__agent-bar">
            <div
              className="arctic-signal-card__agent-fill"
              style={{ width: formatScore(agents.factor.score) }}
            />
          </div>
          <span className={`arctic-signal-card__agent-rec ${getRecommendationColor(agents.factor.recommendation)}`}>
            {agents.factor.recommendation}
          </span>
        </div>

        <div className="arctic-signal-card__agent">
          <span className="arctic-signal-card__agent-name">LSTM</span>
          <div className="arctic-signal-card__agent-bar">
            <div
              className="arctic-signal-card__agent-fill"
              style={{ width: formatScore(agents.lstm.score) }}
            />
          </div>
          <span className={`arctic-signal-card__agent-rec ${getRecommendationColor(agents.lstm.recommendation)}`}>
            {agents.lstm.recommendation}
          </span>
        </div>

        <div className="arctic-signal-card__agent">
          <span className="arctic-signal-card__agent-name">情绪</span>
          <div className="arctic-signal-card__agent-bar">
            <div
              className="arctic-signal-card__agent-fill"
              style={{ width: formatScore(agents.sentiment.score) }}
            />
          </div>
          <span className={`arctic-signal-card__agent-rec ${getRecommendationColor(agents.sentiment.recommendation)}`}>
            {agents.sentiment.recommendation}
          </span>
        </div>
      </div>
    </div>
  );
};
