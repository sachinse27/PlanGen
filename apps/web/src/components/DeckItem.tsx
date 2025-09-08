import { GeneratedDeck } from '../types';
import EnhancedCardPreview from './EnhancedCardPreview';

interface DeckItemProps {
  deck: GeneratedDeck;
  onToggleSelection: (deckId: string) => void;
  onTogglePreview: (deckId: string) => void;
  onDownload: (deckId: string, deckTitle: string) => void;
  onRemove: (deckId: string) => void;
}

export default function DeckItem({
  deck,
  onToggleSelection,
  onTogglePreview,
  onDownload,
  onRemove
}: DeckItemProps) {
  return (
    <div className="bg-white border-2 border-gray-200 rounded-xl p-6 hover:border-blue-400 hover:shadow-lg transition-all duration-300">
      <div className="flex items-start justify-between mb-4">
        <div className="flex items-center space-x-3">
          <input 
            type="checkbox" 
            checked={deck.selected}
            onChange={() => onToggleSelection(deck.id)}
            className="w-5 h-5 text-blue-600 rounded border-2 border-gray-300 focus:ring-blue-500"
          />
          <div className="text-2xl">📚</div>
        </div>
        
        <div className="flex gap-2">
          <button
            onClick={() => onTogglePreview(deck.id)}
            className="text-sm px-3 py-1 text-gray-600 hover:bg-gray-100 rounded transition-colors"
          >
            {deck.showPreview ? '👁️ Hide' : '👁️ Preview'}
          </button>
          <button
            onClick={() => onRemove(deck.id)}
            className="text-sm px-3 py-1 text-red-600 hover:bg-red-50 rounded transition-colors"
          >
            🗑️
          </button>
        </div>
      </div>

      <div className="mb-4">
        <h3 className="font-bold text-lg text-gray-900 mb-2">{deck.title}</h3>
        <div className="text-sm text-gray-600 mb-2">
          {deck.source === 'file' && deck.filename ? `📄 ${deck.filename}` : `📝 ${deck.source}`}
        </div>
        <div className="flex items-center gap-4 text-sm text-gray-600">
          <span>📊 {deck.cardCount} cards</span>
          <span>🎯 Ready</span>
        </div>
      </div>

      <div className="flex gap-2">
        <button
          onClick={() => onTogglePreview(deck.id)}
          className="flex-1 px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors font-medium"
        >
          {deck.showPreview ? 'Hide Preview' : 'Quick Preview'}
        </button>
        <button
          onClick={() => onDownload(deck.id, deck.title)}
          className="flex-1 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors font-medium"
        >
          📥 Download
        </button>
      </div>
      
      {deck.showPreview && deck.cardsPreview && (
        <div className="mt-6 pt-6 border-t border-gray-200">
          <EnhancedCardPreview
            cards={deck.cardsPreview}
            totalCardCount={deck.cardCount}
            darkTheme={false}
          />
        </div>
      )}
    </div>
  );
}