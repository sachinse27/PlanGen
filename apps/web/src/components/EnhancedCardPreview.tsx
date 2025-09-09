import { useState } from 'react';
import { Card } from '../types';

interface EnhancedCardPreviewProps {
  cards: Card[];
  totalCardCount: number;
  deckTitle: string;
}

export default function EnhancedCardPreview({ cards, totalCardCount, deckTitle }: EnhancedCardPreviewProps) {
  const [currentPage, setCurrentPage] = useState(0);
  const [hoveredCard, setHoveredCard] = useState<number | null>(null);
  
  const cardsPerPage = 10;
  const totalPages = Math.ceil(cards.length / cardsPerPage);
  const startIndex = currentPage * cardsPerPage;
  const endIndex = startIndex + cardsPerPage;
  const currentCards = cards.slice(startIndex, endIndex);

  const nextPage = () => {
    if (currentPage < totalPages - 1) {
      setCurrentPage(currentPage + 1);
    }
  };

  const prevPage = () => {
    if (currentPage > 0) {
      setCurrentPage(currentPage - 1);
    }
  };

  const goToPage = (page: number) => {
    setCurrentPage(page);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 p-6">
      {/* Header */}
      <div className="max-w-7xl mx-auto mb-8">
        <div className="text-center">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">{deckTitle}</h1>
          <p className="text-gray-600">
            {totalCardCount} cards total • Page {currentPage + 1} of {totalPages}
          </p>
        </div>
      </div>

      {/* Cards Grid */}
      <div className="max-w-7xl mx-auto">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-3 gap-8 mb-8">
          {currentCards.map((card, index) => {
            const cardIndex = startIndex + index;
            const isHovered = hoveredCard === cardIndex;
            
            return (
              <div
                key={cardIndex}
                className="relative group"
                onMouseEnter={() => setHoveredCard(cardIndex)}
                onMouseLeave={() => setHoveredCard(null)}
              >
                {/* Card Container */}
                <div className="relative w-full h-[500px] perspective-1000">
                  <div className={`
                    relative w-full h-full transition-transform duration-500 preserve-3d
                    ${isHovered ? 'rotate-y-180' : ''}
                  `}>
                    
                    {/* Front Side - Question */}
                    <div className="absolute inset-0 w-full h-full backface-hidden">
                      <div className="h-full bg-white rounded-xl shadow-lg border-2 border-blue-200 p-6 flex flex-col justify-between hover:shadow-xl transition-shadow">
                        {/* Card Number */}
                        <div className="flex justify-between items-start mb-4">
                          <span className="bg-blue-100 text-blue-800 text-sm font-semibold px-3 py-1 rounded-full">
                            Card {cardIndex + 1}
                          </span>
                          <div className="text-xs text-gray-400">
                            Hover to reveal
                          </div>
                        </div>
                        
                        {/* Question */}
                        <div className="flex-1 flex items-center justify-center">
                          <div className="text-center">
                            <div className="text-lg font-semibold text-gray-900 mb-3">
                              {card.front}
                            </div>
                            {card.imageUrl && (
                              <div className="mt-4">
                                <img 
                                  src={card.imageUrl} 
                                  alt="Question visual"
                                  className="max-w-full h-32 object-contain mx-auto rounded shadow-sm border"
                                />
                              </div>
                            )}
                          </div>
                        </div>
                        
                        {/* Tags */}
                        {card.tags && card.tags.length > 0 && (
                          <div className="flex flex-wrap gap-1 mt-4">
                            {card.tags.slice(0, 2).map((tag, i) => (
                              <span key={i} className="text-xs bg-gray-100 text-gray-600 px-2 py-1 rounded">
                                {tag}
                              </span>
                            ))}
                            {card.tags.length > 2 && (
                              <span className="text-xs text-gray-400">+{card.tags.length - 2}</span>
                            )}
                          </div>
                        )}
                      </div>
                    </div>

                    {/* Back Side - Answer & Resources */}
                    <div className="absolute inset-0 w-full h-full backface-hidden rotate-y-180">
                      <div className="h-full bg-gradient-to-br from-green-50 to-emerald-100 rounded-xl shadow-lg border-2 border-green-200 p-6 flex flex-col">
                        {/* Answer Header */}
                        <div className="flex justify-between items-start mb-4">
                          <span className="bg-green-100 text-green-800 text-sm font-semibold px-3 py-1 rounded-full">
                            Answer
                          </span>
                          <div className="text-xs text-gray-400">
                            Card {cardIndex + 1}
                          </div>
                        </div>
                        
                        {/* Answer Text */}
                        <div className="mb-4 flex-1">
                          <div className="text-sm font-medium text-gray-900 mb-3">
                            {card.back}
                          </div>
                          
                          {/* Fill in the blank info */}
                          {card.fillInTheBlank && (
                            <div className="text-xs text-gray-600 bg-white/50 p-2 rounded">
                              <strong>Fill-in-the-blank:</strong>{' '}
                              <span dangerouslySetInnerHTML={{
                                __html: card.fillInTheBlank.question
                                  .replace(/\{\{c\d+::(.*?)\}\}/g, '<span class="bg-yellow-200 px-1 rounded font-semibold">$1</span>')
                              }} />
                            </div>
                          )}
                        </div>

                        {/* Resources Section */}
                        {card.references && (
                          <div className="space-y-2 text-xs">
                            {/* Video Links */}
                            {card.references.videoLinks && card.references.videoLinks.length > 0 && (
                              <div>
                                <div className="font-semibold text-red-600 mb-1">📺 PlanGen Videos:</div>
                                {card.references.videoLinks.slice(0, 1).map((link, i) => (
                                  <a key={i} href={link} target="_blank" rel="noopener noreferrer" 
                                     className="block text-blue-600 hover:underline truncate">
                                    {link.includes('youtube') ? 'YouTube Video' : 'Video Link'}
                                  </a>
                                ))}
                              </div>
                            )}
                            
                            {/* Educational Links */}
                            {card.references.educationalLinks && card.references.educationalLinks.length > 0 && (
                              <div>
                                <div className="font-semibold text-blue-600 mb-1">🎓 PlanGen Learning:</div>
                                {card.references.educationalLinks.slice(0, 2).map((link, i) => (
                                  <a key={i} href={link} target="_blank" rel="noopener noreferrer"
                                     className="block text-blue-600 hover:underline truncate">
                                    {link.includes('khan') ? 'Khan Academy' : 
                                     link.includes('coursera') ? 'Coursera' :
                                     link.includes('mit') ? 'MIT Resources' : 'Educational Resource'}
                                  </a>
                                ))}
                              </div>
                            )}
                            
                            {/* PlanGen Suggested Searches */}
                            {card.references.suggestedSearches && card.references.suggestedSearches.length > 0 && (
                              <div>
                                <div className="font-semibold text-purple-600 mb-1">🔍 PlanGen Suggests:</div>
                                <div className="space-y-1">
                                  {card.references.suggestedSearches.slice(0, 2).map((search, i) => (
                                    <div key={i} className="text-gray-600 text-xs bg-white/50 px-2 py-1 rounded">
                                      "{search}"
                                    </div>
                                  ))}
                                </div>
                              </div>
                            )}
                          </div>
                        )}
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            );
          })}
        </div>

        {/* Pagination */}
        {totalPages > 1 && (
          <div className="flex justify-center items-center space-x-4">
            <button
              onClick={prevPage}
              disabled={currentPage === 0}
              className="px-4 py-2 bg-white border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              Previous
            </button>
            
            <div className="flex space-x-2">
              {Array.from({ length: Math.min(totalPages, 7) }, (_, i) => {
                let pageNum = i;
                if (totalPages > 7 && currentPage > 3) {
                  pageNum = Math.max(0, Math.min(totalPages - 7, currentPage - 3)) + i;
                }
                
                return (
                  <button
                    key={pageNum}
                    onClick={() => goToPage(pageNum)}
                    className={`w-10 h-10 rounded-md text-sm font-medium ${
                      currentPage === pageNum
                        ? 'bg-blue-600 text-white'
                        : 'bg-white text-gray-700 border border-gray-300 hover:bg-gray-50'
                    }`}
                  >
                    {pageNum + 1}
                  </button>
                );
              })}
            </div>
            
            <button
              onClick={nextPage}
              disabled={currentPage === totalPages - 1}
              className="px-4 py-2 bg-white border border-gray-300 rounded-md shadow-sm text-sm font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              Next
            </button>
          </div>
        )}

        {/* Download Section */}
        <div className="mt-12 text-center">
          <div className="bg-white rounded-lg shadow-md p-6 max-w-md mx-auto">
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Ready to Study?</h3>
            <p className="text-gray-600 mb-4">
              Download your {totalCardCount} flashcards to start studying with Anki.
            </p>
            <button className="bg-blue-600 hover:bg-blue-700 text-white font-medium py-2 px-6 rounded-lg transition-colors">
              Download Deck (.apkg)
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}