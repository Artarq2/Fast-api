"use client";

import { useCallback, useEffect, useState } from "react";

type ApiStatus = {
  update_at: string;
  dependencies: {
    database: {
      status: "healthy";
      database_version: string;
      max_connections: number;
      open_connections: number;
    };
  };
};

const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export default function Home() {
  const [data, setData] = useState<ApiStatus | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  const loadStatus = useCallback(async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await fetch(`${apiUrl}/api/v1/status`, { cache: "no-store" });
      const body = await response.json();
      if (!response.ok) {
        throw new Error(body.detail ?? body.error ?? "Não foi possível consultar a API");
      }
      setData(body);
    } catch (requestError) {
      setData(null);
      setError(requestError instanceof Error ? requestError.message : "Erro inesperado");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadStatus();
  }, [loadStatus]);

  return (
    <main>
      <section className="hero">
        <span className="eyebrow">FastAPI + PostgreSQL</span>
        <h1>Estado da infraestrutura</h1>
        <p>Uma visão direta da conexão entre a API e o banco de dados.</p>
      </section>

      <section className="panel" aria-live="polite">
        <div className="panelHeader">
          <div>
            <span className={`dot ${data?.dependencies.database.status === "healthy" ? "online" : "offline"}`} />
            <strong>{loading ? "Consultando..." : data ? "Sistema saudável" : "Sistema indisponível"}</strong>
          </div>
          <button onClick={() => void loadStatus()} disabled={loading}>
            {loading ? "Atualizando" : "Atualizar"}
          </button>
        </div>

        {error ? (
          <div className="error">{error}</div>
        ) : (
          <pre>{data ? JSON.stringify(data, null, 2) : "Aguardando resposta da API..."}</pre>
        )}
      </section>

      <footer>
        Endpoint <code>GET /api/v1/status</code>
      </footer>
    </main>
  );
}
