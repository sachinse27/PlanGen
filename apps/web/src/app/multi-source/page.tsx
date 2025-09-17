'use client';

import React, { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import MultiSourceInput from '../../components/MultiSourceInput';
import EnhancedCardPreview from '../../components/EnhancedCardPreview';
import SubjectSelectionModal from '../../components/SubjectSelectionModal';
import { deckApi } from '../../lib/api';
import { ArrowLeft, BookOpen, Target, Clock, TrendingUp } from 'lucide-react';

export default function MultiSourcePage() {
  const router = useRouter();
  const [isProcessing, setIsProcessing] = useState(false);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);
  const [analysisResult, setAnalysisResult] = useState<any>(null);
  const [currentSources, setCurrentSources] = useState<any>(null);
  const [startTime, setStartTime] = useState<number | null>(null);
  const [elapsedTime, setElapsedTime] = useState<number>(0);
  const [abortController, setAbortController] = useState<AbortController | null>(null);

  // Timer effect
  useEffect(() => {
    let interval: NodeJS.Timeout;
    if (startTime && (isAnalyzing || isProcessing)) {
      interval = setInterval(() => {
        setElapsedTime(Math.floor((Date.now() - startTime) / 1000));
      }, 1000);
    }
    return () => {
      if (interval) clearInterval(interval);
    };
  }, [startTime, isAnalyzing, isProcessing]);

  // Cleanup effect - abort operations when component unmounts
  useEffect(() => {
    return () => {
      if (abortController) {
        console.log('🛑 Component unmounting - cancelling operations');
        abortController.abort();
      }
    };
  }, [abortController]);

  // Prevent multiple concurrent operations
  useEffect(() => {
    const handleBeforeUnload = (event: BeforeUnloadEvent) => {
      if (isAnalyzing || isProcessing) {
        event.preventDefault();
        event.returnValue = 'Processing is in progress. Are you sure you want to leave?';
        return event.returnValue;
      }
    };

    window.addEventListener('beforeunload', handleBeforeUnload);
    return () => {
      window.removeEventListener('beforeunload', handleBeforeUnload);
    };
  }, [isAnalyzing, isProcessing]);

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  const getEstimatedTime = (sources: any) => {
    if (!sources) return null;
    const totalFiles = sources.files?.length || 0;
    const totalUrls = sources.urls?.length || 0;
    const totalTexts = sources.textInputs?.length || 0;
    const totalSources = totalFiles + totalUrls + totalTexts;
    // Estimate 30 seconds per source for analysis + 2-5 minutes for generation
    return totalSources * 30 + (isProcessing ? 180 : 0); // seconds
  };

  const handleSubmit = async (sources: {
    files: File[];
    urls: string[];
    textInputs: { title: string; content: string }[];
  }) => {
    // Cancel any existing operations first
    if (abortController) {
      console.log('🛑 Cancelling existing operation before starting new one');
      abortController.abort();
    }

    // Create abort controller for this operation
    const controller = new AbortController();
    setAbortController(controller);

    setStartTime(Date.now());
    setElapsedTime(0);
    setIsAnalyzing(true);
    setError(null);
    setCurrentSources(sources);

    try {
      console.log('🔍 Starting analysis with sources:', {
        files: sources.files.length,
        urls: sources.urls.length,
        texts: sources.textInputs.length
      });

      // Step 1: Analyze sources and get subjects
      const analysis = await deckApi.analyzeMultipleSources(sources, controller.signal);

      console.log('📊 Analysis result:', analysis);

      if (analysis.error) {
        setError(analysis.error);
        return;
      }

      setAnalysisResult(analysis);

    } catch (err: any) {
      if (err.name === 'AbortError') {
        console.log('🛑 Analysis cancelled by user');
        setError('Operation cancelled');
      } else {
        console.error('❌ Analysis failed:', err);
        setError(err.message || 'Failed to analyze sources');
      }
    } finally {
      setIsAnalyzing(false);
      setAbortController(null);
    }
  };

  const handleProceedWithSubjects = async (selectedSubjects: string[]) => {
    if (!currentSources) return;

    // Cancel any existing operations first
    if (abortController) {
      console.log('🛑 Cancelling existing operation before starting new one');
      abortController.abort();
    }

    // Create abort controller for processing
    const controller = new AbortController();
    setAbortController(controller);

    setIsProcessing(true);
    setError(null);
    setAnalysisResult(null);

    try {
      const title = `MCAT Study Deck - ${new Date().toLocaleDateString()}`;
      const settings = {
        includeImages: true,
        includeVideoLinks: true,
        useHierarchicalTags: true,
        useFillInTheBlank: true,
        subject: 'MCAT',
        difficultyLevel: 'intermediate'
      };

      const response = await deckApi.createFromMultipleSources(
        'multi-source-workspace',
        title,
        currentSources,
        settings,
        selectedSubjects,
        controller.signal
      );

      setResult(response);
      setCurrentSources(null);

    } catch (err: any) {
      if (err.name === 'AbortError') {
        console.log('🛑 Flashcard generation cancelled by user');
        setError('Operation cancelled');
      } else {
        setError(err.message || 'Failed to create flashcards');
      }
    } finally {
      setIsProcessing(false);
      setAbortController(null);
    }
  };

  const handleCancelSubjectSelection = () => {
    setAnalysisResult(null);
    setCurrentSources(null);
  };

  const handleCancelProcessing = () => {
    if (abortController) {
      console.log('🛑 User cancelled operation');
      abortController.abort();
      setAbortController(null);
    }

    // Reset all states
    setIsAnalyzing(false);
    setIsProcessing(false);
    setAnalysisResult(null);
    setCurrentSources(null);
    setError('Operation cancelled by user');
    setStartTime(null);
    setElapsedTime(0);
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
                  <div className="text-2xl font-bold text-blue-600">{Array.isArray(result.sources_processed) ? result.sources_processed.length : Object.keys(result.sources_processed || {}).length}</div>
                  <div className="text-sm text-gray-600">Sources</div>
                </div>
                
                <div className="text-center p-4 bg-purple-50 rounded-lg">
                  <TrendingUp className="w-8 h-8 text-purple-600 mx-auto mb-2" />
                  <div className="text-2xl font-bold text-purple-600">{result.summary?.subjects_covered?.length || 0}</div>
                  <div className="text-sm text-gray-600">Subjects</div>
                </div>
                
                <div className="text-center p-4 bg-orange-50 rounded-lg">
                  <Clock className="w-8 h-8 text-orange-600 mx-auto mb-2" />
                  <div className="text-2xl font-bold text-orange-600">
                    {result.processing_time_minutes
                      ? `${result.processing_time_minutes.toFixed(1)}m`
                      : result.total_processing_time
                        ? `${(result.total_processing_time / 60).toFixed(1)}m`
                        : elapsedTime > 0
                          ? `${(elapsedTime / 60).toFixed(1)}m`
                          : 'N/A'
                    }
                  </div>
                  <div className="text-sm text-gray-600">Generation Time</div>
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
                  {Array.isArray(result.sources_processed)
                    ? result.sources_processed.map((source: any, index: number) => (
                        <div key={index} className="flex items-center justify-between p-3 bg-white rounded border">
                          <div>
                            <p className="font-medium text-sm">{source.name}</p>
                            <p className="text-xs text-gray-600 capitalize">
                              {source.subject} • {source.confidence?.toFixed(1) || 0}% confidence
                            </p>
                          </div>
                          <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                        </div>
                      ))
                    : Object.entries(result.sources_processed || {}).map(([key, value], index) => (
                        <div key={index} className="flex items-center justify-between p-3 bg-white rounded border">
                          <div>
                            <p className="font-medium text-sm">{key}</p>
                            <p className="text-xs text-gray-600 capitalize">
                              Source • Processing complete
                            </p>
                          </div>
                          <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                        </div>
                      ))
                  }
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
      <div className="container mx-auto px-4 py-6">
        {/* Compact Header */}
        <div className="flex justify-between items-center mb-6">
          <button
            onClick={() => router.push('/dashboard')}
            className="flex items-center space-x-2 text-blue-600 hover:text-blue-800"
          >
            <ArrowLeft className="w-4 h-4" />
            <span>📚 PlanGen</span>
          </button>
          <div className="flex gap-3">
            <button
              onClick={() => router.push('/generate')}
              className="bg-blue-100 text-blue-700 border border-blue-300 px-4 py-2 rounded-lg text-sm hover:bg-blue-200"
            >
              📄 Single File
            </button>
          </div>
        </div>

        <div className="text-center mb-6">
          <h1 className="text-2xl font-bold text-gray-900 mb-2">
            🎓 Multi-Source MCAT Generator
          </h1>
          <p className="text-gray-600 text-sm">
            Upload files, add URLs, paste notes - generate organized MCAT flashcards
          </p>
        </div>

        {/* Status Bar */}
        {(isAnalyzing || isProcessing) && (
          <div className="bg-white rounded-lg shadow p-4 mb-6 border-l-4 border-blue-500">
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-3">
                <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-blue-600"></div>
                <div>
                  <div className="text-gray-700 font-medium">
                    {isAnalyzing ? '🔍 Analyzing sources...' : '⚡ Generating flashcards...'}
                  </div>
                  <div className="text-xs text-gray-500">
                    {isAnalyzing ? 'Please wait while we process your files' : 'Creating MCAT flashcards...'}
                  </div>
                </div>
              </div>
              <div className="flex items-center space-x-4 text-sm text-gray-600">
                <div className="flex items-center space-x-1">
                  <Clock className="w-4 h-4" />
                  <span>Elapsed: {formatTime(elapsedTime)}</span>
                </div>
                {currentSources && (
                  <div className="flex items-center space-x-1">
                    <Target className="w-4 h-4" />
                    <span>~{formatTime(getEstimatedTime(currentSources) || 0)} estimated</span>
                  </div>
                )}
                <button
                  onClick={handleCancelProcessing}
                  className="bg-red-500 hover:bg-red-600 text-white px-4 py-2 rounded-lg text-sm font-medium transition-colors flex items-center space-x-2 shadow-md hover:shadow-lg border border-red-600"
                  title="Cancel current operation and stop all processing"
                >
                  <span>🛑</span>
                  <span>Stop Processing</span>
                </button>
              </div>
            </div>
            {/* Progress indicator */}
            <div className="mt-3">
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div
                  className="bg-blue-600 h-2 rounded-full transition-all duration-1000 animate-pulse"
                  style={{
                    width: isAnalyzing ? '25%' : isProcessing ? '75%' : '100%'
                  }}
                ></div>
              </div>
            </div>
          </div>
        )}

        {error && (
          <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg">
            <p className="text-red-800">{error}</p>
          </div>
        )}

        <MultiSourceInput
          onSubmit={handleSubmit}
          isProcessing={isAnalyzing || isProcessing}
        />

        {/* Subject Selection Modal */}
        {analysisResult && !result && !isProcessing && (
          <SubjectSelectionModal
            subjects={analysisResult.subjects || []}
            totalSizeMb={analysisResult.total_size_mb || 0}
            estimatedTotalCards={analysisResult.estimated_total_cards || 0}
            studyOrder={analysisResult.study_order || []}
            onProceed={handleProceedWithSubjects}
            onCancel={handleCancelSubjectSelection}
            isProcessing={isProcessing}
          />
        )}

        {/* Debug Info */}
        {process.env.NODE_ENV === 'development' && (
          <div className="mt-4 p-3 bg-gray-100 rounded text-xs">
            <div>Analysis Result: {analysisResult ? 'Yes' : 'No'}</div>
            <div>Has Subjects: {analysisResult?.subjects?.length || 0}</div>
            <div>Is Analyzing: {isAnalyzing ? 'Yes' : 'No'}</div>
            <div>Is Processing: {isProcessing ? 'Yes' : 'No'}</div>
            <div>Has Result: {result ? 'Yes' : 'No'}</div>
            <div>Modal Should Show: {analysisResult && !result && !isProcessing ? 'Yes' : 'No'}</div>
          </div>
        )}
      </div>
    </div>
  );
}