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

  analyzeMultipleSources: async (
    sources: {
      files: File[];
      urls: string[];
      textInputs: { title: string; content: string }[];
    },
    signal?: AbortSignal
  ): Promise<{
    subjects: Array<{
      subject: string;
      confidence: number;
      content_length: number;
      estimated_cards: number;
      sources: string[];
      selected: boolean;
    }>;
    total_sources: number;
    total_size_mb: number;
    estimated_total_cards: number;
    study_order: any[];
  }> => {
    const formData = new FormData();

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

    const response = await fetch(`${API_BASE}/api/upload/analyze-multi-source`, {
      method: 'POST',
      body: formData,
      signal
    });

    if (!response.ok) {
      const errorData = await response.json();
      throw new Error(errorData.detail || 'Failed to analyze sources');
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
    settings?: DeckGenerationSettings,
    selectedSubjects?: string[],
    signal?: AbortSignal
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

    // Add selected subjects
    if (selectedSubjects && selectedSubjects.length > 0) {
      formData.append('selected_subjects', JSON.stringify(selectedSubjects));
    }

    const response = await fetch(`${API_BASE}/api/upload/multi-source-deck`, {
      method: 'POST',
      body: formData,
      signal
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

export const historyApi = {
  getGenerationHistory: async (
    workspaceId: string,
    limit: number = 20,
    offset: number = 0,
    status?: string
  ): Promise<{
    runs: any[];
    pagination: {
      total_count: number;
      limit: number;
      offset: number;
      has_more: boolean;
    };
  }> => {
    const params = new URLSearchParams({
      limit: limit.toString(),
      offset: offset.toString(),
    });
    if (status) {
      params.append('status', status);
    }

    const response = await fetch(`${API_BASE}/api/history/workspace/${workspaceId}/runs?${params}`);

    if (!response.ok) {
      throw new Error('Failed to fetch generation history');
    }

    return response.json();
  },

  getRunDetails: async (runId: string): Promise<any> => {
    const response = await fetch(`${API_BASE}/api/history/run/${runId}/details`);

    if (!response.ok) {
      throw new Error('Failed to fetch run details');
    }

    return response.json();
  },

  downloadRunApkg: async (runId: string, runTitle: string): Promise<void> => {
    const response = await fetch(`${API_BASE}/api/history/run/${runId}/download`);

    if (!response.ok) {
      const data = await response.json();
      throw new Error(data.detail || 'Failed to download run');
    }

    const blob = await response.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${runTitle.replace(/[^a-z0-9]/gi, '_')}.apkg`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    window.URL.revokeObjectURL(url);
  },

  getRunCards: async (runId: string): Promise<{
    run_id: string;
    title: string;
    total_cards: number;
    cards: any[];
    run_metadata: any;
  }> => {
    const response = await fetch(`${API_BASE}/api/history/run/${runId}/cards`);

    if (!response.ok) {
      throw new Error('Failed to fetch run cards');
    }

    return response.json();
  },

  deleteRun: async (runId: string): Promise<void> => {
    const response = await fetch(`${API_BASE}/api/history/run/${runId}`, {
      method: 'DELETE'
    });

    if (!response.ok) {
      const data = await response.json();
      throw new Error(data.detail || 'Failed to delete run');
    }
  },

  getWorkspaceStatistics: async (workspaceId: string): Promise<{
    total_runs: number;
    total_cards_generated: number;
    average_processing_time: number;
    average_cards_per_minute: number;
    subjects_breakdown: Record<string, any>;
    generation_types: Record<string, number>;
    quality_modes: Record<string, number>;
  }> => {
    const response = await fetch(`${API_BASE}/api/history/workspace/${workspaceId}/statistics`);

    if (!response.ok) {
      throw new Error('Failed to fetch workspace statistics');
    }

    return response.json();
  },

  cleanupOldRuns: async (
    workspaceId: string,
    daysOld: number = 30,
    keepSuccessful: boolean = true
  ): Promise<{
    success: boolean;
    deleted_runs: number;
    deleted_files: number;
    cutoff_date: string;
    kept_successful: boolean;
  }> => {
    const response = await fetch(`${API_BASE}/api/history/cleanup-old-runs`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        workspace_id: workspaceId,
        days_old: daysOld,
        keep_successful: keepSuccessful
      })
    });

    if (!response.ok) {
      throw new Error('Failed to cleanup old runs');
    }

    return response.json();
  }
};