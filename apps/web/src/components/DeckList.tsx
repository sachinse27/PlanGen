import { GeneratedDeck } from '../types';
import DeckItem from './DeckItem';

interface DeckListProps {
  decks: GeneratedDeck[];
  selectedCount: number;
  onToggleSelection: (deckId: string) => void;
  onTogglePreview: (deckId: string) => void;
  onDownload: (deckId: string, deckTitle: string) => void;
  onRemove: (deckId: string) => void;
  onSelectAll: (selected: boolean) => void;
  onDownloadSelected: () => void;
}

export default function DeckList({
  decks,
  selectedCount,
  onToggleSelection,
  onTogglePreview,
  onDownload,
  onRemove,
  onSelectAll,
  onDownloadSelected
}: DeckListProps) {
  if (decks.length === 0) {
    return null;
  }

  return (
    <div>
      {/* Action Bar */}
      {selectedCount > 0 && (
        <div className="flex justify-between items-center mb-6 p-4 bg-blue-50 border border-blue-200 rounded-lg">
          <div className="text-blue-800">
            <span className="font-semibold">{selectedCount}</span> deck{selectedCount > 1 ? 's' : ''} selected
          </div>
          <div className="flex gap-2">
            <button 
              onClick={() => onSelectAll(false)}
              className="text-sm px-3 py-1 text-blue-600 hover:bg-blue-100 rounded transition-colors"
            >
              Deselect All
            </button>
            <button 
              onClick={onDownloadSelected}
              className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors font-medium"
            >
              📥 Download Selected ({selectedCount})
            </button>
          </div>
        </div>
      )}

      {/* Deck Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {decks.map(deck => (
          <DeckItem
            key={deck.id}
            deck={deck}
            onToggleSelection={onToggleSelection}
            onTogglePreview={onTogglePreview}
            onDownload={onDownload}
            onRemove={onRemove}
          />
        ))}
      </div>

      {/* Bulk Actions Footer */}
      <div className="mt-8 p-4 bg-gray-50 rounded-lg">
        <div className="flex justify-between items-center">
          <div className="text-gray-600">
            Manage all decks:
          </div>
          <div className="flex gap-2">
            <button 
              onClick={() => onSelectAll(true)}
              className="text-sm px-3 py-1 border border-gray-300 hover:bg-gray-100 rounded transition-colors"
            >
              Select All
            </button>
            <button 
              onClick={() => onSelectAll(false)}
              className="text-sm px-3 py-1 border border-gray-300 hover:bg-gray-100 rounded transition-colors"
            >
              Deselect All
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}