import { useEffect, useRef } from "react";
import type { Message } from "../types";
import { MessageBubble, TypingIndicator } from "./MessageBubble";
import { WelcomeScreen } from "./WelcomeScreen";

interface Props {
  messages: Message[];
  // isLoading: boolean;
  isWaitingForResponse: boolean;
  onSuggestion: (prompt: string) => void;
  isInitializing: boolean;
}

export function ChatWindow({ messages, isWaitingForResponse, onSuggestion, isInitializing }: Props) {
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!isInitializing) {
      endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
    }
  }, [messages, isWaitingForResponse, isInitializing]);

  return (
    <div className="flex-1 overflow-y-auto">
      {isInitializing ? (
        <div className="flex h-full items-center justify-center text-gray-400">
          Loading conversation...
        </div>
      ) : messages.length === 0 ? (
        <WelcomeScreen onSelect={onSuggestion} />
      ) : (
        <div className="mx-auto flex w-full max-w-3xl flex-col gap-5 px-4 py-6">
          {messages.map((m) => (
            <MessageBubble key={m.id} message={m} />
          ))}
          {isWaitingForResponse && <TypingIndicator />}
          <div ref={endRef} />
        </div>
      )}
    </div>
  );
}
