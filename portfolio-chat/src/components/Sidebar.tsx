import { MessageSquare, Plus, X, Trash2 } from "lucide-react";
import type { Conversation } from "../types";

interface Props {
  conversations: Conversation[];
  activeId: string;
  open: boolean; // mobile drawer state
  collapsed: boolean;
  onSelect: (id: string) => void;
  onNew: () => void;
  onClose: () => void;
  onCollapse: () => void;
  onDelete: (id: string) => void;
}

export function Sidebar({ conversations, activeId, open, collapsed, onSelect, onNew, onClose, onCollapse, onDelete }: Props) {
  return (
    <>
      <div
        onClick={onClose}
        className={`fixed inset-0 z-30 bg-black/50 backdrop-blur-sm transition-opacity md:hidden ${
          open ? "opacity-100" : "pointer-events-none opacity-0"
        }`}
      />
      <aside
        className={`fixed inset-y-0 left-0 z-40 flex w-72 flex-col border-r border-white/10 bg-[#0d0f15]/90 backdrop-blur-2xl transition-all duration-300 md:relative md:z-10 md:w-64 md:bg-white/[0.03] ${
          open ? "translate-x-0" : "-translate-x-full"
        } ${
          collapsed ? "md:-translate-x-full md:-ml-64 md:pointer-events-none" : "md:translate-x-0 md:ml-0"
        }`}
      >
        <div className="flex items-center gap-2 p-3">
          <button
            onClick={onNew}
            className="flex flex-1 items-center gap-2 rounded-xl border border-white/10 bg-white/5 px-3 py-2.5 text-sm text-white/90 transition-colors hover:bg-white/10"
          >
            <Plus className="size-4 text-accent" />
            New chat
          </button>
          <button
            onClick={() => {
              if (window.innerWidth >= 768) {
                onCollapse();
              } else {
                onClose();
              }
            }}
            aria-label="Hide sidebar"
            title="Hide sidebar"
            className="grid size-9 place-items-center rounded-full text-white/60 transition-colors hover:bg-white/10"
          >
            <X className="size-4" />
          </button>
        </div>

        <p className="px-4 pb-2 pt-3 text-xs text-white/40">History</p>

        <nav className="scroll-thin flex-1 overflow-y-auto px-2 pb-3">
          <ul className="flex flex-col gap-1">
            {conversations.map((c) => {
              const active = c.id === activeId;
              return (

                <li key={c.id}>
                  <div className="group flex items-center gap-1 rounded-xl">
                    <button
                      onClick={() => onSelect(c.id)}
                      aria-current={active ? "page" : undefined}
                      className={`flex min-w-0 flex-1 items-center gap-2.5 rounded-xl px-3 py-2 text-left text-sm transition-colors ${
                        active
                          ? "bg-accent/10 text-white ring-1 ring-accent/25"
                          : "text-white/60 hover:bg-white/5 hover:text-white"
                      }`}
                    >
                      <MessageSquare
                        className={`size-4 shrink-0 ${
                          active ? "text-accent" : "text-white/35"
                        }`}
                      />

                      <span className="truncate" title={c.title || "New Chat"}>
                        {c.title ?? "New Chat"}
                      </span>
                    </button>

                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        onDelete(c.id);
                      }}
                      aria-label="Delete conversation"
                      title="Delete conversation"
                      className="grid size-8 shrink-0 place-items-center rounded-lg text-red-400/60 opacity-0 transition-all hover:bg-red-500/10 hover:text-red-400 group-hover:opacity-100 focus:opacity-100"
                    >
                      <Trash2 className="size-4" />
                    </button>
                  </div>
                </li>
                // <li key={c.id}>
                //   <button
                //     onClick={() => onSelect(c.id)}
                //     aria-current={active ? "page" : undefined}
                //     className={`flex w-full items-center gap-2.5 rounded-xl px-3 py-2 text-left text-sm transition-colors ${
                //       active
                //         ? "bg-accent/10 text-white ring-1 ring-accent/25"
                //         : "text-white/60 hover:bg-white/5 hover:text-white"
                //     }`}
                //   >
                //     <MessageSquare className={`size-4 shrink-0 ${active ? "text-accent" : "text-white/35"}`} />
                //     <span className="truncate" title={c.title || "New Chat"}>{c.title ?? "New Chat"}</span>
                //   </button>
                // </li>
              );
            })}
          </ul>
        </nav>
      </aside>
    </>
  );
}