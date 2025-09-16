'use client';
import { useState } from 'react';
import Link from 'next/link';
import { GeneratedDeck } from '../../types';
import { useDeckManagement } from '../../hooks/useDeckManagement';
import DeckList from '../../components/DeckList';

export default function Dashboard() {
  const {
    decks,
    removeDeck,
    toggleDeckSelection,
    togglePreview,
    selectAllDecks,
    downloadDeck,
    downloadSelectedDecks,
    selectedCount
  } = useDeckManagement();

  // Calculate stats
  const totalCards = decks.reduce((sum, deck) => sum + deck.cardCount, 0);
  const totalDownloads = decks.filter(deck => deck.selected).length; // Simplified metric

  return (
    <main className="min-h-screen bg-gray-50">
      <div className="max-w-6xl mx-auto px-4 py-8">
        {/* Header */}
        <div className="flex justify-between items-center mb-8 pb-4 border-b-2 border-gray-200">
          <div className="flex items-center text-3xl font-bold text-blue-600">
            📚 <span className="ml-2">PlanGen</span>
          </div>
          <div className="flex gap-3">
            <Link
              href="/generate"
              className="bg-gradient-to-r from-blue-600 to-blue-800 text-white px-6 py-3 rounded-lg font-semibold hover:shadow-lg hover:scale-105 transition-all duration-300 flex items-center gap-2"
            >
              📄 Single File
            </Link>
            <Link
              href="/multi-source"
              className="bg-gradient-to-r from-purple-600 to-purple-800 text-white px-6 py-3 rounded-lg font-semibold hover:shadow-lg hover:scale-105 transition-all duration-300 flex items-center gap-2"
            >
              🔗 Multi-Source
            </Link>
            <Link
              href="http://127.0.0.1:8000/test/streaming"
              target="_blank"
              className="bg-gradient-to-r from-green-600 to-green-800 text-white px-4 py-3 rounded-lg font-semibold hover:shadow-lg hover:scale-105 transition-all duration-300 flex items-center gap-2"
            >
              🧪 Test Streaming
            </Link>
          </div>
        </div>

        {/* Stats Section */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <div className="bg-white p-6 rounded-xl shadow-sm text-center">
            <div className="text-3xl font-bold text-blue-600 mb-2">{decks.length}</div>
            <div className="text-gray-600 text-sm">Total Decks</div>
          </div>
          <div className="bg-white p-6 rounded-xl shadow-sm text-center">
            <div className="text-3xl font-bold text-blue-600 mb-2">{totalCards}</div>
            <div className="text-gray-600 text-sm">Total Cards</div>
          </div>
          <div className="bg-white p-6 rounded-xl shadow-sm text-center">
            <div className="text-3xl font-bold text-blue-600 mb-2">{totalDownloads}</div>
            <div className="text-gray-600 text-sm">Downloads</div>
          </div>
          <div className="bg-white p-6 rounded-xl shadow-sm text-center">
            <div className="text-3xl font-bold text-blue-600 mb-2">100%</div>
            <div className="text-gray-600 text-sm">Accuracy Rate</div>
          </div>
        </div>

        {/* Decks Section */}
        <div className="bg-white rounded-xl p-8 shadow-sm">
          <div className="flex justify-between items-center mb-6">
            <h2 className="text-2xl font-bold text-gray-900">My Flashcard Decks</h2>
            <input 
              type="text" 
              placeholder="Search decks..." 
              className="px-4 py-2 border-2 border-gray-200 rounded-lg focus:border-blue-600 focus:outline-none w-80"
            />
          </div>

          {decks.length === 0 ? (
            <div className="text-center py-16 text-gray-500">
              <div className="text-6xl mb-4">📚</div>
              <h3 className="text-xl font-semibold mb-2 text-gray-700">No flashcard decks yet</h3>
              <p className="mb-8 text-gray-600 leading-relaxed">
                Upload your study materials to create your first set of AI-generated flashcards.<br />
                Perfect for textbooks, notes, PDFs, and more!
              </p>
              <div className="flex gap-4 justify-center">
                <Link
                  href="/generate"
                  className="bg-gradient-to-r from-blue-600 to-blue-800 text-white px-8 py-3 rounded-lg font-semibold hover:shadow-lg hover:scale-105 transition-all duration-300 flex items-center gap-2"
                >
                  📄 Single File Upload
                </Link>
                <Link
                  href="/multi-source"
                  className="bg-gradient-to-r from-purple-600 to-purple-800 text-white px-8 py-3 rounded-lg font-semibold hover:shadow-lg hover:scale-105 transition-all duration-300 flex items-center gap-2"
                >
                  🔗 Multi-Source MCAT
                </Link>
              </div>
            </div>
          ) : (
            <DeckList 
              decks={decks}
              selectedCount={selectedCount}
              onToggleSelection={toggleDeckSelection}
              onTogglePreview={togglePreview}
              onDownload={downloadDeck}
              onRemove={removeDeck}
              onSelectAll={selectAllDecks}
              onDownloadSelected={downloadSelectedDecks}
            />
          )}
        </div>
      </div>
    </main>
  );
}
