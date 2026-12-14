"use client";

import { useEffect, useState, PointerEvent } from "react";

const API = "http://127.0.0.1:8000/api/annotate";
type Box = { c: number; x: number; y: number; w: number; h: number };

export default function Annotate() {
  const [files, setFiles] = useState<string[]>([]);
  const [i, setI] = useState(0);
  const [boxes, setBoxes] = useState<Box[]>([]);
  const [cls, setCls] = useState(0);
  const [start, setStart] = useState<number[] | null>(null);
  const [ready, setReady] = useState(false);
  const [msg, setMsg] = useState("");
  const path = encodeURIComponent(files[i] ?? "");

  useEffect(() => {
    fetch(`${API}/images`).then((r) => r.json()).then(setFiles).catch(() => setMsg("Backend offline"));
  }, []);

  useEffect(() => {
    if (!path) return;
    fetch(`${API}/labels?path=${path}`).then(async (r) => {
      if (!r.ok) return setMsg("Cannot edit these labels");
      setBoxes(await r.json());
      setReady(true);
    });
  }, [path]);

  function go(step: number) {
    setReady(false);
    setBoxes([]);
    setMsg("");
    setI((i + step + files.length) % files.length);
  }

  function point(e: PointerEvent<HTMLDivElement>) {
    const r = e.currentTarget.getBoundingClientRect();
    const clamp = (v: number) => Math.min(1, Math.max(0, v));
    return [clamp((e.clientX - r.left) / r.width), clamp((e.clientY - r.top) / r.height)];
  }

  function finish(e: PointerEvent<HTMLDivElement>) {
    if (!start || !ready) return;
    const [x2, y2] = point(e);
    const [x1, y1] = start;
    const w = Math.abs(x2 - x1);
    const h = Math.abs(y2 - y1);
    if (w > 0.01 && h > 0.01) setBoxes([...boxes, { c: cls, x: (x1 + x2) / 2, y: (y1 + y2) / 2, w, h }]);
    setStart(null);
  }

  async function save() {
    const res = await fetch(`${API}/labels?path=${path}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(boxes),
    });
    setMsg(res.ok ? "Saved" : "Save failed");
  }

  return (
    <main className="mx-auto max-w-3xl p-4">
      <p>{files[i]} ({files.length ? i + 1 : 0}/{files.length}) {msg}</p>
      <div className="my-2 flex gap-2">
        <button className="border p-2" onClick={() => go(-1)}>Prev</button>
        <button className="border p-2" onClick={() => go(1)}>Next</button>
        <button className="border p-2" onClick={save} disabled={!ready}>Save</button>
        <label>Class id <input type="number" min={0} className="w-20 border p-2" value={cls}
          onChange={(e) => setCls(Math.max(0, Number(e.target.value)))} /></label>
      </div>
      {path && (
        <div className="relative inline-block touch-none select-none"
          onPointerDown={(e) => setStart(point(e))} onPointerUp={finish}>
          <img src={`${API}/image?path=${path}`} alt="" draggable={false} className="max-w-full" />
          {boxes.map((b, n) => (
            <div key={n} className="absolute border-2 border-red-500 text-red-500"
              style={{ left: `${(b.x - b.w / 2) * 100}%`, top: `${(b.y - b.h / 2) * 100}%`,
                       width: `${b.w * 100}%`, height: `${b.h * 100}%` }}>{n + 1}:{b.c}</div>
          ))}
        </div>
      )}
      {boxes.map((b, n) => (
        <button key={n} className="m-1 border p-1" onClick={() => setBoxes(boxes.filter((_, k) => k !== n))}>
          Delete {n + 1}
        </button>
      ))}
    </main>
  );
}
