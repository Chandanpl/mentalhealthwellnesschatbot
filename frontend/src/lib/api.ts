// API service for connecting to MindMate backend
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

interface ApiResponse<T = any> {
  status: string;
  message: string;
  data: T;
  timestamp: string;
}

interface ChatMessage {
  message: string;
  user_context?: Record<string, any>;
  session_id?: string;
}

interface ChatResponse {
  response: string;
  message_id: string;
  session_id: string;
  emotion_analysis?: any;
  timestamp: string;
}

interface EmotionAnalysisRequest {
  text: string;
  include_recommendations?: boolean;
}

interface MoodEntryRequest {
  mood_score: number;
  emotion?: string;
  notes?: string;
  activities?: string[];
}

class ApiService {
  private baseURL: string;
  private authToken: string | null = null;

  constructor(baseURL: string = API_BASE_URL) {
    this.baseURL = baseURL;
    this.loadAuthToken();
  }

  private loadAuthToken() {
    // Load token from localStorage or Firebase auth
    this.authToken = localStorage.getItem('mindmate-auth-token');
  }

  setAuthToken(token: string) {
    this.authToken = token;
    localStorage.setItem('mindmate-auth-token', token);
  }

  private clearAuthToken() {
    this.authToken = null;
    localStorage.removeItem('mindmate-auth-token');
  }

  private async getHeaders(): Promise<Record<string, string>> {
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
    };

    if (this.authToken) {
      headers['Authorization'] = `Bearer ${this.authToken}`;
    }

