import { motion } from "motion/react";
import { SuggestionCards } from "./SuggestionCards";

interface Props {
  onSelect: (prompt: string) => void;
}

export function WelcomeScreen({ onSelect }: Props) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.6, ease: "easeOut" }}
      className="flex min-h-full flex-col items-center justify-center gap-10 px-4 py-10 text-center"
    >
      <div className="max-w-md">
        <h1 className="font-display text-4xl leading-tight tracking-tight text-white sm:text-5xl">
          Hi, I'm Tamanna's assistant.
        </h1>
        <p className="mt-4 text-base text-white/55">
          Ask about her work, skills and projects. Start with a question below or write your own.
        </p>
      </div>
      <SuggestionCards onSelect={onSelect} />
    </motion.div>
  );
}
