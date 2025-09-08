import { useState, useRef } from 'react';
import { GeneratedDeck, DeckGenerationSettings } from '../types';
import { deckApi } from '../lib/api';
import DeckSettings from './DeckSettings';
import {
  DEFAULT_WORKSPACE_ID,
  DEFAULT_DECK_TITLE,
  ACCEPTED_FILE_TYPES,
  DEFAULT_DECK_SETTINGS,
  MESSAGES
} from '../lib/constants';

interface DeckCreationFormProps {
  onDeckCreated: (deck: GeneratedDeck) => void;
  onStatusChange: (message: string) => void;
}

export default function DeckCreationForm({ onDeckCreated, onStatusChange }: DeckCreationFormProps) {
  const [notes, setNotes] = useState('');
  const [title, setTitle] = useState(DEFAULT_DECK_TITLE);
  const [workspaceId, setWorkspaceId] = useState(DEFAULT_WORKSPACE_ID);
  const [settings, setSettings] = useState<DeckGenerationSettings>(DEFAULT_DECK_SETTINGS);
  const fileRef = useRef<HTMLInputElement | null>(null);

  const createDeckFromText = async () => {
    if (!notes.trim()) {
      onStatusChange(MESSAGES.NO_NOTES);
      return;
    }

    try {
      onStatusChange(MESSAGES.GENERATING_TEXT);
      const data = await deckApi.createFromText(workspaceId, title, notes, settings);
      
      const newDeck: GeneratedDeck = {
        id: data.deck_id,
        title: title,
        cardCount: data.card_count,
        source: 'text',
        selected: true,
        cardsPreview: data.cards_preview,
        showPreview: false
      };
      
      onDeckCreated(newDeck);
      onStatusChange(MESSAGES.DECK_CREATION_SUCCESS(data.card_count));
      
      // Clear form
      setNotes('');
      setTitle(DEFAULT_DECK_TITLE);
    } catch (error) {
      console.error('Failed to create deck from text:', error);
      onStatusChange(MESSAGES.GENERAL_ERROR);
    }
  };

  const createDeckFromFile = async () => {
    if (!fileRef.current || !fileRef.current.files?.length) {
      onStatusChange(MESSAGES.NO_FILE);
      return;
    }

    try {
      onStatusChange(MESSAGES.UPLOADING_FILE);
      const file = fileRef.current.files[0];
      const data = await deckApi.createFromFile(workspaceId, title, file, settings);
      
      const newDeck: GeneratedDeck = {
        id: data.deck_id,
        title: title,
        cardCount: data.card_count,
        source: 'file',
        filename: file.name,
        selected: true,
        cardsPreview: data.cards_preview,
        showPreview: false
      };
      
      onDeckCreated(newDeck);
      onStatusChange(MESSAGES.DECK_FILE_SUCCESS(data.card_count));
      
      // Clear form
      setTitle(DEFAULT_DECK_TITLE);
      if (fileRef.current) {
        fileRef.current.value = '';
      }
    } catch (error) {
      console.error('Failed to create deck from file:', error);
      onStatusChange(MESSAGES.FILE_ERROR);
    }
  };

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-2 gap-4">
        <label className="block">
          <span className="text-sm">Workspace ID</span>
          <input 
            value={workspaceId} 
            onChange={e => setWorkspaceId(e.target.value)} 
            className="w-full rounded border p-2"
          />
        </label>
        
        <label className="block">
          <span className="text-sm">Deck title</span>
          <input 
            value={title} 
            onChange={e => setTitle(e.target.value)} 
            className="w-full rounded border p-2"
          />
        </label>
      </div>
      
      <DeckSettings 
        settings={settings}
        onSettingsChange={setSettings}
      />

      <div className="rounded border p-4 space-y-3">
        <h3 className="font-medium">From pasted text</h3>
        <textarea 
          value={notes} 
          onChange={e => setNotes(e.target.value)} 
          rows={8} 
          className="w-full rounded border p-2"
          placeholder="Paste your study notes here..."
        />
        <button 
          onClick={createDeckFromText} 
          className="rounded bg-black px-4 py-2 text-white hover:bg-gray-800 disabled:opacity-50"
          disabled={!notes.trim()}
        >
          Generate from Text
        </button>
      </div>

      <div className="rounded border p-4 space-y-3">
        <h3 className="font-medium">From file (PDF/DOCX/CSV/XLSX)</h3>
        <input 
          ref={fileRef} 
          type="file" 
          accept={ACCEPTED_FILE_TYPES}
        />
        <button 
          onClick={createDeckFromFile} 
          className="rounded bg-black px-4 py-2 text-white hover:bg-gray-800"
        >
          Generate from File
        </button>
      </div>
    </div>
  );
}