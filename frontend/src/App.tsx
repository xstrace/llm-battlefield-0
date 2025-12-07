import { useEffect, useState } from 'react';
import type { QuestionConfig, ModelResult, ModelConfig } from './api/client';
import { fetchConfig, fetchAllResults } from './api/client';
import { TabPanel } from './components/TabPanel';
import './App.css';

function App() {
  const [questions, setQuestions] = useState<QuestionConfig[]>([]);
  const [models, setModels] = useState<ModelConfig[]>([]);
  const [activeTab, setActiveTab] = useState<string>('');
  const [results, setResults] = useState<Record<string, ModelResult[]>>({});
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      setIsLoading(true);
      setError(null);
      
      // Load config and results in parallel from static JSON files
      const [config, allResults] = await Promise.all([
        fetchConfig(),
        fetchAllResults()
      ]);
      
      setQuestions(config.questions);
      setModels(config.models);
      setResults(allResults);
      
      if (config.questions.length > 0) {
        setActiveTab(config.questions[0].id);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load data');
    } finally {
      setIsLoading(false);
    }
  };

  const activeQuestion = questions.find(q => q.id === activeTab);
  const totalResults = Object.values(results).flat().length;
  const hasResults = totalResults > 0;

  if (isLoading) {
    return (
      <div className="app loading">
        <div className="loading-container">
          <div className="loading-spinner-large"></div>
          <h2>Loading LLM Battlefield</h2>
          <p>Loading pre-generated results...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="app error">
        <div className="error-container">
          <div className="error-icon">📭</div>
          <h2>No Results Found</h2>
          <p>{error}</p>
          <p className="error-hint">
            Results need to be generated first. Run:
            <br />
            <code>cd backend && python generate.py</code>
          </p>
          <button className="btn btn-primary" onClick={loadData}>
            Retry
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="app">
      <header className="app-header">
        <div className="header-content">
          <h1 className="app-title">
            <span className="title-icon">⚔️</span>
            LLM Battlefield
          </h1>
          <p className="app-subtitle">Compare responses from multiple AI models</p>
        </div>
        <div className="header-stats">
          <span className="stat-badge">
            <span className="stat-number">{models.length}</span>
            <span className="stat-label">Models</span>
          </span>
          <span className="stat-badge">
            <span className="stat-number">{questions.length}</span>
            <span className="stat-label">Questions</span>
          </span>
          <span className={`stat-badge ${hasResults ? 'has-results' : 'no-results'}`}>
            <span className="stat-number">{hasResults ? '✓' : '○'}</span>
            <span className="stat-label">{hasResults ? 'Ready' : 'Pending'}</span>
          </span>
        </div>
      </header>

      <nav className="tab-nav">
        {questions.map((question) => {
          const questionResults = results[question.id] || [];
          const successCount = questionResults.filter(r => r.success).length;
          
          return (
            <button
              key={question.id}
              className={`tab-btn ${activeTab === question.id ? 'active' : ''}`}
              onClick={() => setActiveTab(question.id)}
            >
              <span className="tab-icon">
                {question.type === 'code' ? '💻' : '📝'}
              </span>
              <span className="tab-title">{question.title}</span>
              {questionResults.length > 0 && (
                <span className="tab-badge">{successCount}/{questionResults.length}</span>
              )}
            </button>
          );
        })}
      </nav>

      <main className="app-main">
        {activeQuestion && (
          <TabPanel
            question={activeQuestion}
            results={results[activeQuestion.id] || []}
          />
        )}
      </main>

      <footer className="app-footer">
        <p>Powered by OpenRouter API • Static Site</p>
      </footer>
    </div>
  );
}

export default App;
