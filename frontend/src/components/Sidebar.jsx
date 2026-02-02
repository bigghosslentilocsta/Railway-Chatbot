import { FileText } from "lucide-react";

export default function Sidebar({ files }) {
  return (
    <aside className="glass w-full md:w-72 p-4 rounded-2xl h-full">
      <div className="flex items-center gap-2 mb-4">
        <FileText className="text-owl-500" size={20} />
        <h2 className="text-lg font-semibold">Synced Files</h2>
      </div>
      <div className="space-y-3 max-h-[70vh] overflow-auto pr-1">
        {files.length === 0 && (
          <div className="text-sm text-white/60">No files synced yet.</div>
        )}
        {files.map((file, idx) => (
          <div
            key={`${file.pdf_url}-${idx}`}
            className="rounded-xl border border-white/10 bg-white/5 p-3"
          >
            <div className="text-sm font-medium text-white/90">
              {file.subject || "Untitled"}
            </div>
            <div className="text-xs text-white/60">
              {file.date || "Unknown date"}
            </div>
            <a
              href={file.pdf_url}
              target="_blank"
              rel="noreferrer"
              className="text-xs text-owl-500 hover:text-owl-600"
            >
              {file.file_case_number || "Open PDF"}
            </a>
          </div>
        ))}
      </div>
    </aside>
  );
}
