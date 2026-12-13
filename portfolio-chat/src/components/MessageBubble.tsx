import { Sparkles } from "lucide-react";
import { motion } from "motion/react";
import type { Message } from "../types";
import ReactMarkdown from "react-markdown";

export function MessageBubble({ message }: { message: Message }) {
  const isUser = message.role === "user";

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.25 }}
      className={`flex items-start gap-3 ${isUser ? "justify-end" : "justify-start"}`}
    >
      {!isUser && (
        <div className="glass mt-0.5 grid size-8 shrink-0 place-items-center rounded-full">
          <Sparkles className="size-4 text-accent" />
        </div>
      )}
      <div
        className={`max-w-[85%] whitespace-pre-wrap rounded-2xl px-4 py-2.5 text-[15px] leading-relaxed sm:max-w-[75%] ${
          isUser ? "border border-accent/20 bg-accent/10 text-white" : "glass text-white/85"
        }`}
      >
        <ReactMarkdown>{message.content}</ReactMarkdown>
      </div>
    </motion.div>
  );
}

export function TypingIndicator() {
  return (
    <div className="flex items-start gap-3">
      <div className="glass mt-0.5 grid size-8 shrink-0 place-items-center rounded-full">
        <Sparkles className="size-4 text-accent" />
      </div>
      <div className="glass flex items-center gap-1.5 rounded-2xl px-4 py-4" aria-label="Assistant is typing">
        {[0, 1, 2].map((i) => (
          <motion.span
            key={i}
            className="size-1.5 rounded-full bg-white/60"
            animate={{ opacity: [0.25, 1, 0.25] }}
            transition={{ duration: 1.2, repeat: Infinity, delay: i * 0.18 }}
          />
        ))}
      </div>
    </div>
  );
}
