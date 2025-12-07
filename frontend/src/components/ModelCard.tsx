import type { ModelResult } from '../api/client';
import { CodePreview } from './CodePreview';
import { TextResult } from './TextResult';

type ModelCardProps = {
  result: ModelResult;
  questionType: 'code' | 'text';
}

/**
 * Card component displaying a single model's result
 */
export function ModelCard({ result, questionType }: ModelCardProps) {
  const formatDuration = (ms: number) => {
    if (ms < 1000) return `${ms}ms`;
    return `${(ms / 1000).toFixed(1)}s`;
  };
  
  return (
    <div className={`model-card ${result.success ? 'success' : 'error'}`}>
      <div className="model-card-meta">
        <div className="model-card-stats">
          <span className="stat duration" title="Response time">
            ⏱ {formatDuration(result.duration_ms)}
          </span>
          {result.tokens_used > 0 && (
            <span className="stat tokens" title="Tokens used">
              🎫 {result.tokens_used.toLocaleString()}
            </span>
          )}
          <span className={`stat status ${result.success ? 'success' : 'error'}`}>
            {result.success ? '✓' : '✗'}
          </span>
        </div>
      </div>
      
      <div className="model-card-content">
        {result.success ? (
          questionType === 'code' ? (
            <CodePreview code={result.code} modelName={result.model_name} />
          ) : (
            <TextResult content={result.content} modelName={result.model_name} />
          )
        ) : (
          <div className="error-content">
            <div className="error-header">{result.model_name}</div>
            <div className="error-message">{result.error}</div>
          </div>
        )}
      </div>
    </div>
  );
}
