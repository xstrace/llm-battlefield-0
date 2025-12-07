import type { ModelResult, QuestionConfig } from '../api/client';
import { ModelCard } from './ModelCard';

type TabPanelProps = {
  question: QuestionConfig;
  results: ModelResult[];
}

/**
 * Panel for a single question, displaying all model results
 */
export function TabPanel({ question, results }: TabPanelProps) {
  const successCount = results.filter(r => r.success).length;
  
  return (
    <div className="tab-panel">
      <div className="tab-panel-header">
        <div className="question-info">
          <h2 className="question-title">{question.title}</h2>
          <span className={`question-type ${question.type}`}>
            {question.type === 'code' ? '💻 Code' : '📝 Text'}
          </span>
          {results.length > 0 && (
            <span className="results-count">
              {successCount}/{results.length} successful
            </span>
          )}
        </div>
      </div>
      
      <div className="question-prompt">
        <details>
          <summary>View Prompt</summary>
          <pre>{question.prompt}</pre>
        </details>
      </div>
      
      {results.length > 0 ? (
        <div className="results-grid">
          {results.map((result) => (
            <ModelCard 
              key={result.model_id} 
              result={result} 
              questionType={question.type}
            />
          ))}
        </div>
      ) : (
        <div className="empty-state">
          <div className="empty-icon">📭</div>
          <h3>No results available</h3>
          <p>Run <code>python generate.py</code> in the backend to generate results</p>
        </div>
      )}
    </div>
  );
}
