import { ArrowUp } from "lucide-react";
import { useEffect, useRef, useState, type KeyboardEvent } from "react";

interface Props {
  onSend: (text: string) => void;
  disabled?: boolean;
}

export function ChatInput({ onSend, disabled }: Props) {
  const [value, setValue] = useState("");
  const ref = useRef<HTMLTextAreaElement>(null);
  const canSend = value.trim().length > 0 && !disabled;

  // Auto-grow up to ~6 lines
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = `${Math.min(el.scrollHeight, 160)}px`;
  }, [value]);

  const submit = () => {
    if (!canSend) return;
    onSend(value.trim());
    setValue("");
  };

  const onKeyDown = (e: KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      submit();
    }
  };

//   console.log({
//   value,
//   disabled,
//   canSend
// });

  return (
    <div className="px-4 pb-[max(1rem,env(safe-area-inset-bottom))] pt-2">
      <div className="glass mx-auto flex max-w-3xl items-end gap-2 rounded-3xl p-2 pl-5 transition-colors focus-within:border-white/20">
        <textarea
          ref={ref}
          rows={1}
          value={value}
          onChange={(e) => setValue(e.target.value)}
          onKeyDown={onKeyDown}
          placeholder="Ask me anything about Tamanna..."
          className="max-h-40 flex-1 resize-none bg-transparent py-2.5 text-[15px] text-white outline-none placeholder:text-white/35 focus-visible:outline-none"
        />
        <button
          onClick={submit}
          disabled={!canSend}
          aria-label="Send message"
          className="grid size-10 shrink-0 place-items-center rounded-full bg-accent text-ink transition hover:brightness-110 disabled:cursor-not-allowed disabled:bg-white/10 disabled:text-white/30"
        >
          <ArrowUp className="size-5" />
        </button>
      </div>
    </div>
  );
}
