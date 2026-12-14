"use client";

import { useState } from "react";

type Item = { name: string; url: string; license: string; source: string };

export default function Home() {
  const [q, setQ] = useState("cow");
  const [items, setItems] = useState<Item[]>([]);
  const [msg, setMsg] = useState("");

  async function search() {
    setMsg("Searching...");
    try {
      const res = await fetch(`http://127.0.0.1:8000/api/datasets/search?q=${encodeURIComponent(q)}`);
      const data = await res.json();
      setItems(data.results);
      setMsg(`${data.results.length} results. Errors: ${JSON.stringify(data.errors)}`);
    } catch {
      setMsg("Search failed. Is the backend running?");
    }
  }

  return (
    <main className="mx-auto max-w-3xl p-8">
      <h1 className="text-3xl font-bold">VIDNOVA AI</h1>
      <input className="mt-4 rounded border p-2" value={q} onChange={(e) => setQ(e.target.value)} />
      <button className="ml-2 rounded border p-2" onClick={search}>Search</button>
      <p className="my-3">{msg}</p>
      {items.map((d) => (
        <p key={d.source + d.url} className="border-b py-2">
          <a className="underline" href={d.url} target="_blank">{d.name}</a> ({d.source}, license: {d.license})
        </p>
      ))}
    </main>
  );
}
