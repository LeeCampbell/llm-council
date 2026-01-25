import { useState, useEffect } from 'react';
import './ModelSelectionModal.css';

export default function ModelSelectionModal({
  isOpen,
  onClose,
  onConfirm,
  availableModels,
}) {
  // Default to first model in each provider
  const [selectedModels, setSelectedModels] = useState({
    anthropic: '',
    openai: '',
    google: '',
  });
  const [chairmanModel, setChairmanModel] = useState('');

  // Initialize selections when models are loaded
  useEffect(() => {
    if (availableModels) {
      const initial = {
        anthropic: availableModels.anthropic?.[0]?.id || '',
        openai: availableModels.openai?.[0]?.id || '',
        google: availableModels.google?.[0]?.id || '',
      };
      setSelectedModels(initial);
      // Default chairman to first Anthropic model
      setChairmanModel(initial.anthropic);
    }
  }, [availableModels]);

  if (!isOpen) return null;

  const handleProviderChange = (provider, modelId) => {
    setSelectedModels((prev) => ({
      ...prev,
      [provider]: modelId,
    }));
    // If changing Anthropic and chairman was the old Anthropic model, update it
    if (provider === 'anthropic' && chairmanModel === selectedModels.anthropic) {
      setChairmanModel(modelId);
    }
  };

  const handleConfirm = () => {
    const councilModels = [
      selectedModels.anthropic,
      selectedModels.openai,
      selectedModels.google,
    ].filter(Boolean);

    onConfirm({
      council_models: councilModels,
      chairman_model: chairmanModel,
    });
  };

  // Build all models list for chairman dropdown
  const allModels = availableModels
    ? [
        ...availableModels.anthropic.map((m) => ({ ...m, provider: 'Anthropic' })),
        ...availableModels.openai.map((m) => ({ ...m, provider: 'OpenAI' })),
        ...availableModels.google.map((m) => ({ ...m, provider: 'Google' })),
      ]
    : [];

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <h2>Select Models for Council</h2>

        <div className="model-selectors">
          <div className="model-group">
            <label>Anthropic</label>
            <select
              value={selectedModels.anthropic}
              onChange={(e) => handleProviderChange('anthropic', e.target.value)}
            >
              {availableModels?.anthropic?.map((model) => (
                <option key={model.id} value={model.id}>
                  {model.name}
                </option>
              ))}
            </select>
          </div>

          <div className="model-group">
            <label>OpenAI</label>
            <select
              value={selectedModels.openai}
              onChange={(e) => handleProviderChange('openai', e.target.value)}
            >
              {availableModels?.openai?.map((model) => (
                <option key={model.id} value={model.id}>
                  {model.name}
                </option>
              ))}
            </select>
          </div>

          <div className="model-group">
            <label>Google</label>
            <select
              value={selectedModels.google}
              onChange={(e) => handleProviderChange('google', e.target.value)}
            >
              {availableModels?.google?.map((model) => (
                <option key={model.id} value={model.id}>
                  {model.name}
                </option>
              ))}
            </select>
          </div>

          <div className="model-group chairman">
            <label>Chairman (Final Synthesis)</label>
            <select
              value={chairmanModel}
              onChange={(e) => setChairmanModel(e.target.value)}
            >
              {allModels.map((model) => (
                <option key={model.id} value={model.id}>
                  {model.name} ({model.provider})
                </option>
              ))}
            </select>
          </div>
        </div>

        <div className="modal-actions">
          <button className="cancel-btn" onClick={onClose}>
            Cancel
          </button>
          <button className="confirm-btn" onClick={handleConfirm}>
            Create Conversation
          </button>
        </div>
      </div>
    </div>
  );
}
