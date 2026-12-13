import { Briefcase, Code2, Mail, Sparkles } from "lucide-react";
import { motion } from "motion/react";
import type { Suggestion } from "../types";

const ICONS = { code: Code2, briefcase: Briefcase, sparkles: Sparkles, mail: Mail };

const SUGGESTIONS: Suggestion[] = [
  { icon: "code", title: "Tech stack", prompt: "What is Tamanna's tech stack?" },
  { icon: "briefcase", title: "Projects", prompt: "What has Tamanna built?" },
  { icon: "sparkles", title: "AI experience", prompt: "How does Tamanna work with LLMs?" },
  { icon: "mail", title: "Get in touch", prompt: "How can I contact Tamanna?" },
];

interface Props {
  onSelect: (prompt: string) => void;
}

export function SuggestionCards({ onSelect }: Props) {
  return (
    <div className="grid w-full max-w-xl grid-cols-1 gap-3 sm:grid-cols-2">
      {SUGGESTIONS.map(({ icon, title, prompt }) => {
        const Icon = ICONS[icon];
        return (
          <motion.button
            key={title}
            whileTap={{ scale: 0.98 }}
            onClick={() => onSelect(prompt)}
            className="glass group flex items-start gap-3 rounded-2xl p-4 text-left transition-colors hover:border-white/20 hover:bg-white/[0.08]"
          >
            <Icon className="mt-0.5 size-4 shrink-0 text-accent/80 transition-colors group-hover:text-accent" />
            <span>
              <span className="block text-sm font-medium text-white/90">{title}</span>
              <span className="mt-0.5 block text-sm text-white/50">{prompt}</span>
            </span>
          </motion.button>
        );
      })}
    </div>
  );
}
