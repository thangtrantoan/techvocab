export interface User {
  id: number;
  email: string;
  username: string;
}

export interface Word {
  id: number;
  term: string;
  definition: string;
  example_sentence: string;
  category: string;
  difficulty: number;
}

export interface Article {
  id: number;
  title: string;
  content: string;
  source_url: string;
  category: string;
  difficulty: number;
  created_at: string;
}

export interface QuizQuestion {
  question: string;
  options: string[];
  correct_index: number;
  explanation: string;
}

export interface QuizResult {
  word_id: number;
  next_review_days: number;
  easiness_factor: number;
  message: string;
}

export interface Token {
  access_token: string;
  token_type: string;
}
