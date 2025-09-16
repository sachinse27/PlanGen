'use client';

import React, { useState } from 'react';
import { useRouter } from 'next/navigation';
import MultiSourceInput from '../../components/MultiSourceInput';
import EnhancedCardPreview from '../../components/EnhancedCardPreview';
import { deckApi } from '../../lib/api';
import { ArrowLeft, BookOpen, Target, Clock, TrendingUp } from 'lucide-react';

export default function MultiSourcePage() {
  const router = useRouter();
  const [isProcessing, setIsProcessing] = useState(false);
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (sources: {
    files: File[];
    urls: string[];
    textInputs: { title: string; content: string }[];
  }) => {
    setIsProcessing(true);
    setError(null);

    try {
      const title = `MCAT Study Deck - ${new Date().toLocaleDateString()}`;
      const settings = {
        includeImages: true,
        includeVideoLinks: true,
        useHierarchicalTags: true,
        useFillInTheBlank: true,
        subject: 'MCAT',
        difficultyLevel: 'intermediate',
        cardCount: 30
      };

      const response = await deckApi.createFromMultipleSources(
        'multi-source-workspace', // You might want to get this from user context
        title,
        sources,
        settings
      );

      setResult(response);
      
    } catch (err: any) {
      setError(err.message || 'Failed to create flashcards from multiple sources');
    } finally {
      setIsProcessing(false);
    }
  };

  if (result) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
        <div className="container mx-auto px-4 py-8">
          <div className="mb-6">
            <button
              onClick={() => setResult(null)}
              className="flex items-center space-x-2 text-blue-600 hover:text-blue-800 mb-4"
            >
              <ArrowLeft className="w-4 h-4" />
              <span>Create Another Deck</span>
            </button>
            
            {/* Results Summary */}
            <div className="bg-white rounded-lg shadow-lg p-6 mb-6">
              <h2 className="text-2xl font-bold text-gray-900 mb-4">
                📚 Multi-Source Deck Created Successfully!
              </h2>
              
              <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
                <div className="text-center p-4 bg-green-50 rounded-lg">
                  <BookOpen className="w-8 h-8 text-green-600 mx-auto mb-2" />
                  <div className="text-2xl font-bold text-green-600">{result.card_count}</div>
                  <div className="text-sm text-gray-600">Flashcards</div>
                </div>
                
                <div className="text-center p-4 bg-blue-50 rounded-lg">
                  <Target className="w-8 h-8 text-blue-600 mx-auto mb-2" />
                  <div className="text-2xl font-bold text-blue-600">{result.sources_processed.length}</div>
                  <div className="text-sm text-gray-600">Sources</div>
                </div>
                
                <div className="text-center p-4 bg-purple-50 rounded-lg">
                  <TrendingUp className="w-8 h-8 text-purple-600 mx-auto mb-2" />
                  <div className="text-2xl font-bold text-purple-600">{result.summary.subjects_covered.length}</div>
                  <div className="text-sm text-gray-600">Subjects</div>
                </div>
                
                <div className="text-center p-4 bg-orange-50 rounded-lg">
                  <Clock className="w-8 h-8 text-orange-600 mx-auto mb-2" />
                  <div className="text-2xl font-bold text-orange-600">
                    {Math.ceil(result.card_count * 0.5)}
                  </div>
                  <div className="text-sm text-gray-600">Min Study</div>
                </div>
              </div>

              {/* Study Order Recommendation */}
              {result.study_order && result.study_order.length > 0 && (
                <div className="bg-gradient-to-r from-blue-50 to-indigo-50 rounded-lg p-4 mb-6">
                  <h3 className="text-lg font-semibold text-gray-900 mb-3">
                    🎯 Recommended Study Order
                  </h3>
                  <div className="space-y-2">
                    {result.study_order.map((item: any, index: number) => (
                      <div key={index} className="flex items-center space-x-3">
                        <div className="w-6 h-6 bg-blue-600 text-white rounded-full flex items-center justify-center text-sm font-bold">
                          {index + 1}
                        </div>
                        <div>
                          <span className="font-medium capitalize">{item.subject}</span>
                          <span className="text-gray-600"> ({item.source_count} sources)</span>
                          <p className="text-xs text-gray-500">{item.reason}</p>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Sources Summary */}
              <div className="bg-gray-50 rounded-lg p-4">
                <h3 className="text-lg font-semibold text-gray-900 mb-3">
                  📋 Sources Processed
                </h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                  {result.sources_processed.map((source: any, index: number) => (
                    <div key={index} className="flex items-center justify-between p-3 bg-white rounded border">
                      <div>
                        <p className="font-medium text-sm">{source.name}</p>
                        <p className="text-xs text-gray-600 capitalize">
                          {source.subject} • {source.confidence.toFixed(1)}% confidence
                        </p>
                      </div>
                      <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>

          {/* Card Preview */}
          <EnhancedCardPreview
            cards={result.cards}
            totalCardCount={result.card_count}
            deckTitle={result.title}
            deckId={result.deck_id}
          />
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="container mx-auto px-4 py-8">
        <div className="mb-8">
          <div className="flex justify-between items-center mb-6">
            <div className="flex items-center space-x-4">
              <button
                onClick={() => router.push('/dashboard')}
                className="flex items-center space-x-2 text-blue-600 hover:text-blue-800"
              >
                <ArrowLeft className="w-4 h-4" />
                <span>📚 PlanGen</span>
              </button>
            </div>
            <div className="flex gap-3">
              <button
                onClick={() => router.push('/generate')}
                className="bg-blue-100 text-blue-700 border border-blue-300 px-6 py-3 rounded-lg font-medium hover:bg-blue-200 transition-all duration-300 flex items-center gap-2"
              >
                📄 Try Single File
              </button>
              <button
                onClick={() => router.push('/dashboard')}
                className="bg-gray-100 text-gray-700 border border-gray-300 px-6 py-3 rounded-lg font-medium hover:bg-gray-200 transition-all duration-300 flex items-center gap-2"
              >
                ← Dashboard
              </button>
            </div>
          </div>
          
          <div className="text-center mb-8">
            <h1 className="text-4xl font-bold text-gray-900 mb-4">
              🎓 Multi-Source MCAT Flashcard Generator
            </h1>
            <p className="text-xl text-gray-600 max-w-3xl mx-auto">
              Combine multiple study materials into comprehensive MCAT flashcards. 
              Upload files, add URLs, paste notes - we'll verify MCAT relevance and organize by subject.
            </p>
          </div>

          {/* Feature Highlights */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
            <div className="bg-white rounded-lg p-6 text-center shadow-md">
              <div className="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <BookOpen className="w-6 h-6 text-blue-600" />
              </div>
              <h3 className="text-lg font-semibold text-gray-900 mb-2">Multiple Sources</h3>
              <p className="text-gray-600 text-sm">
                Upload PDFs, add URLs from Khan Academy, paste your notes - combine everything
              </p>
            </div>

            <div className="bg-white rounded-lg p-6 text-center shadow-md">
              <div className="w-12 h-12 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <Target className="w-6 h-6 text-green-600" />
              </div>
              <h3 className="text-lg font-semibold text-gray-900 mb-2">MCAT Verification</h3>
              <p className="text-gray-600 text-sm">
                AI verifies all content for MCAT relevance across Biology, Chemistry, Physics, and more
              </p>
            </div>

            <div className="bg-white rounded-lg p-6 text-center shadow-md">
              <div className="w-12 h-12 bg-purple-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <TrendingUp className="w-6 h-6 text-purple-600" />
              </div>
              <h3 className="text-lg font-semibold text-gray-900 mb-2">Smart Organization</h3>
              <p className="text-gray-600 text-sm">
                Automatically organized by subject with suggested study order for optimal learning
              </p>
            </div>
          </div>
        </div>

        {error && (
          <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg">
            <p className="text-red-800">{error}</p>
          </div>
        )}

        <MultiSourceInput
          onSubmit={handleSubmit}
          isProcessing={isProcessing}
        />
      </div>
    </div>
  );
}