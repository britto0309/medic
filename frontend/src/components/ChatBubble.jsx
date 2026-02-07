// Enhanced chat bubble with risk badges, citations, and TTS playback

import { motion } from 'framer-motion';

const riskColors = {
  Green: 'risk-badge-green',
  Amber: 'risk-badge-amber',
  Red: 'risk-badge-red',
};

// Simple markdown to HTML converter for basic formatting
const renderMarkdown = (text) => {
  if (!text) return '';
  
  let html = text
    // Bold: **text** or __text__
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/__(.+?)__/g, '<strong>$1</strong>')
    // Italic: *text* or _text_
    .replace(/\*(.+?)\*/g, '<em>$1</em>')
    .replace(/_(.+?)_/g, '<em>$1</em>')
    // Paragraphs (double line breaks)
    .replace(/\n\n/g, '<p style="margin-top: 1em; margin-bottom: 1em;"></p>')
    // Single line breaks
    .replace(/\n/g, '<br/>');
  
  return html;
};

function ChatBubble({ message, onPlayAudio, onStopAudio, showAudio, speaking }) {
  const isAssistant = message.role === 'assistant';
  const riskBadge = isAssistant && message.riskLevel ? riskColors[message.riskLevel] : null;

  return (
    <motion.div
      layout
      initial={{ opacity: 0, translateY: 20 }}
      animate={{ opacity: 1, translateY: 0 }}
      transition={{ duration: 0.3 }}
      className="mx-auto w-full max-w-4xl"
    >
      <div className={`glass-card space-y-6 p-8 ${
        isAssistant ? '' : 'border-primary/20 bg-primary/5'
      }`}>
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <p className="text-base font-semibold uppercase tracking-wider text-white/60">
              {isAssistant ? '🩺 MedVeritas' : '👤 You'}
            </p>
            {message.timestamp && (
              <span className="text-sm text-white/40">
                {new Date(message.timestamp).toLocaleTimeString()}
              </span>
            )}
          </div>
          {riskBadge && <span className={riskBadge}>{message.riskLevel}</span>}
        </div>

        {message.summary && (
          <p className="text-xl font-bold text-primary leading-relaxed">{message.summary}</p>
        )}

        <div 
          className="chat-message-content prose prose-invert max-w-none text-white/90"
          dangerouslySetInnerHTML={{ __html: renderMarkdown(message.content) }}
        />

        {message.analysis && (
          <div className="overflow-hidden rounded-xl border border-primary/30 bg-gradient-to-br from-primary/10 to-transparent">
            <div className="border-b border-primary/30 bg-primary/20 px-6 py-5">
              <h3 className="text-2xl font-bold text-white">📋 Medical Analysis Report</h3>
            </div>
          
            {message.analysis.conditions && message.analysis.conditions.length > 0 && (
              <div className="border-b border-white/10 p-6 space-y-4">
                <h4 className="text-base font-bold uppercase tracking-wider text-primary">
                  Possible Conditions
                </h4>
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b border-white/10 text-left">
                      <th className="pb-3 pr-4 font-semibold text-white/70" style={{ fontSize: '0.9rem' }}>#</th>
                      <th className="pb-3 pr-4 font-semibold text-white/70" style={{ fontSize: '0.9rem' }}>Condition</th>
                      <th className="pb-3 pr-4 font-semibold text-white/70" style={{ fontSize: '0.9rem' }}>Confidence</th>
                      <th className="pb-3 font-semibold text-white/70" style={{ fontSize: '0.9rem' }}>Details</th>
                    </tr>
                  </thead>
                  <tbody>
                    {message.analysis.conditions.map((cond, idx) => (
                      <tr key={idx} className="border-b border-white/5">
                        <td className="py-4 pr-4 text-white/60" style={{ fontSize: '0.9rem' }}>{idx + 1}</td>
                        <td className="py-4 pr-4 font-medium text-white" style={{ fontSize: '0.95rem' }}>
                          {cond.name}
                          {cond.emergency && (
                            <span className="ml-2 text-sm text-red-400">⚠️ EMERGENCY</span>
                          )}
                        </td>
                        <td className="py-4 pr-4">
                          <span className="rounded-full bg-primary/20 px-3 py-1.5 text-sm text-primary">
                            {cond.confidence}
                          </span>
                        </td>
                        <td className="py-4 text-sm text-white/60" style={{ lineHeight: '1.6' }}>{cond.reasoning}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

            <div className="grid grid-cols-2 gap-6 border-b border-white/10 p-6">
              <div className="space-y-2">
                <p className="text-base font-semibold uppercase tracking-wider text-white/60">
                  Severity Level
                </p>
                <p className={`text-2xl font-bold ${
                  message.analysis.severity === 'CRITICAL' ? 'text-red-400' :
                  message.analysis.severity === 'HIGH' ? 'text-orange-400' :
                  message.analysis.severity === 'MODERATE' ? 'text-yellow-400' :
                  'text-green-400'
                }`}>
                  {message.analysis.severity || 'N/A'}
                </p>
              </div>
              <div className="space-y-2">
                <p className="text-base font-semibold uppercase tracking-wider text-white/60">
                  Urgency Level
                </p>
                <p className={`text-2xl font-bold ${
                  message.analysis.urgency === 'EMERGENCY' ? 'text-red-400' :
                  message.analysis.urgency === 'URGENT' ? 'text-orange-400' :
                  message.analysis.urgency === 'ROUTINE' ? 'text-yellow-400' :
                  'text-green-400'
                }`}>
                  {message.analysis.urgency || 'N/A'}
                </p>
              </div>
            </div>

            {message.analysis.red_flags && message.analysis.red_flags.length > 0 && (
              <div className="border-b border-white/10 bg-red-500/10 p-6 space-y-4">
                <h4 className="text-base font-bold uppercase tracking-wider text-red-400">
                  🚩 Red Flags Detected
                </h4>
                <ul className="space-y-3 text-white/80" style={{ fontSize: '1.0625rem', lineHeight: '1.75' }}>
                {message.analysis.red_flags.map((flag, idx) => (
                  <li key={idx} className="flex items-start gap-2">
                    <span className="text-red-400">•</span>
                    <span>{flag}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

            {message.analysis.recommendations && message.analysis.recommendations.length > 0 && (
              <div className="p-6 space-y-4">
                <h4 className="text-base font-bold uppercase tracking-wider text-primary">
                  📌 Recommendations
                </h4>
                <ol className="space-y-4 text-white/80" style={{ fontSize: '1.0625rem', lineHeight: '1.75' }}>
                {message.analysis.recommendations.map((rec, idx) => (
                  <li key={idx} className="flex items-start gap-2">
                    <span className="font-semibold text-primary">{idx + 1}.</span>
                    <span>{rec}</span>
                  </li>
                ))}
                </ol>
              </div>
            )}
          </div>
        )}

        {message.nextSteps && message.nextSteps.length > 0 && (
          <div className="rounded-xl border border-primary/20 bg-primary/5 p-6 space-y-4">
            <p className="text-base font-bold uppercase tracking-wider text-primary">
              Next Steps
            </p>
            <ul className="space-y-3 text-white/80" style={{ fontSize: '1.0625rem', lineHeight: '1.75' }}>
            {message.nextSteps.map((step, idx) => (
              <li key={idx} className="flex items-start gap-2">
                <span className="text-primary">→</span>
                <span>{step}</span>
              </li>
              ))}
            </ul>
          </div>
        )}

        {message.sources && message.sources.length > 0 && (
          <div className="flex flex-wrap gap-3">
          {message.sources.map((source, idx) => (
            <span
              key={idx}
              className="rounded-full border border-white/10 bg-white/5 px-3.5 py-1.5 text-sm text-white/60"
            >
              📚 {source}
            </span>
            ))}
          </div>
        )}

        {message.confidence && (
          <div className="flex items-center gap-3 text-sm text-white/40">
          <span>Confidence: {message.confidence}</span>
          {message.model_used && (
            <span className="text-teal-400/60">• {message.model_used.toUpperCase()}</span>
          )}
        </div>
      )}

        {showAudio && isAssistant && message.content && (
          <div className="flex gap-3">
          {!speaking ? (
            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={() => onPlayAudio(message.content)}
              className="flex items-center gap-2 rounded-xl border border-primary/30 bg-primary/10 px-5 py-2.5 text-base text-primary transition-all hover:bg-primary/20"
            >
              <span>▶</span>
              <span>Play Audio</span>
            </motion.button>
          ) : (
            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={onStopAudio}
              className="flex items-center gap-2 rounded-xl border border-red-500/30 bg-red-500/10 px-5 py-2.5 text-base text-red-400 transition-all hover:bg-red-500/20"
            >
              <span>⏹</span>
              <span>Stop Audio</span>
            </motion.button>
            )}
          </div>
        )}
      </div>
    </motion.div>
  );
}

export default ChatBubble;
