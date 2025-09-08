import { DeckGenerationSettings } from '../types';

interface DeckSettingsProps {
  settings: DeckGenerationSettings;
  onSettingsChange: (settings: DeckGenerationSettings) => void;
}

export default function DeckSettings({ settings, onSettingsChange }: DeckSettingsProps) {
  const updateSetting = <K extends keyof DeckGenerationSettings>(
    key: K,
    value: DeckGenerationSettings[K]
  ) => {
    onSettingsChange({ ...settings, [key]: value });
  };

  return (
    <div className="rounded border p-4 space-y-4 bg-gray-50">
      <h3 className="font-medium text-lg">Deck Generation Settings</h3>
      
      <div className="grid grid-cols-2 gap-4">
        <div className="space-y-3">
          <h4 className="font-medium text-sm text-gray-700">Card Features</h4>
          
          <label className="flex items-center space-x-2">
            <input
              type="checkbox"
              checked={settings.includeImages}
              onChange={(e) => updateSetting('includeImages', e.target.checked)}
              className="h-4 w-4"
            />
            <span className="text-sm">Include graphics/images for each card</span>
          </label>
          
          <label className="flex items-center space-x-2">
            <input
              type="checkbox"
              checked={settings.includeVideoLinks}
              onChange={(e) => updateSetting('includeVideoLinks', e.target.checked)}
              className="h-4 w-4"
            />
            <span className="text-sm">Include Khan Academy/YouTube links</span>
          </label>
          
          <label className="flex items-center space-x-2">
            <input
              type="checkbox"
              checked={settings.useHierarchicalTags}
              onChange={(e) => updateSetting('useHierarchicalTags', e.target.checked)}
              className="h-4 w-4"
            />
            <span className="text-sm">Use hierarchical tags for topics</span>
          </label>
          
          <label className="flex items-center space-x-2">
            <input
              type="checkbox"
              checked={settings.useFillInTheBlank}
              onChange={(e) => updateSetting('useFillInTheBlank', e.target.checked)}
              className="h-4 w-4"
            />
            <span className="text-sm">Format as fill-in-the-blank cards</span>
          </label>
          
          <label className="flex items-center space-x-2">
            <input
              type="checkbox"
              checked={settings.useDarkTheme}
              onChange={(e) => updateSetting('useDarkTheme', e.target.checked)}
              className="h-4 w-4"
            />
            <span className="text-sm">Use dark theme styling</span>
          </label>
        </div>
        
        <div className="space-y-3">
          <h4 className="font-medium text-sm text-gray-700">Content Settings</h4>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Subject Area
            </label>
            <input
              type="text"
              value={settings.subject}
              onChange={(e) => updateSetting('subject', e.target.value)}
              placeholder="e.g., Biology, Chemistry, Physics"
              className="w-full rounded border p-2 text-sm"
            />
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Difficulty Level
            </label>
            <select
              value={settings.difficultyLevel}
              onChange={(e) => updateSetting('difficultyLevel', e.target.value as 'beginner' | 'intermediate' | 'advanced')}
              className="w-full rounded border p-2 text-sm"
            >
              <option value="beginner">Beginner</option>
              <option value="intermediate">Intermediate</option>
              <option value="advanced">Advanced</option>
            </select>
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Target Card Count
            </label>
            <input
              type="number"
              min="10"
              max="100"
              value={settings.cardCount}
              onChange={(e) => updateSetting('cardCount', parseInt(e.target.value) || 20)}
              className="w-full rounded border p-2 text-sm"
            />
          </div>
        </div>
      </div>
      
      <div className="pt-2 border-t">
        <p className="text-xs text-gray-500">
          💡 Tip: Enable hierarchical tags and install the Hierarchical Tags addon in Anki for better topic navigation
        </p>
      </div>
    </div>
  );
}