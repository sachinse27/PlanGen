export const DEFAULT_WORKSPACE_ID = 'local-workspace';
export const DEFAULT_DECK_TITLE = 'My MCAT Deck';

export const ACCEPTED_FILE_TYPES = '.pdf,.docx,.csv,.xlsx,.xls,.txt';

export const DOWNLOAD_DELAY_MS = 500;

export const CARD_PREVIEW_LIMIT = 3;

export const DEFAULT_DECK_SETTINGS = {
  includeImages: true,
  includeVideoLinks: true,
  useHierarchicalTags: true,
  useFillInTheBlank: true,
  useDarkTheme: true,
  subject: 'MCAT Biology',
  difficultyLevel: 'intermediate' as const,
  cardCount: 30,
};

export const MESSAGES = {
  GENERATING_TEXT: 'Generating from text...',
  UPLOADING_FILE: 'Uploading file...',
  DECK_CREATION_SUCCESS: (count: number) => `Created deck with ${count} cards.`,
  DECK_FILE_SUCCESS: (count: number) => `Created deck with ${count} cards from file.`,
  GENERAL_ERROR: 'Failed to create deck. Please try again.',
  FILE_ERROR: 'Failed to create deck from file. Please try again.',
  DOWNLOAD_ERROR: 'Failed to download deck. Please try again.',
  NO_NOTES: 'Please enter some notes to generate flashcards.',
  NO_FILE: 'Please select a file to upload.',
} as const;