    return headers;
  }

  private async handleResponse<T>(response: Response): Promise<T> {
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
    }

    return response.json();
  }

  // Chat API methods
  async sendChatMessage(chatMessage: ChatMessage): Promise<ChatResponse> {
    const headers = await this.getHeaders();
    const response = await fetch(`${this.baseURL}/api/chat/send`, {
      method: 'POST',
      headers,
      body: JSON.stringify(chatMessage),
    });

    return this.handleResponse<ChatResponse>(response);
  }

  async getChatHistory(sessionId: string, limit: number = 50): Promise<any> {
    const headers = await this.getHeaders();
    const response = await fetch(`${this.baseURL}/api/chat/history/${sessionId}?limit=${limit}`, {
      method: 'GET',
      headers,
    });

    return this.handleResponse(response);
  }

  async getUserSessions(): Promise<any> {
    const headers = await this.getHeaders();
    const response = await fetch(`${this.baseURL}/api/chat/sessions`, {
      method: 'GET',
      headers,
    });

    return this.handleResponse(response);
  }

  async deleteChatSession(sessionId: string): Promise<any> {
    const headers = await this.getHeaders();
    const response = await fetch(`${this.baseURL}/api/chat/session/${sessionId}`, {
      method: 'DELETE',
      headers,
    });

    return this.handleResponse(response);
  }

  async getChatEmotionSummary(): Promise<any> {
    const headers = await this.getHeaders();
    const response = await fetch(`${this.baseURL}/api/chat/emotion-summary`, {
      method: 'GET',
      headers,
    });

    return this.handleResponse(response);
  }

  // Emotion API methods
  async analyzeEmotion(request: EmotionAnalysisRequest): Promise<any> {
    const headers = await this.getHeaders();
    const response = await fetch(`${this.baseURL}/api/emotion/analyze`, {
      method: 'POST',
      headers,
      body: JSON.stringify(request),
    });

    return this.handleResponse(response);
  }

  async createMoodEntry(request: MoodEntryRequest): Promise<any> {
    const headers = await this.getHeaders();
    const response = await fetch(`${this.baseURL}/api/emotion/mood-entry`, {
      method: 'POST',
      headers,
      body: JSON.stringify(request),
    });

    return this.handleResponse(response);
  }

  async getEmotionHistory(days: number = 7, limit: number = 50): Promise<any> {
    const headers = await this.getHeaders();
    const response = await fetch(`${this.baseURL}/api/emotion/history?days=${days}&limit=${limit}`, {
      method: 'GET',
      headers,
    });

    return this.handleResponse(response);
  }

  async getEmotionTrends(days: number = 30): Promise<any> {
    const headers = await this.getHeaders();
    const response = await fetch(`${this.baseURL}/api/emotion/trends?days=${days}`, {
      method: 'GET',
      headers,
    });

    return this.handleResponse(response);
  }

  async getEmotionRecommendations(emotion: string, intensity: string = 'medium'): Promise<any> {
    const headers = await this.getHeaders();
    const response = await fetch(`${this.baseURL}/api/emotion/recommendations?emotion=${emotion}&intensity=${intensity}`, {
      method: 'GET',
      headers,
    });

    return this.handleResponse(response);
  }

  async getEmotionSummary(days: number = 7): Promise<any> {
    const headers = await this.getHeaders();
    const response = await fetch(`${this.baseURL}/api/emotion/summary?days=${days}`, {
      method: 'GET',
      headers,
    });

    return this.handleResponse(response);
  }

  async deleteEmotionEntry(entryId: string): Promise<any> {
    const headers = await this.getHeaders();
    const response = await fetch(`${this.baseURL}/api/emotion/entry/${entryId}`, {
      method: 'DELETE',
      headers,
    });

    return this.handleResponse(response);
  }

  // Speech API methods
  async transcribeAudio(audioData: string, audioFormat: string = 'wav', includeEmotionAnalysis: boolean = true): Promise<any> {
    const headers = await this.getHeaders();
    const response = await fetch(`${this.baseURL}/api/speech/transcribe`, {
      method: 'POST',
      headers,
      body: JSON.stringify({
        audio_data: audioData,
        audio_format: audioFormat,
        include_emotion_analysis: includeEmotionAnalysis,
      }),
    });

    return this.handleResponse(response);
  }

  async uploadAndTranscribe(file: File, includeEmotionAnalysis: boolean = true): Promise<any> {
    const headers = await this.getHeaders();
    const formData = new FormData();
    formData.append('file', file);
    formData.append('include_emotion_analysis', includeEmotionAnalysis.toString());

    // Remove Content-Type header to let browser set it with boundary
    delete headers['Content-Type'];

    const response = await fetch(`${this.baseURL}/api/speech/upload-transcribe`, {
      method: 'POST',
      headers,
      body: formData,
    });

    return this.handleResponse(response);
  }

  async textToSpeech(text: string, voice: string = 'default'): Promise<any> {
    const headers = await this.getHeaders();
    const response = await fetch(`${this.baseURL}/api/speech/text-to-speech`, {
      method: 'POST',
      headers,
      body: JSON.stringify({
        text,
        voice,
      }),
    });

    return this.handleResponse(response);
  }

  async getTranscriptionHistory(limit: number = 20): Promise<any> {
    const headers = await this.getHeaders();
    const response = await fetch(`${this.baseURL}/api/speech/transcriptions?limit=${limit}`, {
      method: 'GET',
      headers,
    });

    return this.handleResponse(response);
  }

  async getSupportedLanguages(): Promise<any> {
    const response = await fetch(`${this.baseURL}/api/speech/supported-languages`, {
      method: 'GET',
    });

    return this.handleResponse(response);
  }

  async getAudioInfo(): Promise<any> {
    const response = await fetch(`${this.baseURL}/api/speech/audio-info`, {
      method: 'GET',
    });

    return this.handleResponse(response);
  }

  async deleteTranscription(transcriptionId: string): Promise<any> {
    const headers = await this.getHeaders();
    const response = await fetch(`${this.baseURL}/api/speech/transcription/${transcriptionId}`, {
      method: 'DELETE',
      headers,
    });

    return this.handleResponse(response);
  }

  // AI API methods
  async generateAIResponse(prompt: string, model: string = 'auto', context?: Record<string, any>): Promise<any> {
    const headers = await this.getHeaders();
    const response = await fetch(`${this.baseURL}/api/ai/generate`, {
      method: 'POST',
      headers,
      body: JSON.stringify({
        prompt,
        model,
        context,
      }),
    });

    return this.handleResponse(response);
  }

  async getAvailableModels(): Promise<any> {
    const response = await fetch(`${this.baseURL}/api/ai/models`, {
      method: 'GET',
    });

    return this.handleResponse(response);
  }

  async compareModels(prompt: string): Promise<any> {
    const headers = await this.getHeaders();
    const response = await fetch(`${this.baseURL}/api/ai/compare-models`, {
      method: 'POST',
      headers,
      body: JSON.stringify({ prompt }),
    });

    return this.handleResponse(response);
  }

  async getUsageStats(): Promise<any> {
    const headers = await this.getHeaders();
    const response = await fetch(`${this.baseURL}/api/ai/usage-stats`, {
      method: 'GET',
      headers,
    });

    return this.handleResponse(response);
  }

  async testConnections(): Promise<any> {
    const response = await fetch(`${this.baseURL}/api/ai/test-connection`, {
      method: 'POST',
    });

    return this.handleResponse(response);
  }

  // Health check
  async healthCheck(): Promise<any> {
    const response = await fetch(`${this.baseURL}/health`, {
      method: 'GET',
    });

    return this.handleResponse(response);
  }

  // Authentication helpers
  clearAuth() {
    this.clearAuthToken();
  }

  isAuthenticated(): boolean {
    return !!this.authToken;
  }
}

// Create and export singleton instance
export const apiService = new ApiService();

// Export types
export type { ChatMessage, ChatResponse, EmotionAnalysisRequest, MoodEntryRequest, ApiResponse };
