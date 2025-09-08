import { Card } from '../types';
import { CARD_PREVIEW_LIMIT } from '../lib/constants';

interface EnhancedCardPreviewProps {
  cards: Card[];
  totalCardCount: number;
  darkTheme?: boolean;
}

export default function EnhancedCardPreview({ cards, totalCardCount, darkTheme = false }: EnhancedCardPreviewProps) {
  const themeClasses = darkTheme 
    ? 'bg-gray-800 border-gray-700 text-white'
    : 'bg-white border-gray-200 text-gray-900';

  return (
    <div className={`border-t p-4 mx-3 mb-3 rounded ${themeClasses}`}>
      <h4 className={`font-medium text-sm mb-3 ${darkTheme ? 'text-gray-200' : 'text-gray-700'}`}>
        Enhanced Flashcard Preview:
      </h4>
      
      <div className="space-y-4 max-h-96 overflow-y-auto">
        {cards.map((card, index) => (
          <div 
            key={index} 
            className={`border rounded-lg p-4 ${darkTheme ? 'border-gray-600 bg-gray-900' : 'border-gray-300 bg-gray-50'} ${card.isVisual ? (darkTheme ? 'border-l-4 border-l-purple-500' : 'border-l-4 border-l-purple-600') : ''}`}
          >
            {/* Visual Card Indicator */}
            {card.isVisual && (
              <div className={`flex items-center gap-1 mb-2 text-xs ${darkTheme ? 'text-purple-400' : 'text-purple-600'}`}>
                <span>🎨</span>
                <span className="font-medium">Visual Learning Card</span>
              </div>
            )}
            {/* Card Image */}
            {card.imageUrl && (
              <div className="mb-3">
                <img 
                  src={card.imageUrl} 
                  alt={card.imagePrompt || "Educational visual aid"}
                  className="w-full h-40 object-contain rounded border bg-white p-2"
                  onError={(e) => {
                    const target = e.target as HTMLImageElement;
                    // Show placeholder text instead of hiding
                    const placeholder = document.createElement('div');
                    placeholder.className = 'w-full h-40 flex items-center justify-center border rounded bg-gray-100 text-gray-500 text-sm';
                    placeholder.textContent = '🖼️ Image: ' + (card.imagePrompt || 'Visual diagram');
                    target.parentNode?.replaceChild(placeholder, target);
                  }}
                />
                {card.imagePrompt && (
                  <p className={`text-xs mt-1 italic ${darkTheme ? 'text-gray-400' : 'text-gray-500'}`}>
                    {card.imagePrompt}
                  </p>
                )}
              </div>
            )}

            {/* Fill-in-the-blank Question */}
            {card.fillInTheBlank ? (
              <div className="mb-3">
                <span className={`text-xs font-semibold ${darkTheme ? 'text-blue-400' : 'text-blue-600'}`}>
                  Fill-in-the-blank Q{index + 1}:
                </span>
                <div className={`text-sm font-medium mt-1 ${darkTheme ? 'text-gray-100' : 'text-gray-900'}`}>
                  {card.fillInTheBlank.question.replace(/\{\{c\d+::(.*?)\}\}/g, '_____')}
                </div>
                <div className={`text-xs mt-1 ${darkTheme ? 'text-gray-400' : 'text-gray-500'}`}>
                  Blanks: {card.fillInTheBlank.blanks.join(', ')}
                </div>
              </div>
            ) : (
              <div className="mb-3">
                <span className={`text-xs font-semibold ${darkTheme ? 'text-blue-400' : 'text-blue-600'}`}>
                  Q{index + 1}:
                </span>
                <div className={`text-sm font-medium mt-1 ${darkTheme ? 'text-gray-100' : 'text-gray-900'}`}>
                  {card.front}
                </div>
              </div>
            )}

            {/* Answer */}
            <div className={`border-t pt-3 mt-3 ${darkTheme ? 'border-gray-600' : 'border-gray-200'}`}>
              <span className={`text-xs font-semibold ${darkTheme ? 'text-green-400' : 'text-green-600'}`}>
                Answer:
              </span>
              <div className={`text-sm mt-1 ${darkTheme ? 'text-gray-200' : 'text-gray-700'}`}>
                {card.back}
              </div>
            </div>

            {/* Hierarchical Tags */}
            {card.hierarchicalTags && card.hierarchicalTags.length > 0 && (
              <div className="mt-3">
                <span className={`text-xs font-semibold ${darkTheme ? 'text-purple-400' : 'text-purple-600'} block mb-1`}>
                  Topics:
                </span>
                <div className="flex flex-wrap gap-1">
                  {card.hierarchicalTags.map((tag, i) => (
                    <span 
                      key={i} 
                      className={`text-xs px-2 py-0.5 rounded font-mono ${
                        darkTheme 
                          ? 'bg-purple-900 text-purple-200 border border-purple-700' 
                          : 'bg-purple-100 text-purple-700 border border-purple-200'
                      }`}
                    >
                      {tag}
                    </span>
                  ))}
                </div>
              </div>
            )}

            {/* Video Links */}
            {card.videoLinks && (card.videoLinks.khanAcademy || card.videoLinks.youtube) && (
              <div className="mt-3">
                <span className={`text-xs font-semibold ${darkTheme ? 'text-red-400' : 'text-red-600'} block mb-1`}>
                  Study Resources:
                </span>
                <div className="flex gap-2 text-xs flex-wrap">
                  {card.videoLinks.khanAcademy && (
                    <a 
                      href={card.videoLinks.khanAcademy}
                      target="_blank"
                      rel="noopener noreferrer"
                      className={`px-2 py-1 rounded hover:opacity-80 transition-opacity ${
                        darkTheme 
                          ? 'bg-blue-900 text-blue-200 hover:bg-blue-800' 
                          : 'bg-blue-100 text-blue-700 hover:bg-blue-200'
                      }`}
                    >
                      🎓 Khan Academy
                    </a>
                  )}
                  {card.videoLinks.youtube && (
                    <a 
                      href={card.videoLinks.youtube}
                      target="_blank"
                      rel="noopener noreferrer"
                      className={`px-2 py-1 rounded hover:opacity-80 transition-opacity ${
                        darkTheme 
                          ? 'bg-red-900 text-red-200 hover:bg-red-800' 
                          : 'bg-red-100 text-red-700 hover:bg-red-200'
                      }`}
                    >
                      📺 YouTube
                    </a>
                  )}
                </div>
              </div>
            )}

            {/* Regular tags (fallback) */}
            {card.tags && card.tags.length > 0 && !card.hierarchicalTags && (
              <div className="mt-3 flex gap-1 flex-wrap">
                {card.tags.map((tag, i) => (
                  <span 
                    key={i} 
                    className={`text-xs px-2 py-0.5 rounded ${
                      darkTheme 
                        ? 'bg-gray-700 text-gray-300' 
                        : 'bg-blue-100 text-blue-700'
                    }`}
                  >
                    {tag}
                  </span>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>
      
      {totalCardCount > CARD_PREVIEW_LIMIT && (
        <div className={`mt-3 text-xs italic text-center ${
          darkTheme ? 'text-gray-400' : 'text-gray-500'
        }`}>
          Showing first {CARD_PREVIEW_LIMIT} of {totalCardCount} enhanced cards. 
          Download the deck to see all cards with full features.
        </div>
      )}
    </div>
  );
}