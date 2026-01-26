import { useState, useEffect, useMemo } from 'react';
import './ModelSelectionModal.css';

export default function ModelSelectionModal({
  isOpen,
  onClose,
  onConfirm,
  availableModels,
}) {
  // Start with 2 council members (minimum)
  const [councilSelections, setCouncilSelections] = useState(['', '']);
  const [chairmanModel, setChairmanModel] = useState('');
  const [hideNonProduction, setHideNonProduction] = useState(true);

  // Filter models based on beta/legacy toggle
  const filteredModels = useMemo(() => {
    if (!availableModels) return [];
    if (!hideNonProduction) return availableModels;
    return availableModels.filter((m) => !m.is_beta && !m.is_legacy);
  }, [availableModels, hideNonProduction]);

  // Group models by provider for optgroups
  const modelsByProvider = useMemo(() => {
    const grouped = {
      anthropic: [],
      openai: [],
      google: [],
    };
    filteredModels.forEach((model) => {
      if (grouped[model.provider]) {
        grouped[model.provider].push(model);
      }
    });
    return grouped;
  }, [filteredModels]);

  // Initialize selections when models are loaded
  useEffect(() => {
    if (filteredModels.length > 0) {
      // Select first available models for initial council
      const initialSelections = [];
      const providers = ['anthropic', 'openai', 'google'];

      // Pick one from each provider if available
      for (const provider of providers) {
        const providerModels = filteredModels.filter((m) => m.provider === provider);
        if (providerModels.length > 0 && initialSelections.length < 2) {
          initialSelections.push(providerModels[0].id);
        }
      }

      // If we still don't have 2, fill with any available
      while (initialSelections.length < 2 && filteredModels.length > initialSelections.length) {
        const nextModel = filteredModels.find((m) => !initialSelections.includes(m.id));
        if (nextModel) {
          initialSelections.push(nextModel.id);
        } else {
          break;
        }
      }

      setCouncilSelections(initialSelections);

      // Default chairman to first Anthropic model or first available
      const anthropicModels = filteredModels.filter((m) => m.provider === 'anthropic');
      setChairmanModel(anthropicModels[0]?.id || filteredModels[0]?.id || '');
    }
  }, [filteredModels]);

  if (!isOpen) return null;

  const handleCouncilChange = (index, modelId) => {
    setCouncilSelections((prev) => {
      const newSelections = [...prev];
      newSelections[index] = modelId;
      return newSelections;
    });
  };

  const addCouncilMember = () => {
    if (councilSelections.length < 6) {
      // Find a model not already selected
      const usedIds = new Set(councilSelections);
      const nextModel = filteredModels.find((m) => !usedIds.has(m.id));
      setCouncilSelections((prev) => [...prev, nextModel?.id || '']);
    }
  };

  const removeCouncilMember = (index) => {
    if (councilSelections.length > 2) {
      setCouncilSelections((prev) => prev.filter((_, i) => i !== index));
    }
  };

  const handleConfirm = () => {
    const councilModels = councilSelections.filter(Boolean);
    if (councilModels.length < 2) {
      alert('Please select at least 2 council members');
      return;
    }
    if (!chairmanModel) {
      alert('Please select a chairman model');
      return;
    }

    onConfirm({
      council_models: councilModels,
      chairman_model: chairmanModel,
    });
  };

  const providerLabel = (provider) => {
    const labels = {
      anthropic: 'Anthropic',
      openai: 'OpenAI',
      google: 'Google',
    };
    return labels[provider] || provider;
  };

  const renderModelSelect = (value, onChange, label) => (
    <select value={value} onChange={(e) => onChange(e.target.value)}>
      <option value="">Select a model...</option>
      {['anthropic', 'openai', 'google'].map(
        (provider) =>
          modelsByProvider[provider].length > 0 && (
            <optgroup key={provider} label={providerLabel(provider)}>
              {modelsByProvider[provider].map((model) => (
                <option key={model.id} value={model.id}>
                  {model.name}
                </option>
              ))}
            </optgroup>
          )
      )}
    </select>
  );

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <h2>Select Council Models</h2>

        {/* Filter toggle */}
        <div className="filter-toggle">
          <label>
            <input
              type="checkbox"
              checked={hideNonProduction}
              onChange={(e) => setHideNonProduction(e.target.checked)}
            />
            Hide beta/experimental/legacy models
          </label>
        </div>

        {/* Council member dropdowns */}
        <div className="council-members">
          {councilSelections.map((selection, index) => (
            <div className="council-member" key={index}>
              <label>Council Member {index + 1}</label>
              <div className="council-member-controls">
                {renderModelSelect(selection, (value) =>
                  handleCouncilChange(index, value)
                )}
                {councilSelections.length > 2 && (
                  <button
                    className="remove-btn"
                    onClick={() => removeCouncilMember(index)}
                    title="Remove member"
                  >
                    &times;
                  </button>
                )}
              </div>
            </div>
          ))}

          {councilSelections.length < 6 && (
            <button className="add-member-btn" onClick={addCouncilMember}>
              + Add Council Member
            </button>
          )}
        </div>

        {/* Chairman dropdown */}
        <div className="model-group chairman">
          <label>Chairman (Final Synthesis)</label>
          {renderModelSelect(chairmanModel, setChairmanModel)}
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
