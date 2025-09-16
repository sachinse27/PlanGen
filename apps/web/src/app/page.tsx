
import Link from "next/link";

export default function Page(){
  return (
    <main className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="mx-auto max-w-6xl px-8 py-16">
        {/* Hero Section */}
        <div className="text-center mb-16">
          <div className="text-6xl mb-6">🧠📚</div>
          <h1 className="text-5xl font-bold text-gray-900 mb-6">
            MCAT PlanGen
          </h1>
          <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto leading-relaxed">
            Transform your study materials into high-quality Anki flashcards in minutes.
            AI-powered card generation for MCAT prep, textbooks, notes, and more.
          </p>

          {/* Quick Stats */}
          <div className="flex justify-center gap-8 mb-12 text-sm text-gray-600">
            <div className="flex items-center gap-2">
              <div className="w-2 h-2 bg-green-500 rounded-full"></div>
              <span>AI-Powered Generation</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-2 h-2 bg-blue-500 rounded-full"></div>
              <span>Multiple File Formats</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-2 h-2 bg-purple-500 rounded-full"></div>
              <span>Real-time Progress</span>
            </div>
          </div>
        </div>

        {/* Generation Options */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-8 mb-16">
          {/* Single File Generation */}
          <div className="bg-white rounded-xl p-8 shadow-lg hover:shadow-xl transition-all duration-300 hover:scale-105">
            <div className="text-4xl mb-4 text-center">📄</div>
            <h2 className="text-2xl font-bold text-gray-900 mb-4 text-center">Single File Upload</h2>
            <p className="text-gray-600 mb-6 text-center">
              Upload one PDF, DOCX, or text file and generate focused flashcards.
              Perfect for textbook chapters, lecture notes, or study guides.
            </p>
            <div className="space-y-3 mb-6">
              <div className="flex items-center text-sm text-gray-600">
                <span className="text-green-500 mr-2">✓</span>
                PDF, DOCX, TXT, Markdown support
              </div>
              <div className="flex items-center text-sm text-gray-600">
                <span className="text-green-500 mr-2">✓</span>
                Image extraction and processing
              </div>
              <div className="flex items-center text-sm text-gray-600">
                <span className="text-green-500 mr-2">✓</span>
                5-30 cards per file
              </div>
            </div>
            <Link
              href="/generate"
              className="w-full bg-gradient-to-r from-blue-600 to-blue-800 text-white px-6 py-4 rounded-lg font-semibold hover:shadow-lg transition-all duration-300 flex items-center justify-center gap-2"
            >
              🚀 Start Single File Generation
            </Link>
          </div>

          {/* Multi-Source Generation */}
          <div className="bg-white rounded-xl p-8 shadow-lg hover:shadow-xl transition-all duration-300 hover:scale-105">
            <div className="text-4xl mb-4 text-center">🔗</div>
            <h2 className="text-2xl font-bold text-gray-900 mb-4 text-center">Multi-Source MCAT</h2>
            <p className="text-gray-600 mb-6 text-center">
              Combine multiple files, URLs, and text inputs for comprehensive MCAT flashcards.
              AI verifies MCAT relevance and organizes by subject.
            </p>
            <div className="space-y-3 mb-6">
              <div className="flex items-center text-sm text-gray-600">
                <span className="text-green-500 mr-2">✓</span>
                Multiple files + URLs + text input
              </div>
              <div className="flex items-center text-sm text-gray-600">
                <span className="text-green-500 mr-2">✓</span>
                MCAT relevance verification
              </div>
              <div className="flex items-center text-sm text-gray-600">
                <span className="text-green-500 mr-2">✓</span>
                Subject-based organization
              </div>
            </div>
            <Link
              href="/multi-source"
              className="w-full bg-gradient-to-r from-purple-600 to-purple-800 text-white px-6 py-4 rounded-lg font-semibold hover:shadow-lg transition-all duration-300 flex items-center justify-center gap-2"
            >
              🎯 Start MCAT Multi-Source
            </Link>
          </div>
        </div>

        {/* Quick Actions */}
        <div className="text-center">
          <h3 className="text-xl font-semibold text-gray-800 mb-6">Or manage your existing decks</h3>
          <div className="flex gap-4 justify-center">
            <Link
              href="/dashboard"
              className="inline-flex items-center gap-3 bg-gray-800 text-white px-8 py-4 rounded-lg font-semibold hover:bg-gray-700 transition-all duration-300"
            >
              📚 View My Decks & Dashboard
            </Link>
            <Link
              href="http://127.0.0.1:8000/test/streaming"
              target="_blank"
              className="inline-flex items-center gap-3 bg-green-600 text-white px-8 py-4 rounded-lg font-semibold hover:bg-green-700 transition-all duration-300"
            >
              🧪 Test Streaming API
            </Link>
          </div>
        </div>

        {/* Features Section */}
        <div className="mt-20 text-center">
          <h3 className="text-2xl font-bold text-gray-900 mb-12">Why PlanGen?</h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div className="p-6">
              <div className="text-3xl mb-4">⚡</div>
              <h4 className="text-lg font-semibold mb-2">Lightning Fast</h4>
              <p className="text-gray-600 text-sm">Generate flashcards in minutes, not hours. AI-powered processing with real-time progress updates.</p>
            </div>
            <div className="p-6">
              <div className="text-3xl mb-4">🎯</div>
              <h4 className="text-lg font-semibold mb-2">MCAT Optimized</h4>
              <p className="text-gray-600 text-sm">Specialized algorithms for MCAT content with subject detection and relevance verification.</p>
            </div>
            <div className="p-6">
              <div className="text-3xl mb-4">📱</div>
              <h4 className="text-lg font-semibold mb-2">Anki Ready</h4>
              <p className="text-gray-600 text-sm">Export directly to Anki format (.apkg) with proper formatting and media support.</p>
            </div>
          </div>
        </div>
      </div>
    </main>
  );
}
