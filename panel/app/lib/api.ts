export const api = process.env.NEXT_PUBLIC_SCOUT_API_URL ?? "http://127.0.0.1:8000";

type ValidationIssue = { loc?: unknown; msg?: string };

function formatApiError(body: unknown): string {
  const detail = (body as { detail?: unknown } | null)?.detail;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) {
    const messages = detail.map((issue) => {
      if (issue && typeof issue === "object" && "msg" in issue) {
        const typed = issue as ValidationIssue;
        const loc = Array.isArray(typed.loc) ? typed.loc.filter((part) => part !== "body").join(".") : "";
        return loc ? `${loc}: ${typed.msg}` : String(typed.msg);
      }
      return typeof issue === "string" ? issue : JSON.stringify(issue);
    });
    if (messages.length) return messages.join("; ");
  }
  if (detail && typeof detail === "object") return JSON.stringify(detail);
  return "Não foi possível comunicar com a API local.";
}

export async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const isForm = init?.body instanceof FormData;
  const response = await fetch(`${api}${path}`, {
    ...init,
    credentials: "include",
    headers: isForm ? init?.headers : { "Content-Type": "application/json", ...init?.headers },
  });
  if (!response.ok) {
    const body = await response.json().catch(() => null);
    throw new Error(formatApiError(body));
  }
  if (response.status === 204) return undefined as T;
  const text = await response.text();
  return (text ? JSON.parse(text) : undefined) as T;
}
