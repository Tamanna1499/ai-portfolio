import { useState, useEffect } from "react";
import { ChatInput } from "./components/ChatInput";
import { ChatWindow } from "./components/ChatWindow";
import { sendMessage, getVisitorId, getOrCreateConversation, createConversation, getMessages, getConversations } from "./services/chatService";
import type { Conversation, Message } from "./types";
import { FileSearch, Menu } from "lucide-react";
import { MatchModal } from "./components/MatchModal";
import { Sidebar } from "./components/Sidebar";
import { deleteConversation } from "./services/chatService";
import { DeleteChatModal } from "./components/DeleteChatModal";

const newId = () => crypto.randomUUID();

export default function App() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isWaitingForResponse, setIsWaitingForResponse] = useState(false);
  const [matchOpen, setMatchOpen] = useState(false);
  const [visitorId, setVisitorId] = useState<string | null>(null);
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [isInitializing, setIsInitializing] = useState(true);
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [deleteTarget, setDeleteTarget] = useState<string | null>(null);
  const [isDeleting, setIsDeleting] = useState(false);

  useEffect(() => {

    const initializeChat = async () => {
      try{
        const id = getVisitorId();
        setVisitorId(id);

        const conversation = await getOrCreateConversation();
        setConversationId(conversation.id);

        const previousMessages = await getMessages(
          id,
          conversation.id
        )

        setMessages(previousMessages);

        const list = await getConversations(id);
        setConversations(list.some((c) => c.id === conversation.id) ? list : [conversation, ...list]);
        // const convo = getConversations(id);
        // console.log("conversations: ", convo)

      } catch(error) {
        console.error("Failed to initialize chat: ", error);
      } finally {
        setIsInitializing(false);
      }
    };
    initializeChat();
  }, []);


  const refreshConversations = async () => {
    if(!visitorId) return;

    try{
      setConversations(await getConversations(visitorId));
    } catch(e) {
      console.error(e);
    }
  }

  const handleSelect = async (id:string) => {
    setSidebarOpen(false);
    if(!visitorId || id === conversationId || isLoading || isInitializing) return;
    setConversationId(id);
    sessionStorage.setItem("conversation_id", id);
    setMessages([]);
    setIsInitializing(true);
    try {
      setMessages(await getMessages(visitorId, id));
    } catch(e) {
      console.error(e);
    } finally {
      setIsInitializing(false);
    }
  }

  // const handleNew = async () => {
  //   setSidebarOpen(false);
  //   if(isLoading || isInitializing || messages.length === 0) return; // already on an empty chat
  //   try {
  //     const c = await createConversation();
  //     setConversations((cs) => [c, ...cs]);
  //     setConversationId(c.id);
  //     setMessages([]);
  //   } catch (e) {
  //     console.error(e);
  //   }
  // }

  const handleNew = () => {
    setSidebarOpen(false);

    if(isLoading || isInitializing || (messages.length === 0 && !conversationId)) {
      return;
    }
    setConversationId(null);
    setMessages([]);
  }

  const handleSend = async (text: string) => {
    if (isLoading || isInitializing || !visitorId) return;
    const next: Message[] = [...messages, { id: newId(), role: "user", content: text }];
    setMessages(next);
    setIsLoading(true);
    setIsWaitingForResponse(true);

    try {
      let activeConversationId = conversationId;
      // Create a conversation only if this is a new chat
      if(!activeConversationId) {
        const conversation = await createConversation();

        activeConversationId = conversation.id;
        setConversationId(conversation.id);

        sessionStorage.setItem("conversation_id", conversation.id);

        setConversations((cs) => [conversation, ...cs]);
      }

      let assistantId: string | null = null;

      if (!activeConversationId) {
        throw new Error("Conversation ID is missing");
      }

      await sendMessage(next, visitorId, activeConversationId, (chunk) => {
        if (!assistantId) {
          assistantId = newId();
          setIsWaitingForResponse(false);

          setMessages((m) => [
            ...m,
            { id: assistantId!, role: "assistant", content: chunk },
          ]);
        } else {
          setMessages((m) =>
            m.map((msg) =>
              msg.id === assistantId
                ? { ...msg, content: msg.content + chunk }
                : msg
            )
          );
        }
      });
    } catch (error) {
      console.error(error);

      setIsWaitingForResponse(false);
      setMessages((m) => [
        ...m,
        { id: newId(), role: "assistant", content: "Something went wrong. Please try again." },
      ]);
    } finally {
      setIsWaitingForResponse(false);
      setIsLoading(false);
      refreshConversations(); // picks up the new title and updated_at from the backend
    }
  };

  const handleDelete = async () => {
    if (!visitorId || !deleteTarget || isDeleting) return;

    const id = deleteTarget;
    setIsDeleting(true);

    try{
      await deleteConversation(visitorId, id);

      // Remove the conversation from the sidebar
      setConversations((prev)=>
        prev.filter((conversation) => conversation.id !== id)
      );

      // If deleted conversation is currently active
      if(conversationId === id){
        setConversationId(null);
        sessionStorage.removeItem("conversation_id");
        setMessages([]);
      }
      setDeleteTarget(null);

    } catch(error) {
      console.error("Failed to delete conversation: ", error);
    } finally {
      setIsDeleting(false);
    }
  }

  const sorted = [...conversations].sort((a, b) => b.updated_at.localeCompare(a.updated_at));

