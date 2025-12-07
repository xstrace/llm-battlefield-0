/**
 * Static data loader for pre-generated results
 * No backend server needed - loads from static JSON files
 */

// Types for data
export type ModelConfig = {
  id: string;
  name: string;
  openrouter_id: string;
}

export type QuestionConfig = {
  id: string;
  title: string;
  type: 'code' | 'text';
  prompt: string;
}

export type ConfigResponse = {
  models: ModelConfig[];
  questions: QuestionConfig[];
}

export type ModelResult = {
  model_id: string;
  model_name: string;
  success: boolean;
  content: string;
  code: string;
  error: string;
  duration_ms: number;
  tokens_used: number;
}

export type AllResultsResponse = Record<string, ModelResult[]>;

// Use relative paths for static files (works with GitHub Pages)
const BASE_URL = import.meta.env.BASE_URL || '/';

/**
 * Fetch configuration from static JSON
 */
export async function fetchConfig(): Promise<ConfigResponse> {
  const response = await fetch(`${BASE_URL}config.json`);
  if (!response.ok) {
    throw new Error(`Failed to fetch config: ${response.statusText}`);
  }
  return response.json();
}

/**
 * Fetch all pre-generated results from static JSON
 */
export async function fetchAllResults(): Promise<AllResultsResponse> {
  const response = await fetch(`${BASE_URL}results.json`);
  if (!response.ok) {
    throw new Error(`Failed to fetch results: ${response.statusText}`);
  }
  return response.json();
}
