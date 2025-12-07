interface TextResultProps {
  content: string;
  modelName: string;
}

/**
 * Displays text response from a model
 */
export function TextResult({ content, modelName }: TextResultProps) {
  if (!content) {
    return (
      <div className="text-result-empty">
        <span>No response</span>
      </div>
    );
  }
  
  return (
    <div className="text-result">
      <div className="text-result-header">
        <span className="text-result-title">{modelName}</span>
      </div>
      <div className="text-result-content">
        <pre>{content}</pre>
      </div>
    </div>
  );
}

