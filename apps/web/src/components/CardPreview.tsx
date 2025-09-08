import { Card } from '../types';
import { CARD_PREVIEW_LIMIT } from '../lib/constants';

interface CardPreviewProps {
  cards: Card[];
  totalCardCount: number;
}

export default function CardPreview({ cards, totalCardCount }: CardPreviewProps) {
  const displayedCount = cards.length;
  const remainingCount = totalCardCount - displayedCount;

  return (
    <div className="border-t bg-white p-4 mx-3 mb-3 rounded">
      <h4 className="font-medium text-sm text-gray-700 mb-3">Flashcard Preview:</h4>
      
      <div className="space-y-3 max-h-96 overflow-y-auto">
        {cards.map((card, index) => (
          <div key={index} className="border rounded-lg p-3 bg-gray-50">
            <div className="mb-2">
              <span className="text-xs font-semibold text-blue-600">Q{index + 1}:</span>
              <div className="text-sm font-medium mt-1">{card.front}</div>
            </div>
            <div className="border-t pt-2 mt-2">
              <span className="text-xs font-semibold text-green-600">A:</span>
              <div className="text-sm text-gray-700 mt-1">{card.back}</div>
            </div>
            {card.tags && card.tags.length > 0 && (
              <div className="mt-2 flex gap-1">
                {card.tags.map((tag, i) => (
                  <span key={i} className="text-xs bg-blue-100 text-blue-700 px-2 py-0.5 rounded">
                    {tag}
                  </span>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>
      
      {totalCardCount > CARD_PREVIEW_LIMIT && (
        <div className="mt-3 text-xs text-gray-500 italic">
          Showing first {CARD_PREVIEW_LIMIT} of {totalCardCount} cards. Download the deck to see all cards.
        </div>
      )}
    </div>
  );
}