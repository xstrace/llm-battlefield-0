import { useEffect, useRef, useState } from 'react';

interface CodePreviewProps {
  code: string;
  modelName: string;
}

/**
 * Renders HTML/CSS/JS code in a sandboxed iframe
 */
export function CodePreview({ code, modelName }: CodePreviewProps) {
  const iframeRef = useRef<HTMLIFrameElement>(null);
  const [isFullscreen, setIsFullscreen] = useState(false);
  
  useEffect(() => {
    if (iframeRef.current && code) {
      // Use srcdoc to safely render the code
      iframeRef.current.srcdoc = code;
    }
  }, [code]);
  
  const toggleFullscreen = () => {
    setIsFullscreen(!isFullscreen);
  };
  
  if (!code) {
    return (
      <div className="code-preview-empty">
        <span>No code generated</span>
      </div>
    );
  }
  
  return (
    <>
      <div className={`code-preview ${isFullscreen ? 'fullscreen' : ''}`}>
        <div className="code-preview-header">
          <span className="code-preview-title">{modelName}</span>
          <button 
            className="fullscreen-btn"
            onClick={toggleFullscreen}
            title={isFullscreen ? 'Exit fullscreen' : 'Fullscreen'}
          >
            {isFullscreen ? '⊖' : '⊕'}
          </button>
        </div>
        <iframe
          ref={iframeRef}
          className="code-preview-frame"
          sandbox="allow-scripts allow-same-origin"
          title={`Preview for ${modelName}`}
        />
      </div>
      {isFullscreen && (
        <div className="fullscreen-overlay" onClick={toggleFullscreen} />
      )}
    </>
  );
}

