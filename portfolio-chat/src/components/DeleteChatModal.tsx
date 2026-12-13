import { Trash2, X, Loader2 } from "lucide-react"

interface Props {
    open: boolean;
    onClose: () => void;
    onConfirm: () => void;
    isDeleting: boolean;
}

export function DeleteChatModal({
    open,
    onClose,
    onConfirm,
    isDeleting
}: Props) {
    if(!open) return null;

    return (
    <div className="fixed inset-0 z-[100] flex items-center justify-center bg-black/60 px-4 backdrop-blur-sm">
      <div className="w-full max-w-sm rounded-2xl border border-white/10 bg-[#151720] p-5 shadow-2xl">

        <div className="mb-4 flex items-center justify-between">
          <div className="grid size-10 place-items-center rounded-full bg-red-500/10">
            <Trash2 className="size-5 text-red-400" />
          </div>

          <button
            onClick={onClose}
            aria-label="Close dialog"
            disabled={isDeleting} 
            className="rounded-full p-2 text-white/50 hover:bg-white/10 hover:text-white"
          >
            <X className="size-4" />
          </button>
        </div>

        <h2 className="text-lg font-semibold text-white">
          Delete conversation?
        </h2>

        <p className="mt-2 text-sm leading-relaxed text-white/50">
          This conversation will be permanently deleted.
          You won't be able to recover its messages.
        </p>

        <div className="mt-6 flex justify-end gap-3">
          <button
            onClick={onClose}
            disabled={isDeleting}
            className="rounded-xl border border-white/10 px-4 py-2 text-sm text-white/70 hover:bg-white/5 disabled:cursor-not-allowed disabled:opacity-40"
          >
            Cancel
          </button>

          <button
            onClick={onConfirm}
            disabled={isDeleting}
            className="flex items-center gap-2 rounded-xl bg-red-500 px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-red-600 disabled:cursor-not-allowed disabled:opacity-70"
          >
            { isDeleting ? (
                <>
                    <Loader2 className="size-4 animate-spin" />
                    Deleting...
                </>
            ) : (
                <>
                    <Trash2 className="size-4" />
                    Delete
                </>
            )}
          </button>
        </div>
      </div>
    </div>
  );
}