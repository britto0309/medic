// Enhanced composer with text input, voice, upload, and quick prompts

import { motion } from 'framer-motion';
import { useEffect, useRef, useState } from 'react';
import { quickPrompts, tonePresets } from '../data/dummyData.js';

function Composer({
  onSend,
  onUpload,
  onMedicalImaging,
  onMicToggle,
  isListening,
  isThinking,
  transcript,
  interimTranscript,
  onClearTranscript,
  sttSupported,
}) {
  const [input, setInput] = useState('');
  const [showPresets, setShowPresets] = useState(false);
  const [selectedTone, setSelectedTone] = useState('detailed');
  const fileInputRef = useRef(null);
  const imagingInputRef = useRef(null);
  const textareaRef = useRef(null);

  // Update input with transcript
  useEffect(() => {
    if (transcript) {
      setInput((prev) => {
        const combined = prev ? `${prev} ${transcript}` : transcript;
        return combined.trim();
      });
      onClearTranscript();
    }
  }, [transcript, onClearTranscript]);

  // Auto-resize textarea with proper bounds
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = '48px'; // Reset to min height
      const scrollHeight = textareaRef.current.scrollHeight;
      const newHeight = Math.min(Math.max(scrollHeight, 48), 120);
      textareaRef.current.style.height = `${newHeight}px`;
    }
  }, [input]);

  const handleSubmit = (e) => {
    e?.preventDefault();
    const trimmedInput = input.trim();
    if (!trimmedInput || isThinking) return;

    onSend(trimmedInput);
    setInput('');
    if (textareaRef.current) {
      textareaRef.current.style.height = '48px';
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  const handleQuickPrompt = (promptText) => {
    setInput(promptText);
    setShowPresets(false);
  };

  return (
    <div className="space-y-3">
      {/* Quick Prompts */}
      {showPresets && (
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          className="flex flex-wrap gap-2"
        >
          {quickPrompts.map((prompt) => (
            <button
              key={prompt.id}
              onClick={() => handleQuickPrompt(prompt.text)}
              className="glass-card-hover flex items-center gap-2 rounded-xl px-4 py-2.5 text-base text-white/80"
            >
              <span>{prompt.icon}</span>
              <span>{prompt.text}</span>
            </button>
          ))}
        </motion.div>
      )}

      {/* Tone Presets */}
      <div className="flex items-center gap-3 px-2">
        <span className="text-helper">Tone:</span>
        <div className="flex gap-2">
          {tonePresets.map((preset) => (
            <button
              key={preset.id}
              onClick={() => setSelectedTone(preset.id)}
              className={`rounded-lg px-3 py-1.5 text-xs transition-all ${
                selectedTone === preset.id
                  ? 'bg-primary/20 text-primary border border-primary/40'
                  : 'bg-white/5 text-white/60 hover:bg-white/10 border border-transparent'
              }`}
              title={preset.desc}
            >
              {preset.label}
            </button>
          ))}
        </div>
      </div>

      {/* Main Input Area */}
      <form onSubmit={handleSubmit} className="glass-card mx-auto w-full max-w-4xl p-4">
        <div className="flex items-center gap-2.5">
          {/* Upload Button */}
          <motion.button
            type="button"
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => fileInputRef.current?.click()}
            className="btn-secondary shrink-0 h-10 px-3"
            aria-label="Upload file"
            title="Upload medical reports (PDF, images)"
          >
            📎
          </motion.button>
          <input
            ref={fileInputRef}
            type="file"
            accept=".pdf,.png,.jpg,.jpeg,.mp3,.wav"
            className="hidden"
            onChange={(e) => {
              onUpload(e.target.files);
              e.target.value = '';
            }}
          />

          {/* Medical Imaging Button (X-ray/CT scan) */}
          <motion.button
            type="button"
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => imagingInputRef.current?.click()}
            className="btn-secondary shrink-0 h-10 px-3"
            aria-label="Analyze medical imaging"
            title="Analyze X-rays or CT scans"
          >
            🩻
          </motion.button>
          <input
            ref={imagingInputRef}
            type="file"
            accept="image/jpeg,image/png,image/jpg"
            className="hidden"
            onChange={(e) => {
              onMedicalImaging?.(e.target.files);
              e.target.value = '';
            }}
          />

          {/* Microphone Button */}
          <motion.button
            type="button"
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={onMicToggle}
            className={`btn-secondary shrink-0 h-10 px-3 transition-all ${
              isListening
                ? 'animate-pulseGlow border-primary bg-primary/20 text-primary'
                : ''
            }`}
            disabled={!sttSupported}
            aria-label={isListening ? 'Stop listening' : 'Start voice input'}
          >
            {isListening ? '●' : '🎙️'}
          </motion.button>

          {/* Text Input */}
          <div className="relative flex-1">
            <textarea
              ref={textareaRef}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Describe symptoms, upload labs, or ask for study tips..."
              className="input-textarea w-full"
              rows={1}
            />
            {interimTranscript && (
              <div className="absolute bottom-full left-0 mb-1 rounded-lg bg-primary/10 px-3 py-1.5 text-xs text-primary">
                {interimTranscript}
              </div>
            )}
          </div>

          {/* Quick Prompts Toggle */}
          <motion.button
            type="button"
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => setShowPresets(!showPresets)}
            className={`btn-secondary shrink-0 h-10 px-3 ${showPresets ? 'bg-primary/20 text-primary' : ''}`}
            aria-label="Toggle quick prompts"
          >
            ⚡
          </motion.button>

          {/* Send Button */}
          <motion.button
            type="submit"
            whileHover={input.trim() && !isThinking ? { scale: 1.02 } : {}}
            whileTap={input.trim() && !isThinking ? { scale: 0.98 } : {}}
            disabled={!input.trim() || isThinking}
            className="btn-primary shrink-0 h-10 px-5"
            aria-label="Send message"
          >
            {isThinking ? (
              <span className="flex items-center gap-2">
                <span className="inline-block h-1.5 w-1.5 animate-pulse rounded-full bg-current"></span>
                <span className="text-sm">Thinking</span>
              </span>
            ) : (
              <span className="text-lg">➤</span>
            )}
          </motion.button>
        </div>
      </form>
    </div>
  );
}

export default Composer;
