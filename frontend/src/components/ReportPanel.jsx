// Right-rail summary showing parsed labs and extracted report text.
function ReportPanel({ report, riskLevel }) {
  if (!report) {
    return (
      <div className="rounded-3xl border border-dashed border-white/10 bg-white/5 p-10 text-center text-white/60 space-y-4">
        <div className="text-5xl">📝</div>
        <p className="text-lg leading-relaxed">Upload a PDF, image, or audio clip to parse labs and vitals.</p>
      </div>
    );
  }

  return (
    <div className="flex h-full flex-col gap-6 rounded-3xl border border-white/10 bg-white/5 p-6">
      <div className="space-y-3">
        <p className="text-base uppercase tracking-[0.4em] text-white/60">Report</p>
        <p className="text-2xl font-semibold text-white">{report.filename}</p>
        <p className="text-lg text-white/60">Risk level: {riskLevel}</p>
      </div>

      <div className="flex-1 rounded-2xl border border-white/10 bg-black/30 p-5 text-lg text-white/70 leading-relaxed">
        {report.extractedText}
      </div>

      {report.labs?.length > 0 && (
        <div className="space-y-4">
          <p className="text-base uppercase tracking-[0.4em] text-white/60">Parsed labs</p>
          <div className="space-y-4">
            {report.labs.map((lab) => (
              <div
                key={lab.name}
                className="rounded-2xl border border-white/10 bg-black/40 px-5 py-4 text-base text-white space-y-2"
              >
                <div className="flex items-center justify-between">
                  <span className="font-semibold" style={{ fontSize: '0.95rem' }}>{lab.name}</span>
                  <span className="text-white/70" style={{ fontSize: '0.95rem' }}>{lab.value}</span>
                </div>
                <p className="text-sm text-white/50">Ref: {lab.range}</p>
                <p className="text-sm text-white/60">Flag: {lab.flag}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default ReportPanel;
