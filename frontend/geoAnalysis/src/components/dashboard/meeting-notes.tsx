"use client";

import { Pin, Trash2 } from "lucide-react";
import { useEffect, useState } from "react";
import { cn } from "@/lib/utils";

type MeetingNotesProps = {
  notes: string[];
};

type Note = {
  id: number;
  text: string;
  pinned: boolean;
  pinnedAt: number;
};

const STORAGE_KEY = "geolyse-meeting-notes";

export default function MeetingNotes({ notes }: MeetingNotesProps) {
  const [hydrated, setHydrated] = useState(false);
  const [items, setItems] = useState<Note[]>(() =>
    notes.map((text, id) => ({ id, text, pinned: false, pinnedAt: 0 }))
  );
  const [editingId, setEditingId] = useState<number | null>(null);

  useEffect(() => {
    const storedNotes = window.localStorage.getItem(STORAGE_KEY);
    setHydrated(true);
    if (!storedNotes) {
      return;
    }

    try {
      setItems(JSON.parse(storedNotes) as Note[]);
    } catch {
      window.localStorage.removeItem(STORAGE_KEY);
    }
  }, []);

  useEffect(() => {
    if (hydrated) {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(items));
    }
  }, [hydrated, items]);

  function updateNote(id: number, text: string) {
    setItems((current) => current.map((note) => (note.id === id ? { ...note, text } : note)));
  }

  function togglePinned(id: number) {
    setItems((current) => current.map((note) => (
      note.id === id
        ? { ...note, pinned: !note.pinned, pinnedAt: !note.pinned ? Date.now() : 0 }
        : note
    )));
  }

  function removeNote(id: number) {
    setItems((current) => current.filter((note) => note.id !== id));
    setEditingId((current) => (current === id ? null : current));
  }

  return (
    <div className="mt-6 space-y-3">
      {[...items]
        .sort((left, right) => {
          if (left.pinned !== right.pinned) {
            return left.pinned ? -1 : 1;
          }
          return right.pinnedAt - left.pinnedAt;
        })
        .map((note) => (
        <div
          key={note.id}
          className={cn(
            "group/note grid grid-cols-[1.75rem_minmax(0,1fr)_1.75rem] items-center gap-2 rounded-2xl border px-3 py-3 transition-colors",
            note.pinned ? "border-primary/40 bg-primary/10" : "border-transparent bg-muted"
          )}
        >
          <button
            type="button"
            onClick={() => togglePinned(note.id)}
            aria-label={note.pinned ? "Unpin note" : "Pin note"}
            aria-pressed={note.pinned}
            disabled={editingId === note.id}
            className={cn(
              "inline-flex size-7 items-center justify-center rounded-lg text-muted-foreground transition-all hover:bg-background hover:text-primary focus-visible:opacity-100 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary/50 disabled:pointer-events-none disabled:cursor-not-allowed disabled:opacity-30 sm:opacity-0 sm:group-hover/note:opacity-100",
              note.pinned && "text-primary sm:opacity-100"
            )}
          >
            <Pin size={14} className={note.pinned ? "fill-current" : undefined} />
          </button>

          {editingId === note.id ? (
            <textarea
              autoFocus
              value={note.text}
              onChange={(event) => updateNote(note.id, event.target.value)}
              onBlur={() => setEditingId(null)}
              onKeyDown={(event) => {
                if (event.key === "Escape") {
                  setEditingId(null);
                }
              }}
              aria-label="Edit meeting note"
              className="col-start-2 min-h-16 w-full resize-y rounded-lg border border-primary/50 bg-background/70 px-3 py-2 text-sm leading-5 text-foreground outline-none ring-2 ring-primary/10"
            />
          ) : (
            <button
              type="button"
              onClick={() => setEditingId(note.id)}
              className="col-start-2 block w-full cursor-text text-left text-sm leading-5 text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary/50"
            >
              {note.text}
            </button>
          )}

          <button
            type="button"
            onClick={() => removeNote(note.id)}
            aria-label="Delete note"
            disabled={editingId === note.id}
            className="col-start-3 inline-flex size-7 items-center justify-center rounded-lg text-muted-foreground transition-all hover:bg-rose-500/10 hover:text-rose-500 focus-visible:opacity-100 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-rose-500/50 disabled:pointer-events-none disabled:cursor-not-allowed disabled:opacity-30 sm:opacity-0 sm:group-hover/note:opacity-100"
          >
            <Trash2 size={14} />
          </button>

        </div>
        ))}
    </div>
  );
}
