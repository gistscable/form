// GET /api/health — tells you whether Telegram env vars are configured.
// It never exposes the token itself.

function isConfigured() {
  const token = (process.env.TELEGRAM_BOT_TOKEN || "").trim();
  const chats = (process.env.TELEGRAM_CHAT_ID || "")
    .split(",")
    .map((c) => c.trim())
    .filter(Boolean);
  return { token: Boolean(token), chats: chats.length };
}

export default async function handler() {
  const cfg = isConfigured();
  return new Response(
    JSON.stringify({
      ok: true,
      telegramConfigured: cfg.token && cfg.chats > 0,
      chats: cfg.chats,
    }),
    { status: 200, headers: { "Content-Type": "application/json; charset=utf-8" } }
  );
}
