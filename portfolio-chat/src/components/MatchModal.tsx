import { Check, Loader2, X } from "lucide-react";
import { AnimatePresence, motion } from "motion/react";
import { useEffect, useState } from "react";
import { matchJob } from "../services/chatService";
import type { MatchResult } from "../types";

interface Props {
  open: boolean;
  onClose: () => void;
}

const R = 44;
const C = 2 * Math.PI * R;

const Chip = ({ text, tone }: { text: string; tone: "match" | "gap" }) => (
  <span
    className={`rounded-full px-3 py-1 text-xs ${
      tone === "match" ? "bg-accent/15 text-accent" : "bg-amber-400/15 text-amber-300"
    }`}
  >
    {text}
  </span>
);

export function MatchModal({ open, onClose }: Props) {
  const [jd, setJd] = useState("");
  const [result, setResult] = useState<MatchResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {if (e.key === "Escape") {
      reset();
      onClose();
    }};
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open, onClose]);

  const analyze = async () => {
    if (!jd.trim() || loading) return;
    setLoading(true);
    setError("");
    try {
      setResult(await matchJob(jd.trim()));
    } catch {
      setError("Couldn't analyze this job description. Try again.");
    } finally {
      setLoading(false);
    }
  };

  const reset = () => {
    setResult(null);
    setJd("");
    setError("");
    setLoading(false);
  };

  const score = result ? Math.max(0, Math.min(100, Math.round(result.score))) : 0;
  const met = result?.experience_requirement_met;

  return (
    <AnimatePresence>
      {open && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          onClick={() => {
                reset();
                onClose();
            }}
          className="fixed inset-0 z-50 grid place-items-center bg-black/50 p-4 backdrop-blur-sm"
        >
          <motion.div
            role="dialog"
            aria-modal="true"
            aria-label="Job Match Score"
            initial={{ opacity: 0, scale: 0.96, y: 12 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.96, y: 12 }}
            transition={{ duration: 0.2 }}
            onClick={(e) => e.stopPropagation()}
            className="glass max-h-[90dvh] w-full max-w-lg overflow-y-auto rounded-3xl bg-[#12141c]/80 p-6 shadow-2xl"
          >
            <div className="mb-5 flex items-center justify-between">
              <h2 className="font-display text-2xl text-white">Job Match Score</h2>
              <button
                onClick={() => {
                    reset();
                    onClose();
                }}
                aria-label="Close"
                className="grid size-8 place-items-center rounded-full text-white/60 transition-colors hover:bg-white/10 hover:text-white"
              >
                <X className="size-4" />
              </button>
            </div>

            {!result ? (
              <div className="flex flex-col gap-4">
                <textarea
                  value={jd}
                  onChange={(e) => setJd(e.target.value)}
                  placeholder="Paste the job description here..."
                  className="h-48 w-full resize-none rounded-2xl border border-white/10 bg-white/5 p-4 text-sm text-white outline-none transition-colors placeholder:text-white/35 focus:border-white/20"
                />
                {error && <p className="text-sm text-red-300">{error}</p>}
                <button
                  onClick={analyze}
                  disabled={!jd.trim() || loading}
                  className="flex items-center justify-center gap-2 rounded-full bg-accent py-2.5 text-sm font-medium text-ink transition hover:brightness-110 disabled:cursor-not-allowed disabled:bg-white/10 disabled:text-white/30"
                >
                  {loading && <Loader2 className="size-4 animate-spin" />}
                  {loading ? "Analyzing..." : "Analyze fit"}
                </button>
              </div>
            ) : (
              <div className="flex flex-col gap-6">
                <div className="flex flex-col items-start gap-5 sm:flex-row">
                  
                  <div className="flex shrink-0 flex-col items-center gap-3">
                    <div className="relative size-28">
                        {/* existing <svg> and score <span> go here, unchanged */}
                        <div className="relative size-28 shrink-0">
                            <svg viewBox="0 0 100 100" className="size-full -rotate-90">
                            <circle cx="50" cy="50" r={R} fill="none" strokeWidth="7" className="stroke-white/10" />
                            <motion.circle
                                cx="50"
                                cy="50"
                                r={R}
                                fill="none"
                                strokeWidth="7"
                                strokeLinecap="round"
                                className="stroke-accent"
                                strokeDasharray={C}
                                initial={{ strokeDashoffset: C }}
                                animate={{ strokeDashoffset: C * (1 - score / 100) }}
                                transition={{ duration: 0.9, ease: "easeOut" }}
                            />
                            </svg>
                            <span className="absolute inset-0 grid place-items-center text-2xl font-medium text-white">
                            {score}%
                            </span>
                        </div>
                    </div>

                    {met != null && (
                        <span
                        className={`flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-xs ${
                            met
                            ? "border-emerald-400/30 bg-emerald-400/10 text-emerald-300"
                            : "border-amber-400/30 bg-amber-400/10 text-amber-300"
                        }`}
                        >
                        {met ? <Check className="size-3" strokeWidth={3} /> : <span className="font-bold">!</span>}
                        {met ? "Experience met" : "Experience not met"}
                        </span>
                    )}
                  </div>
                  <p className="p-2 text-center text-sm leading-relaxed text-white/65 sm:text-left">
                    {result.summary}
                  </p>
                </div>

                <div>
                  <p className="mb-2 text-xs text-white/45">Matched</p>
                  <div className="flex flex-wrap gap-2">
                    {result.matched_skills.map((s) => (
                      <Chip key={s} text={s} tone="match" />
                    ))}
                  </div>
                </div>

                {result.missing_skills.length > 0 && (
                  <div>
                    <p className="mb-2 text-xs text-white/45">Gaps</p>
                    <div className="flex flex-wrap gap-2">
                      {result.missing_skills.map((s) => (
                        <Chip key={s} text={s} tone="gap" />
                      ))}
                    </div>
                  </div>
                )}

                <div className="flex gap-3">
                  <button
                    onClick={reset}
                    className="flex-1 rounded-full border border-white/10 py-2.5 text-sm text-white/80 transition-colors hover:bg-white/10"
                  >
                    Analyze another
                  </button>
                  <a
                    href="mailto:your@email.com"
                    className="flex-1 rounded-full bg-accent py-2.5 text-center text-sm font-medium text-ink transition hover:brightness-110"
                  >
                    Contact Tamanna
                  </a>
                </div>
              </div>
            )}
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}