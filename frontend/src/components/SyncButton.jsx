import { RefreshCw } from "lucide-react";

export default function SyncButton({ onClick, loading }) {
  return (
    <button
      onClick={onClick}
      disabled={loading}
      className="group inline-flex items-center gap-2 rounded-full bg-owl-500/20 px-4 py-2 text-sm font-medium text-owl-500 border border-owl-500/40 hover:bg-owl-500/30 transition disabled:opacity-50"
    >
      <RefreshCw size={16} className={loading ? "animate-spin" : ""} />
      {loading ? "Syncing..." : "Sync Now"}
    </button>
  );
}
