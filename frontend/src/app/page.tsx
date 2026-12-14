"use client";

import { useEffect, useState } from "react";

export default function Home() {
  const [status, setStatus] = useState("checking...");

  useEffect(() => {
    fetch("http://127.0.0.1:8000/api/health")
      .then((res) => res.json())
      .then((data) => setStatus(data.status))
      .catch(() => setStatus("offline"));
  }, []);

  return (
    <main className="mx-auto max-w-3xl p-8">
      <h1 className="text-3xl font-bold">VIDNOVA AI</h1>
      <p className="mt-2">Backend status: <b>{status}</b></p>
      <div className="mt-6 grid gap-4 sm:grid-cols-2">
        {["Dataset Explorer", "Annotation", "Training", "Results"].map((name) => (
          <div key={name} className="rounded-lg border p-4">
            <h2 className="font-semibold">{name}</h2>
            <p className="text-sm opacity-60">Pending</p>
          </div>
        ))}
      </div>
    </main>
  );
}
