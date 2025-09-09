export interface Card {
  front: string;
  back: string;
  tags?: string[];
  hierarchicalTags?: string[];
  type?: string;
  imageUrl?: string;
  imagePrompt?: string;
  hasImage?: boolean;
  isVisual?: boolean;
  videoLinks?: {
    khanAcademy?: string;
    youtube?: string;
  };
  fillInTheBlank?: {
    question: string;
    blanks: string[];
  };
  references?: {
    videoLinks?: string[];
    educationalLinks?: string[];
    documentReferences?: string[];
    suggestedSearches?: string[];
  };
}

export interface GeneratedDeck {
  id: string;
  title: string;
  cardCount: number;
  source: 'text' | 'file';
  filename?: string;
  selected: boolean;
  cardsPreview?: Card[];
  showPreview: boolean;
}

export interface CreateDeckResponse {
  deck_id: string;
  card_count: number;
  cards_preview?: Card[];
}

export interface DeckGenerationSettings {
  includeImages: boolean;
  includeVideoLinks: boolean;
  useHierarchicalTags: boolean;
  useFillInTheBlank: boolean;
  useDarkTheme: boolean;
  subject: string;
  difficultyLevel: 'beginner' | 'intermediate' | 'advanced';
  cardCount: number;
}

export interface ApiError {
  detail: string;
}