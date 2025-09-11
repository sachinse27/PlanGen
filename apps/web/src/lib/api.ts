import { API_BASE } from '../app/api';
import { CreateDeckResponse, DeckGenerationSettings } from '../types';

export const deckApi = {
  createFromText: async (
    workspaceId: string, 
    title: string, 
    notes: string,
    settings?: DeckGenerationSettings
  ): Promise<CreateDeckResponse> => {
    const response = await fetch(`${API_BASE}/api/upload/text-to-deck`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ workspace_id: workspaceId, title, notes, settings })
    });

    if (!response.ok) {
      throw new Error('Failed to create deck from text');
    }

    return response.json();
  },

  createFromFile: async (
    workspaceId: string,
    title: string,
    file: File,
    settings?: DeckGenerationSettings
  ): Promise<CreateDeckResponse> => {
    const formData = new FormData();
    formData.append('workspace_id', workspaceId);
    formData.append('title', title);
    formData.append('file', file);
    if (settings) {
      formData.append('settings', JSON.stringify(settings));
    }

    const response = await fetch(`${API_BASE}/api/upload/file-to-deck`, {
      method: 'POST',
      body: formData
    });

    if (!response.ok) {
      throw new Error('Failed to create deck from file');
    }

    return response.json();
  },

  download: async (deckId: string, deckTitle: string): Promise<void> => {
    const response = await fetch(`${API_BASE}/decks/${deckId}/download-file`);
    
    if (response.headers.get('content-type')?.includes('application')) {
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `${deckTitle}.apkg`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);
    } else {
      const data = await response.json();
      throw new Error(data.detail || 'Failed to download deck');
    }
  },

  downloadDeck: async (deckId: string): Promise<Blob> => {
    const response = await fetch(`${API_BASE}/decks/${deckId}/download-file`);
    
    if (!response.ok) {
      const data = await response.json();
      throw new Error(data.detail || 'Failed to download deck');
    }
    
    return response.blob();
  },

  getAllCards: async (deckId: string) => {
    const response = await fetch(`${API_BASE}/api/upload/deck/${deckId}/cards`);
    
    if (!response.ok) {
      throw new Error('Failed to fetch all cards');
    }
    
    return response.json();
  },

  createFromMultipleSources: async (
    workspaceId: string,
    title: string,
    sources: {
      files: File[];
      urls: string[];
      textInputs: { title: string; content: string }[];
    },
    settings?: DeckGenerationSettings
  ): Promise<CreateDeckResponse & {
    summary: any;
    study_order: any;
    sources_processed: any;
  }> => {
    const formData = new FormData();
    formData.append('workspace_id', workspaceId);
    formData.append('title', title);

    // Add files
    sources.files.forEach(file => {
      formData.append('files', file);
    });

    // Add URLs as comma-separated string
    if (sources.urls.length > 0) {
      formData.append('urls', sources.urls.join(','));
    }

    // Add text inputs as JSON
    if (sources.textInputs.length > 0) {
      formData.append('text_inputs', JSON.stringify(sources.textInputs));
    }

    // Add settings
    if (settings) {
      formData.append('settings', JSON.stringify(settings));
    }

    const response = await fetch(`${API_BASE}/api/upload/multi-source-deck`, {
      method: 'POST',
      body: formData
    });

    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.detail || 'Failed to create deck from multiple sources');
    }

    return response.json();
  },

  verifyMCATRelevance: async (
    content: string,
    sourceName: string = 'Unknown'
  ): Promise<{
    is_relevant: boolean;
    confidence: number;
    detected_subject: string;
    recommendation: string;
  }> => {
    const formData = new FormData();
    formData.append('content', content);
    formData.append('source_name', sourceName);

    const response = await fetch(`${API_BASE}/api/upload/verify-mcat-relevance`, {
      method: 'POST',
      body: formData
    });

    if (!response.ok) {
      throw new Error('Failed to verify MCAT relevance');
    }

    return response.json();
  }
};