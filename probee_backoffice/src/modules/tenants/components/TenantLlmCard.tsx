"use client";

import { Cpu } from "lucide-react";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { ApiError, type PlatformApi, UNEXPECTED_ERROR_MESSAGE } from "@/shared/lib/api";
import { useAsyncData } from "@/shared/lib/hooks";
import { Badge, Button, Card, Field, FormError } from "@/shared/ui";
import type { LlmModelOption, LlmProvider, TenantLlmModels } from "@/types/platform";

const KEY_HINTS: Record<LlmProvider, string> = {
  platform: "",
  bedrock: "Opcional: clave de API de Bedrock. Sin clave se usa el rol de IAM del servidor.",
  anthropic: "Clave de la consola de Anthropic (sk-ant-…).",
  openai: "Clave de OpenAI o del proveedor compatible.",
  gemini: "Clave de Google AI Studio.",
};

export function TenantLlmCard({ api, tenantId }: { api: PlatformApi; tenantId: string }) {
  const load = useCallback(() => api.getTenantLlm(tenantId), [api, tenantId]);
  const { data, setData } = useAsyncData(load);
  const [provider, setProvider] = useState<LlmProvider>("platform");
  const [model, setModel] = useState("");
  const [region, setRegion] = useState("");
  const [baseUrl, setBaseUrl] = useState("");
  const [apiKey, setApiKey] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [isBusy, setIsBusy] = useState(false);
  const [catalog, setCatalog] = useState<TenantLlmModels | null>(null);
  const [isLoadingModels, setIsLoadingModels] = useState(false);
  // Los valores del formulario se leen al consultar; así escribir no dispara una consulta por tecla.
  const form = useRef({ provider, region, baseUrl, apiKey });
  form.current = { provider, region, baseUrl, apiKey };
  const lastRequest = useRef(0);

  const loadModels = useCallback(async () => {
    const current = form.current;
    if (current.provider === "platform") {
      setCatalog(null);
      return;
    }
    const requestId = ++lastRequest.current;
    setIsLoadingModels(true);
    try {
      const result = await api.listTenantLlmModels(tenantId, {
        provider: current.provider,
        region: current.region.trim(),
        baseUrl: current.baseUrl.trim(),
        apiKey: current.apiKey ? current.apiKey : undefined,
      });
      if (requestId === lastRequest.current)
        setCatalog(result);
    } catch (caughtError) {
      if (requestId === lastRequest.current) {
        setCatalog({
          models: [],
          source: "catalog",
          code: "request_failed",
          message: caughtError instanceof ApiError ? caughtError.message : UNEXPECTED_ERROR_MESSAGE,
        });
      }
    } finally {
      if (requestId === lastRequest.current)
        setIsLoadingModels(false);
    }
  }, [api, tenantId]);

  useEffect(() => {
    if (!data)
      return;
    setProvider(data.provider);
    setModel(data.model);
    setRegion(data.region);
    setBaseUrl(data.baseUrl);
    form.current = { provider: data.provider, region: data.region, baseUrl: data.baseUrl, apiKey: "" };
    void loadModels();
  }, [data, loadModels]);

  const modelOptions = useMemo<LlmModelOption[]>(() => {
    const listed = catalog?.models ?? [];
    // El modelo guardado siempre aparece, aunque el proveedor ya no lo liste.
    if (model && !listed.some((item) => item.id === model))
      return [{ id: model, label: `${model} (actual)` }, ...listed];
    return listed;
  }, [catalog, model]);

  if (!data)
    return <Card className="p-5 text-sm text-content-muted">Cargando modelo…</Card>;

  const option = data.options.find((item) => item.provider === provider);
  const keepsSavedKey = data.hasApiKey && provider === data.provider;

  async function save() {
    setIsBusy(true);
    setError(null);
    setNotice(null);
    try {
      const saved = await api.updateTenantLlm(tenantId, {
        provider,
        model: model.trim(),
        region: region.trim(),
        baseUrl: baseUrl.trim(),
        apiKey: apiKey ? apiKey : undefined,
      });
      setData(saved);
      setApiKey("");
      setNotice("Modelo guardado.");
    } catch (caughtError) {
      setError(caughtError instanceof ApiError ? caughtError.message : UNEXPECTED_ERROR_MESSAGE);
    } finally {
      setIsBusy(false);
    }
  }

  async function test() {
    setIsBusy(true);
    setError(null);
    setNotice(null);
    try {
      const result = await api.testTenantLlm(tenantId);
      if (result.ok)
        setNotice(result.message);
      else
        setError(result.message);
    } catch (caughtError) {
      setError(caughtError instanceof ApiError ? caughtError.message : UNEXPECTED_ERROR_MESSAGE);
    } finally {
      setIsBusy(false);
    }
  }

  return (
    <Card className="flex flex-col gap-4 p-5">
      <header className="flex flex-wrap items-start justify-between gap-2">
        <div>
          <h2 className="flex items-center gap-2 text-base font-semibold text-content-strong">
            <Cpu className="h-[18px] w-[18px]" aria-hidden />
            Modelo del asistente
          </h2>
          <p className="text-sm text-content-muted">Proveedor y modelo que usa el asistente de esta organización. Las claves se guardan cifradas y no se vuelven a mostrar.</p>
        </div>
        <Badge tone={data.isReady ? "success" : "danger"}>
          {data.isReady ? `Listo · ${data.effectiveModel}` : "Sin configurar"}
        </Badge>
      </header>
      <div className="grid gap-4 sm:grid-cols-2">
        <div className="flex flex-col gap-1.5">
          <label htmlFor="llm-provider" className="text-sm font-medium text-content-strong">Proveedor</label>
          <select
            id="llm-provider"
            value={provider}
            onChange={(event) => {
              const next = event.target.value as LlmProvider;
              setProvider(next);
              setModel("");
              setApiKey("");
              setCatalog(null);
              form.current = { provider: next, region, baseUrl, apiKey: "" };
              void loadModels();
            }}
            className="min-h-11 rounded-xl border border-line/20 bg-surface px-3 text-base text-content-strong md:text-sm"
          >
            {data.options.map((item) => <option key={item.provider} value={item.provider}>{item.label}</option>)}
          </select>
        </div>
        {provider !== "platform" && (
          <div className="flex flex-col gap-1.5">
            <label htmlFor="llm-model" className="text-sm font-medium text-content-strong">Modelo</label>
            <div className="flex gap-2">
              <select
                id="llm-model"
                value={model}
                onChange={(event) => setModel(event.target.value)}
                disabled={isLoadingModels}
                className="min-h-11 min-w-0 flex-1 rounded-xl border border-line/20 bg-surface px-3 text-base text-content-strong md:text-sm"
              >
                <option value="">{`Predeterminado${option?.defaultModel ? ` (${option.defaultModel})` : ""}`}</option>
                {modelOptions.map((item) => <option key={item.id} value={item.id}>{item.label === item.id ? item.id : `${item.label} · ${item.id}`}</option>)}
              </select>
              <Button variant="secondary" onClick={() => void loadModels()} disabled={isLoadingModels} aria-label="Actualizar lista de modelos">
                {isLoadingModels ? "Cargando…" : "Actualizar"}
              </Button>
            </div>
            <p className="text-xs text-content-muted">
              {isLoadingModels
                ? "Consultando los modelos del proveedor…"
                : catalog?.source === "live"
                  ? `${catalog.models.length} modelos disponibles, consultados en el proveedor.`
                  : "Lista reducida. Se completa con los modelos reales del proveedor al conectar."}
            </p>
            {catalog?.message && catalog.source === "catalog" && (
              <p role="status" className="text-xs text-amber-700">{catalog.message}</p>
            )}
          </div>
        )}
        {provider === "bedrock" && (
          <Field id="llm-region" label="Región" value={region} onChange={(event) => setRegion(event.target.value)} onBlur={() => void loadModels()} placeholder="us-east-1" />
        )}
        {(provider === "openai" || provider === "anthropic" || provider === "gemini") && (
          <Field
            id="llm-base-url"
            label="URL base (opcional)"
            value={baseUrl}
            onChange={(event) => setBaseUrl(event.target.value)}
            onBlur={() => void loadModels()}
            placeholder={provider === "openai" ? "https://api.openai.com/v1" : ""}
            hint={provider === "openai" ? "Para proveedores compatibles con OpenAI (Azure, Groq, OpenRouter, etc.). Solo https." : "Solo si usas un proxy propio. Solo https."}
          />
        )}
        {provider !== "platform" && (
          <Field
            id="llm-api-key"
            label="Clave de API"
            type="password"
            autoComplete="off"
            value={apiKey}
            onChange={(event) => setApiKey(event.target.value)}
            onBlur={() => {
              if (apiKey)
                void loadModels();
            }}
            placeholder={keepsSavedKey ? `Guardada (termina en ${data.apiKeyHint || "••••"})` : ""}
            hint={keepsSavedKey ? "Déjala vacía para conservar la clave guardada." : KEY_HINTS[provider]}
          />
        )}
      </div>
      {provider === "platform" && (
        <p className="text-sm text-content-muted">
          {data.options.find((item) => item.provider === "platform")?.defaultModel
            ? `Usa el modelo del servidor: ${data.options.find((item) => item.provider === "platform")?.defaultModel} en Amazon Bedrock.`
            : "El servidor no tiene un modelo predeterminado."}
        </p>
      )}
      <FormError message={error} />
      {notice && <p role="status" className="text-sm text-emerald-700">{notice}</p>}
      <div className="flex flex-wrap justify-end gap-2">
        <Button variant="secondary" onClick={() => void test()} disabled={isBusy}>Probar conexión</Button>
        <Button onClick={() => void save()} disabled={isBusy}>{isBusy ? "Guardando…" : "Guardar modelo"}</Button>
      </div>
    </Card>
  );
}
