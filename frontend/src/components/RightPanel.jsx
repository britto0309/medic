// Right panel showing uploaded reports and parsed labs

import { motion } from 'framer-motion';
import { useState } from 'react';

function RightPanel({ report, riskLevel, collapsed, onToggleCollapse }) {
  const [isDragging, setIsDragging] = useState(false);
  if (collapsed) {
    return (
      <div className="glass-card flex w-12 flex-col items-center gap-3 p-3">
        <button
          onClick={onToggleCollapse}
          className="rounded-lg p-1.5 text-white/60 hover:bg-white/10 hover:text-white"
          aria-label="Expand panel"
        >
          →
        </button>
      </div>
    );
  }

  const getRiskBadgeClass = (level) => {
    switch (level) {
      case 'Red':
        return 'risk-badge-red';
      case 'Amber':
        return 'risk-badge-amber';
      default:
        return 'risk-badge-green';
    }
  };

  return (
    <aside className="glass-card flex w-[300px] max-w-sm flex-shrink-0 flex-col gap-3 p-4 max-h-[65vh] overflow-y-auto">
      {/* Header */}
      <div className="flex items-center justify-between mb-1">
        <h3 className="text-sm font-semibold text-white">Report Viewer</h3>
        <button
          onClick={onToggleCollapse}
          className="rounded-lg p-1.5 text-white/60 transition-colors hover:bg-white/10 hover:text-white"
          aria-label="Collapse panel"
        >
          →
        </button>
      </div>

      {!report ? (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          onDragOver={(e) => {
            e.preventDefault();
            setIsDragging(true);
          }}
          onDragLeave={() => setIsDragging(false)}
          onDrop={(e) => {
            e.preventDefault();
            setIsDragging(false);
          }}
          className={`drop-zone flex flex-1 flex-col items-center justify-center rounded-lg border-2 border-dashed p-5 text-center ${
            isDragging ? 'drag-over' : 'border-white/10'
          }`}
        >
          <div className="text-3xl mb-3">📄</div>
          <h4 className="text-sm font-semibold text-white mb-2">Upload Document</h4>
          <p className="text-helper max-w-[240px] mb-3 leading-snug">
            Extract labs, vitals, and clinical data automatically
          </p>
          <div className="flex flex-wrap justify-center gap-1.5 text-micro">
            <span className="rounded-full bg-white/5 px-2.5 py-1 border border-white/10">PDF</span>
            <span className="rounded-full bg-white/5 px-2.5 py-1 border border-white/10">JPG</span>
            <span className="rounded-full bg-white/5 px-2.5 py-1 border border-white/10">PNG</span>
            <span className="rounded-full bg-white/5 px-2.5 py-1 border border-white/10">MP3</span>
          </div>
          <p className="text-micro mt-3 text-white/40">Drag & drop or upload</p>
        </motion.div>
      ) : (
        <motion.div
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          className="flex flex-1 flex-col gap-3 overflow-y-auto"
        >
          {/* Report Header */}
          <div className="glass-card rounded-lg p-3 space-y-2">
            <div className="flex items-start justify-between">
              <div className="flex-1 min-w-0">
                <p className="text-micro uppercase tracking-wider text-white/50">Document</p>
                <p className="mt-1 text-sm font-semibold text-white truncate">{report.filename}</p>
                <p className="text-helper text-white/50 truncate">
                  {new Date(report.uploadedAt).toLocaleString()}
                </p>
              </div>
              <span className={getRiskBadgeClass(riskLevel)}>{riskLevel}</span>
            </div>
          </div>

          {/* Extracted Text Preview */}
          <div className="glass-card flex-1 overflow-y-auto rounded-lg p-3 space-y-2">
            <p className="mb-2 text-sm font-semibold text-white/60">
              Extracted Text
            </p>
            <div className="whitespace-pre-wrap rounded-lg bg-black/30 p-3 text-helper text-white/80" style={{ lineHeight: '1.6', maxHeight: '200px', overflow: 'auto' }}>
              {report.extractedText}
            </div>
          </div>

          {/* Parsed Labs */}
          {report.labs && report.labs.length > 0 && (
            <div className="glass-card rounded-lg p-3 space-y-2">
              <p className="mb-2 text-sm font-semibold text-white/60">
                Parsed Labs
              </p>
              <div className="space-y-2">
                {report.labs.map((lab, idx) => (
                  <div
                    key={idx}
                    className="rounded-lg border border-white/10 bg-black/20 p-3 text-sm space-y-1.5"
                  >
                    <div className="flex items-center justify-between">
                      <span className="font-semibold text-white text-xs">{lab.name}</span>
                      <span className="text-white/70 text-xs">{lab.value}</span>
                    </div>
                    <p className="text-xs text-white/50">Ref: {lab.range}</p>
                    <p
                      className={`text-xs font-semibold ${
                        lab.flag === 'High' || lab.flag === 'Low'
                          ? 'text-danger'
                          : lab.flag === 'Borderline'
                          ? 'text-warning'
                          : 'text-success'
                      }`}
                    >
                      {lab.flag}
                    </p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Risk Assessment */}
          {report.riskAssessment && (
            <div className="glass-card rounded-lg p-3 space-y-2">
              <p className="mb-2 text-sm font-semibold text-white/60">
                Risk Assessment
              </p>
              <p className="mb-3 text-helper text-white/80 leading-snug">{report.riskAssessment.reason}</p>
              {report.riskAssessment.recommendations && (
                <div>
                  <p className="mb-2 text-xs font-semibold text-white/70">Recommendations:</p>
                  <ul className="space-y-1.5 text-helper text-white/70 leading-snug">
                    {report.riskAssessment.recommendations.map((rec, idx) => (
                      <li key={idx} className="flex items-start gap-1.5">
                        <span className="text-primary text-xs">•</span>
                        <span className="text-xs">{rec}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}

          {/* Quick Actions */}
          <div className="flex gap-2">
            <button className="btn-secondary flex-1 text-xs py-2">Export</button>
            <button className="btn-secondary flex-1 text-xs py-2">Share</button>
          </div>
        </motion.div>
      )}
    </aside>
  );
}

export default RightPanel;
