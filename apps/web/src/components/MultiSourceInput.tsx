import React, { useState } from 'react';
import { Upload, Link, FileText, Plus, X, CheckCircle, AlertCircle } from 'lucide-react';

interface MultiSourceInputProps {
  onSubmit: (sources: {
    files: File[];
    urls: string[];
    textInputs: { title: string; content: string }[];
  }) => void;
  isProcessing?: boolean;
}

export default function MultiSourceInput({ onSubmit, isProcessing }: MultiSourceInputProps) {
  const [files, setFiles] = useState<File[]>([]);
  const [urls, setUrls] = useState<string[]>(['']);
  const [textInputs, setTextInputs] = useState<{ title: string; content: string }[]>([
    { title: '', content: '' }
  ]);
  const [activeTab, setActiveTab] = useState<'files' | 'urls' | 'text'>('files');
  const [verificationResults, setVerificationResults] = useState<Map<string, any>>(new Map());

  // MCAT subjects for quick reference
  const mcatSubjects = [
    'Biology', 'Chemistry', 'Physics', 'Psychology', 'Sociology', 'Biochemistry'
  ];

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      const newFiles = Array.from(e.target.files);
      setFiles([...files, ...newFiles]);
      
      // Auto-verify MCAT relevance for file names
      newFiles.forEach(file => {
        const isRelevant = mcatSubjects.some(subject => 
          file.name.toLowerCase().includes(subject.toLowerCase()) || 
          file.name.toLowerCase().includes('mcat')
        );
        setVerificationResults(prev => new Map(prev).set(
          file.name, 
          { is_relevant: isRelevant, confidence: isRelevant ? 80 : 20 }
        ));
      });
    }
  };

  const removeFile = (index: number) => {
    const newFiles = files.filter((_, i) => i !== index);
    setFiles(newFiles);
  };

  const addUrl = () => {
    setUrls([...urls, '']);
  };

  const updateUrl = (index: number, value: string) => {
    const newUrls = [...urls];
    newUrls[index] = value;
    setUrls(newUrls);
  };

  const removeUrl = (index: number) => {
    const newUrls = urls.filter((_, i) => i !== index);
    setUrls(newUrls);
  };

  const addTextInput = () => {
    setTextInputs([...textInputs, { title: '', content: '' }]);
  };

  const updateTextInput = (index: number, field: 'title' | 'content', value: string) => {
    const newInputs = [...textInputs];
    newInputs[index][field] = value;
    setTextInputs(newInputs);
  };

  const removeTextInput = (index: number) => {
    const newInputs = textInputs.filter((_, i) => i !== index);
    setTextInputs(newInputs);
  };

  const verifyMCATRelevance = async (content: string, sourceName: string) => {
    try {
      const formData = new FormData();
      formData.append('content', content);
      formData.append('source_name', sourceName);

      const response = await fetch('http://localhost:8080/api/upload/verify-mcat-relevance', {
        method: 'POST',
        body: formData
      });

      const result = await response.json();
      setVerificationResults(prev => new Map(prev).set(sourceName, result));
      return result;
    } catch (error) {
      console.error('Verification failed:', error);
      return null;
    }
  };

  const handleSubmit = () => {
    // Filter out empty URLs and text inputs
    const validUrls = urls.filter(url => url.trim() !== '');
    const validTextInputs = textInputs.filter(input => 
      input.title.trim() !== '' || input.content.trim() !== ''
    );

    if (files.length === 0 && validUrls.length === 0 && validTextInputs.length === 0) {
      alert('Please add at least one source (file, URL, or text input)');
      return;
    }

    onSubmit({
      files,
      urls: validUrls,
      textInputs: validTextInputs
    });
  };

  const getTotalSources = () => {
    const validUrls = urls.filter(url => url.trim() !== '');
    const validTextInputs = textInputs.filter(input => 
      input.title.trim() !== '' || input.content.trim() !== ''
    );
    return files.length + validUrls.length + validTextInputs.length;
  };

  return (
    <div className="bg-white rounded-lg shadow-lg p-6">
      <div className="mb-6">
        <h2 className="text-2xl font-bold text-gray-900 mb-2">
          Multi-Source MCAT Flashcard Generation
        </h2>
        <p className="text-gray-600">
          Add multiple sources to create comprehensive MCAT flashcards. All sources will be verified for MCAT relevance.
        </p>
        <div className="mt-2 flex flex-wrap gap-2">
          {mcatSubjects.map(subject => (
            <span key={subject} className="px-2 py-1 bg-blue-100 text-blue-700 text-xs rounded-full">
              {subject}
            </span>
          ))}
        </div>
      </div>

      {/* Tab Navigation */}
      <div className="flex space-x-1 mb-6 border-b">
        <button
          onClick={() => setActiveTab('files')}
          className={`px-4 py-2 font-medium transition-colors ${
            activeTab === 'files'
              ? 'text-blue-600 border-b-2 border-blue-600'
              : 'text-gray-500 hover:text-gray-700'
          }`}
        >
          <Upload className="inline-block w-4 h-4 mr-2" />
          Files ({files.length})
        </button>
        <button
          onClick={() => setActiveTab('urls')}
          className={`px-4 py-2 font-medium transition-colors ${
            activeTab === 'urls'
              ? 'text-blue-600 border-b-2 border-blue-600'
              : 'text-gray-500 hover:text-gray-700'
          }`}
        >
          <Link className="inline-block w-4 h-4 mr-2" />
          URLs ({urls.filter(u => u.trim()).length})
        </button>
        <button
          onClick={() => setActiveTab('text')}
          className={`px-4 py-2 font-medium transition-colors ${
            activeTab === 'text'
              ? 'text-blue-600 border-b-2 border-blue-600'
              : 'text-gray-500 hover:text-gray-700'
          }`}
        >
          <FileText className="inline-block w-4 h-4 mr-2" />
          Text ({textInputs.filter(t => t.content.trim()).length})
        </button>
      </div>

      {/* Tab Content */}
      <div className="min-h-[300px] mb-6">
        {/* Files Tab */}
        {activeTab === 'files' && (
          <div>
            <div className="mb-4">
              <label className="block w-full">
                <div className="border-2 border-dashed border-gray-300 rounded-lg p-6 text-center hover:border-blue-400 transition-colors cursor-pointer">
                  <Upload className="mx-auto h-12 w-12 text-gray-400" />
                  <p className="mt-2 text-sm text-gray-600">
                    Click to upload PDF or text files
                  </p>
                  <p className="text-xs text-gray-500 mt-1">
                    Supports: PDF, TXT, MD
                  </p>
                  <input
                    type="file"
                    multiple
                    accept=".pdf,.txt,.md"
                    onChange={handleFileChange}
                    className="hidden"
                  />
                </div>
              </label>
            </div>

            {files.length > 0 && (
              <div className="space-y-2">
                {files.map((file, index) => {
                  const verification = verificationResults.get(file.name);
                  return (
                    <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                      <div className="flex items-center space-x-3">
                        <FileText className="w-5 h-5 text-gray-400" />
                        <div>
                          <p className="text-sm font-medium text-gray-900">{file.name}</p>
                          <p className="text-xs text-gray-500">
                            {(file.size / 1024).toFixed(2)} KB
                          </p>
                        </div>
                        {verification && (
                          <div className="flex items-center space-x-1">
                            {verification.is_relevant ? (
                              <CheckCircle className="w-4 h-4 text-green-500" />
                            ) : (
                              <AlertCircle className="w-4 h-4 text-yellow-500" />
                            )}
                            <span className="text-xs text-gray-600">
                              {verification.confidence}% confident
                            </span>
                          </div>
                        )}
                      </div>
                      <button
                        onClick={() => removeFile(index)}
                        className="text-red-500 hover:text-red-700"
                      >
                        <X className="w-5 h-5" />
                      </button>
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        )}

        {/* URLs Tab */}
        {activeTab === 'urls' && (
          <div>
            <p className="text-sm text-gray-600 mb-4">
              Add URLs to Khan Academy, research papers, or other MCAT resources
            </p>
            <div className="space-y-3">
              {urls.map((url, index) => (
                <div key={index} className="flex items-center space-x-2">
                  <input
                    type="url"
                    value={url}
                    onChange={(e) => updateUrl(index, e.target.value)}
                    placeholder="https://example.com/mcat-resource"
                    className="flex-1 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                  {urls.length > 1 && (
                    <button
                      onClick={() => removeUrl(index)}
                      className="text-red-500 hover:text-red-700"
                    >
                      <X className="w-5 h-5" />
                    </button>
                  )}
                </div>
              ))}
              <button
                onClick={addUrl}
                className="flex items-center space-x-2 text-blue-600 hover:text-blue-700"
              >
                <Plus className="w-4 h-4" />
                <span>Add another URL</span>
              </button>
            </div>
          </div>
        )}

        {/* Text Tab */}
        {activeTab === 'text' && (
          <div>
            <p className="text-sm text-gray-600 mb-4">
              Paste your MCAT study notes or materials directly
            </p>
            <div className="space-y-4">
              {textInputs.map((input, index) => (
                <div key={index} className="border border-gray-200 rounded-lg p-4">
                  <div className="flex justify-between items-start mb-2">
                    <input
                      type="text"
                      value={input.title}
                      onChange={(e) => updateTextInput(index, 'title', e.target.value)}
                      placeholder="Title (e.g., Biology Chapter 5)"
                      className="flex-1 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    />
                    {textInputs.length > 1 && (
                      <button
                        onClick={() => removeTextInput(index)}
                        className="ml-2 text-red-500 hover:text-red-700"
                      >
                        <X className="w-5 h-5" />
                      </button>
                    )}
                  </div>
                  <textarea
                    value={input.content}
                    onChange={(e) => updateTextInput(index, 'content', e.target.value)}
                    onBlur={() => {
                      if (input.content.trim()) {
                        verifyMCATRelevance(input.content, input.title || `Text Input ${index + 1}`);
                      }
                    }}
                    placeholder="Paste your MCAT study notes here..."
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 h-32"
                  />
                  {verificationResults.has(input.title || `Text Input ${index + 1}`) && (
                    <div className="mt-2 flex items-center space-x-2">
                      {verificationResults.get(input.title || `Text Input ${index + 1}`).is_relevant ? (
                        <CheckCircle className="w-4 h-4 text-green-500" />
                      ) : (
                        <AlertCircle className="w-4 h-4 text-yellow-500" />
                      )}
                      <span className="text-xs text-gray-600">
                        {verificationResults.get(input.title || `Text Input ${index + 1}`).detected_subject} detected
                      </span>
                    </div>
                  )}
                </div>
              ))}
              <button
                onClick={addTextInput}
                className="flex items-center space-x-2 text-blue-600 hover:text-blue-700"
              >
                <Plus className="w-4 h-4" />
                <span>Add another text input</span>
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Summary and Submit */}
      <div className="border-t pt-4">
        <div className="flex justify-between items-center mb-4">
          <div>
            <p className="text-sm text-gray-600">
              Total sources: <span className="font-semibold">{getTotalSources()}</span>
            </p>
            {getTotalSources() > 0 && (
              <p className="text-xs text-gray-500 mt-1">
                All sources will be verified for MCAT relevance and organized by subject
              </p>
            )}
          </div>
          <button
            onClick={handleSubmit}
            disabled={isProcessing || getTotalSources() === 0}
            className={`px-6 py-2 rounded-lg font-medium transition-colors ${
              isProcessing || getTotalSources() === 0
                ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
                : 'bg-blue-600 text-white hover:bg-blue-700'
            }`}
          >
            {isProcessing ? 'Processing...' : `Generate Flashcards (${getTotalSources()} sources)`}
          </button>
        </div>
      </div>
    </div>
  );
}