//   console.log({
//   isLoading,
//   isInitializing,
//   conversationId,
//   disabled: isLoading || isInitializing || !conversationId
// });

  return (
    <div className="ambient relative flex h-dvh">
      <Sidebar
        conversations={sorted}
        activeId={conversationId ?? ""}
        open={sidebarOpen}
        collapsed={sidebarCollapsed}
        onSelect={handleSelect}
        onNew={handleNew}
        onClose={() => setSidebarOpen(false)}
        onCollapse={() => setSidebarCollapsed(true)}
        onDelete={(id) => setDeleteTarget(id)}
      />

      <div className="relative z-10 flex min-w-0 flex-1 flex-col">
        <header className="flex items-center justify-between px-5 py-4">
          <div className="flex items-center gap-3">
            {/* Mobile sidebar button */}
            <button
              onClick={() => setSidebarOpen(true)}
              aria-label="Open sidebar"
              className="grid size-8 place-items-center rounded-full text-white/70 transition-colors hover:bg-white/10 md:hidden"
            >
              <Menu className="size-5" />
            </button>

            {/* Desktop sidebar toggle */}
            <button
              onClick={() => setSidebarCollapsed((prev) => !prev)}
              aria-label={sidebarCollapsed ? "Show sidebar" : "Hide sidebar"}
              title={sidebarCollapsed ? "Show sidebar" : "Hide sidebar"}
              className={`hidden size-8 place-items-center rounded-full text-white/70 transition-colors hover:bg-white/10 ${
                sidebarCollapsed ? "md:grid" : "md:hidden"
              }`}
            >
              <Menu className="size-5" />
            </button>
            <span className="font-display text-xl text-white">Ask Tamanna</span>
          </div>
          <button
            onClick={() => setMatchOpen(true)}
            className="glass flex items-center gap-2 rounded-full px-3 py-1.5 text-xs text-white/70 transition-colors hover:border-white/20 hover:bg-white/[0.08] hover:text-white"
          >
            <FileSearch className="size-3.5" />
            <span className="hidden sm:inline">Match a job description</span>
            <span className="sm:hidden">Match job</span>
          </button>
        </header>

        <main className="flex min-h-0 flex-1 flex-col">
          <ChatWindow
            messages={messages}
            isWaitingForResponse={isWaitingForResponse}
            onSuggestion={handleSend}
            isInitializing={isInitializing}
          />
          <ChatInput onSend={handleSend} disabled={isLoading || isInitializing } />
        </main>
      </div>

      <MatchModal open={matchOpen} onClose={() => setMatchOpen(false)} />
      <DeleteChatModal
        open={deleteTarget !== null}
        onClose={() => setDeleteTarget(null)}
        onConfirm={handleDelete}
        isDeleting={isDeleting}
      />
    </div>
  );
}
