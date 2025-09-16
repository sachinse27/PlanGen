'use client';
import { useState, useRef } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { GeneratedDeck, DeckGenerationSettings } from '../../types';
import { deckApi } from '../../lib/api';
import EnhancedCardPreview from '../../components/EnhancedCardPreview';
import {
  DEFAULT_WORKSPACE_ID,
  DEFAULT_DECK_TITLE,
  ACCEPTED_FILE_TYPES,
  DEFAULT_DECK_SETTINGS,
  MESSAGES
} from '../../lib/constants';

export default function GeneratePage() {
  const router = useRouter();
  const [title, setTitle] = useState(DEFAULT_DECK_TITLE);
  const [workspaceId, setWorkspaceId] = useState(DEFAULT_WORKSPACE_ID);
  const [cardCount, setCardCount] = useState(15);
  const [extractImages, setExtractImages] = useState(true);
  const [preserveLinks, setPreserveLinks] = useState(true);
  const [fillInBlank, setFillInBlank] = useState(true);
  const [difficulty, setDifficulty] = useState('Auto-detect from content');
  const [isProcessing, setIsProcessing] = useState(false);
  const [showPreview, setShowPreview] = useState(false);
  const [showFullPreview, setShowFullPreview] = useState(false);
  const [generatedDeck, setGeneratedDeck] = useState<GeneratedDeck | null>(null);
  const [uploadedFile, setUploadedFile] = useState<File | null>(null);
  const fileRef = useRef<HTMLInputElement | null>(null);

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      setUploadedFile(file);
    }
  };

  const removeFile = () => {
    setUploadedFile(null);
    if (fileRef.current) {
      fileRef.current.value = '';
    }
  };

  const generateCards = async () => {
    if (!uploadedFile) return;

    setIsProcessing(true);
    try {
      const settings: DeckGenerationSettings = {
        includeImages: extractImages,
        includeVideoLinks: preserveLinks,
        useHierarchicalTags: true,
        useFillInTheBlank: fillInBlank,
        useDarkTheme: true,
        subject: 'General',
        difficultyLevel: difficulty.toLowerCase().replace(/[^a-z]/g, '') as 'beginner' | 'intermediate' | 'advanced',
        cardCount: cardCount
      };

      const data = await deckApi.createFromFile(workspaceId, title, uploadedFile, settings);
      
      const newDeck: GeneratedDeck = {
        id: data.deck_id,
        title: title,
        cardCount: data.card_count,
        source: 'file',
        filename: uploadedFile.name,
        selected: true,
        cardsPreview: data.cards_preview,
        showPreview: false
      };
      
      setGeneratedDeck(newDeck);
      setShowPreview(true);
    } catch (error) {
      console.error('Failed to generate cards:', error);
    } finally {
      setIsProcessing(false);
    }
  };

  const exportDeck = async () => {
    if (!generatedDeck) return;
    
    try {
      const blob = await deckApi.downloadDeck(generatedDeck.id);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `${generatedDeck.title}.apkg`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
      
      // Show success message
      alert(`✅ Success! Downloaded "${generatedDeck.title}.apkg" with ${generatedDeck.cardCount} cards.\n\n📱 Import this file into Anki to start studying!`);
      
      // Navigate back to dashboard
      router.push('/dashboard');
    } catch (error) {
      console.error('Failed to download deck:', error);
      alert('❌ Download failed. Please try again.');
    }
  };

  return (
    <main className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 py-8">
        {/* Header */}
        <div className="flex justify-between items-center mb-8 pb-4 border-b-2 border-gray-200">
          <Link href="/dashboard" className="flex items-center text-3xl font-bold text-blue-600">
            📚 <span className="ml-2">PlanGen</span>
          </Link>
          <div className="flex gap-3">
            <Link
              href="/multi-source"
              className="bg-purple-100 text-purple-700 border border-purple-300 px-6 py-3 rounded-lg font-medium hover:bg-purple-200 transition-all duration-300 flex items-center gap-2"
            >
              🔗 Try Multi-Source
            </Link>
            <Link
              href="/dashboard"
              className="bg-gray-100 text-gray-700 border border-gray-300 px-6 py-3 rounded-lg font-medium hover:bg-gray-200 transition-all duration-300 flex items-center gap-2"
            >
              ← Dashboard
            </Link>
          </div>
        </div>

        {/* Main Content */}
        <div className="grid grid-cols-1 lg:grid-cols-5 gap-8">
          {/* Left Panel - Upload & Settings */}
          <div className="lg:col-span-2 bg-white rounded-xl p-8 shadow-sm h-fit">
            <h2 className="text-xl font-bold mb-6 flex items-center">
              📤 <span className="ml-2">Upload & Configure</span>
            </h2>

            {/* Upload Area */}
            <div 
              className={`border-3 border-dashed ${uploadedFile ? 'border-green-400 bg-green-50' : 'border-gray-300 bg-gray-50'} rounded-xl p-8 text-center mb-6 cursor-pointer transition-all duration-300 hover:border-blue-400 hover:bg-blue-50`}
              onClick={() => fileRef.current?.click()}
            >
              <div className="text-4xl mb-4">{uploadedFile ? '✅' : '📁'}</div>
              <div className="mb-4">
                <h3 className="text-lg font-semibold mb-2">
                  {uploadedFile ? 'File uploaded successfully!' : 'Drop your study materials here'}
                </h3>
                <p className="text-gray-600">
                  {uploadedFile ? uploadedFile.name : 'or click to browse files'}
                </p>
                <div className="flex justify-center gap-2 mt-3 flex-wrap">
                  <span className="bg-gray-200 text-gray-700 px-2 py-1 rounded text-sm">PDF</span>
                  <span className="bg-gray-200 text-gray-700 px-2 py-1 rounded text-sm">DOCX</span>
                  <span className="bg-gray-200 text-gray-700 px-2 py-1 rounded text-sm">TXT</span>
                  <span className="bg-gray-200 text-gray-700 px-2 py-1 rounded text-sm">MD</span>
                </div>
              </div>
              <button className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700 transition-colors">
                Choose Files
              </button>
              <input 
                ref={fileRef}
                type="file"
                accept={ACCEPTED_FILE_TYPES}
                onChange={handleFileUpload}
                className="hidden"
              />
            </div>

            {/* File Preview */}
            {uploadedFile && (
              <div className="bg-green-50 border-2 border-green-400 rounded-lg p-4 mb-6">
                <div className="flex items-center justify-between">
                  <div className="flex items-center">
                    <div className="text-2xl mr-4">📄</div>
                    <div>
                      <div className="font-semibold">{uploadedFile.name}</div>
                      <div className="text-gray-600 text-sm">
                        {(uploadedFile.size / 1024 / 1024).toFixed(2)} MB
                      </div>
                    </div>
                  </div>
                  <button 
                    onClick={removeFile}
                    className="bg-red-600 text-white px-3 py-1 rounded hover:bg-red-700 transition-colors"
                  >
                    ✕
                  </button>
                </div>
              </div>
            )}

            {/* Settings */}
            <div className="border-t pt-6">
              <h3 className="text-lg font-semibold mb-4 flex items-center">
                ⚙️ <span className="ml-2">Generation Settings</span>
              </h3>
              
              <div className="space-y-6">
                <div>
                  <label className="block font-medium text-gray-700 mb-2">Deck Title</label>
                  <input 
                    type="text"
                    value={title}
                    onChange={(e) => setTitle(e.target.value)}
                    placeholder="e.g., Biology Chapter 8"
                    className="w-full px-4 py-2 border-2 border-gray-200 rounded-lg focus:border-blue-600 focus:outline-none"
                  />
                </div>

                <div>
                  <label className="block font-medium text-gray-700 mb-2">Number of Cards</label>
                  <input 
                    type="range"
                    min="5"
                    max="30"
                    value={cardCount}
                    onChange={(e) => setCardCount(parseInt(e.target.value))}
                    className="w-full"
                  />
                  <div className="flex justify-between text-sm text-gray-600 mt-2">
                    <span>5 (Fast)</span>
                    <span className="font-bold text-gray-900">{cardCount} cards</span>
                    <span>30 (Slower)</span>
                  </div>
                </div>

                <div>
                  <label className="block font-medium text-gray-700 mb-2">Difficulty Level</label>
                  <select 
                    value={difficulty}
                    onChange={(e) => setDifficulty(e.target.value)}
                    className="w-full px-4 py-2 border-2 border-gray-200 rounded-lg focus:border-blue-600 focus:outline-none"
                  >
                    <option>Auto-detect from content</option>
                    <option>Basic concepts</option>
                    <option>Intermediate</option>
                    <option>Advanced</option>
                  </select>
                </div>

                <div>
                  <label className="block font-medium text-gray-700 mb-3">Advanced Options</label>
                  <div className="space-y-3">
                    <div className="flex items-center">
                      <input 
                        type="checkbox"
                        id="extractImages"
                        checked={extractImages}
                        onChange={(e) => setExtractImages(e.target.checked)}
                        className="w-4 h-4 text-blue-600 mr-3"
                      />
                      <label htmlFor="extractImages" className="font-medium">
                        🖼️ Extract images from document
                      </label>
                    </div>
                    <div className="flex items-center">
                      <input 
                        type="checkbox"
                        id="preserveLinks"
                        checked={preserveLinks}
                        onChange={(e) => setPreserveLinks(e.target.checked)}
                        className="w-4 h-4 text-blue-600 mr-3"
                      />
                      <label htmlFor="preserveLinks" className="font-medium">
                        🔗 Preserve existing links
                      </label>
                    </div>
                    <div className="flex items-center">
                      <input 
                        type="checkbox"
                        id="fillInBlank"
                        checked={fillInBlank}
                        onChange={(e) => setFillInBlank(e.target.checked)}
                        className="w-4 h-4 text-blue-600 mr-3"
                      />
                      <label htmlFor="fillInBlank" className="font-medium">
                        ✏️ Fill-in-the-blank format
                      </label>
                    </div>
                  </div>
                </div>
              </div>

              <button 
                onClick={generateCards}
                disabled={!uploadedFile || isProcessing}
                className={`w-full mt-8 px-6 py-4 rounded-xl font-bold text-lg transition-all duration-300 ${
                  !uploadedFile || isProcessing
                    ? 'bg-gray-400 cursor-not-allowed' 
                    : 'bg-gradient-to-r from-green-600 to-green-700 hover:shadow-lg hover:scale-105 text-white'
                }`}
              >
                {isProcessing ? '⏳ Generating...' : '🚀 Generate Flashcards'}
              </button>
            </div>
          </div>

          {/* Right Panel - Preview */}
          <div className="lg:col-span-3 bg-white rounded-xl p-8 shadow-sm">
            <h2 className="text-xl font-bold mb-6 flex items-center">
              👁️ <span className="ml-2">Cards Preview</span>
            </h2>

            {/* Processing State */}
            {isProcessing && (
              <div className="text-center py-16">
                <div className="animate-spin w-12 h-12 border-4 border-gray-300 border-l-blue-600 rounded-full mx-auto mb-4"></div>
                <h3 className="text-lg font-semibold mb-2">🤖 AI is creating {cardCount} flashcards...</h3>
                <p className="text-gray-600 mb-2">Analyzing your content and extracting key concepts</p>
                <div className="text-sm text-gray-500">
                  ⏱️ Expected time: ~{Math.ceil(cardCount / 5)} minutes
                </div>
                <div className="mt-4 text-xs text-gray-400">
                  💡 Tip: Smaller documents (5-15 cards) generate faster
                </div>
              </div>
            )}

            {/* Empty State */}
            {!isProcessing && !showPreview && (
              <div className="text-center py-16 text-gray-500">
                <div className="text-6xl mb-4">👁️</div>
                <h3 className="text-xl font-semibold mb-2 text-gray-700">No cards generated yet</h3>
                <p className="text-gray-600">Upload a file and click "Generate Flashcards" to see your cards here</p>
              </div>
            )}

            {/* Cards Preview */}
            {showPreview && generatedDeck && (
              <div>
                {/* Stats */}
                <div className="grid grid-cols-4 gap-4 mb-8 p-4 bg-gray-50 rounded-lg">
                  <div className="text-center">
                    <div className="text-2xl font-bold text-blue-600">{generatedDeck.cardCount}</div>
                    <div className="text-sm text-gray-600">Cards</div>
                  </div>
                  <div className="text-center">
                    <div className="text-2xl font-bold text-blue-600">✓</div>
                    <div className="text-sm text-gray-600">Generated</div>
                  </div>
                  <div className="text-center">
                    <div className="text-2xl font-bold text-blue-600">📚</div>
                    <div className="text-sm text-gray-600">Ready</div>
                  </div>
                  <div className="text-center">
                    <div className="text-2xl font-bold text-blue-600">🎯</div>
                    <div className="text-sm text-gray-600">Quality</div>
                  </div>
                </div>

                {/* Preview & Download Buttons */}
                <div className="grid grid-cols-2 gap-4 mb-8">
                  <button 
                    onClick={() => setShowFullPreview(true)}
                    className="bg-gradient-to-r from-purple-600 to-purple-700 text-white px-6 py-4 rounded-xl font-bold text-lg hover:shadow-lg hover:scale-105 transition-all duration-300"
                  >
                    👁️ Full Card Preview
                  </button>
                  <button 
                    onClick={exportDeck}
                    className="bg-gradient-to-r from-blue-600 to-blue-800 text-white px-6 py-4 rounded-xl font-bold text-lg hover:shadow-lg hover:scale-105 transition-all duration-300"
                  >
                    📥 Download Anki Deck
                  </button>
                </div>

                {/* Quick Preview - First 3 Cards */}
                <div className="space-y-4">
                  <h3 className="text-lg font-semibold text-gray-700 mb-4">Quick Preview (3 of {generatedDeck.cardCount} cards):</h3>
                  {generatedDeck.cardsPreview?.slice(0, 3).map((card, index) => (
                    <div key={index} className="bg-white border-2 border-gray-200 rounded-lg p-4">
                      <div className="flex items-center justify-between mb-2">
                        <span className="text-xs font-medium text-blue-600 bg-blue-100 px-2 py-1 rounded-full">
                          Card {index + 1}
                        </span>
                        <span className="text-xs text-gray-500">
                          {card.type === 'cloze' ? 'Fill-in-blank' : 'Q&A'}
                        </span>
                      </div>
                      <div className="text-lg font-medium text-gray-900 mb-2">
                        {card.front.length > 100 ? card.front.substring(0, 100) + '...' : card.front}
                      </div>
                      <div className="text-sm text-gray-600">
                        {card.back.length > 80 ? card.back.substring(0, 80) + '...' : card.back}
                      </div>
                    </div>
                  ))}
                  <div className="text-center">
                    <button 
                      onClick={() => setShowFullPreview(true)}
                      className="text-purple-600 hover:text-purple-800 font-medium"
                    >
                      → View all {generatedDeck.cardCount} cards with enhanced preview
                    </button>
                  </div>
                </div>
              </div>
            )}

            {/* Enhanced Full Preview Modal */}
            {showFullPreview && generatedDeck && (
              <div className="fixed inset-0 bg-black bg-opacity-50 z-50 flex items-center justify-center p-4">
                <div className="bg-white rounded-xl max-w-7xl max-h-[90vh] w-full overflow-hidden">
                  <div className="p-4 border-b flex justify-between items-center">
                    <h2 className="text-xl font-bold">{generatedDeck.title} - Full Preview</h2>
                    <button
                      onClick={() => setShowFullPreview(false)}
                      className="px-4 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 transition-colors"
                    >
                      Close Preview
                    </button>
                  </div>
                  <div className="overflow-auto max-h-[calc(90vh-80px)]">
                    <EnhancedCardPreview
                      cards={generatedDeck.cardsPreview || []}
                      totalCardCount={generatedDeck.cardCount}
                      deckTitle={generatedDeck.title}
                    />
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </main>
  );
}