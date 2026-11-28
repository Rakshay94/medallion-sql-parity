import { useEffect, useState } from "react";
import { ParityRespSchema } from "./schemas";
export function App() {
  const [d, setD] = useState<unknown>(null);
  useEffect(() => { fetch("/api/sample").then((r) => r.json()).then((j) => setD(ParityRespSchema.parse(j))); }, []);
  return <main style={{ maxWidth: 960, margin: "0 auto", padding: 24 }}><h1>Medallion SQL Parity</h1><pre>{JSON.stringify(d, null, 2)}</pre></main>;
}
