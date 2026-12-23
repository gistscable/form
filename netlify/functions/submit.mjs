// Netlify Function: receives POST /api/submit (see _redirects) and forwards
// every form answer to Telegram via a bot.
//
// Configure these in Netlify → Site configuration → Environment variables:
//   TELEGRAM_BOT_TOKEN   token from @BotFather
//   TELEGRAM_CHAT_ID     chat/group id (comma-separated for several recipients)

const FIELDS = [
  ["name", "NAME"],
  ["phone", "PHONE NUMBER OR EMAIL"],
  ["address", "CLIENT'S ADDRESS"],
  ["age", "AGE"],
  ["modeOfVisit", "MODE OF VISIT"],
  ["serviceNeeded", "SERVICE NEEDED"],
  ["bookingFee", "BOOKING FEE"],
  ["paymentMethod", "PAYMENT METHOD"],
];

function clean(value) {
  if (value === null || value === undefined) return "";
  return String(value).replace(/[\r\n]/g, " ").trim().slice(0, 500);
}

function escapeHtml(text) {
  return text
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function json(status, obj) {
  return new Response(JSON.stringify(obj), {
    status,
    headers: { "Content-Type": "application/json; charset=utf-8" },
  });
}

export default async function handler(request) {
  if (request.method !== "POST") {
    return json(405, { ok: false, error: "Use POST to submit the form." });
  }

  let payload;
  try {
    payload = await request.json();
  } catch {
    return json(400, { ok: false, error: "Request body must be valid JSON." });
  }
  if (!payload || typeof payload !== "object") {
    return json(400, { ok: false, error: "Request body must be a JSON object." });
  }

  // Honeypot: real visitors never fill this hidden field.
  if (clean(payload.website)) {
    return json(200, { ok: true });
  }

  const cleaned = {};
  for (const [key, label] of FIELDS) {
    const value = clean(payload[key]);
    if (!value) {
      return json(400, { ok: false, error: `Missing required field: ${label}` });
    }
    cleaned[key] = value;
  }

  const token = (process.env.TELEGRAM_BOT_TOKEN || "").trim();
  const chatIds = (process.env.TELEGRAM_CHAT_ID || "")
    .split(",")
    .map((c) => c.trim())
    .filter(Boolean);

  if (!token || chatIds.length === 0) {
    return json(503, {
      ok: false,
      error:
        "Telegram delivery is not configured yet. Add TELEGRAM_BOT_TOKEN and " +
        "TELEGRAM_CHAT_ID in Netlify → Site configuration → Environment variables, then redeploy.",
    });
  }

  const when = new Date().toLocaleString("en-GB", {
    day: "2-digit",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
    timeZone: "Africa/Lagos",
  });
  const lines = [
    "<b>New Appointment Booking</b>",
    "<b>ESCORTS SERVICE TEAM</b>",
    "",
    ...FIELDS.map(([key, label]) => `<b>${escapeHtml(label)}:</b> ${escapeHtml(cleaned[key])}`),
    "",
    `<i>Submitted: ${escapeHtml(when)}</i>`,
  ];
  const text = lines.join("\n");

  const results = [];
  for (const chatId of chatIds) {
    try {
      const resp = await fetch(`https://api.telegram.org/bot${token}/sendMessage`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          chat_id: chatId,
          text,
          parse_mode: "HTML",
          disable_web_page_preview: true,
        }),
        signal: AbortSignal.timeout(10000),
      });
      const body = await resp.json().catch(() => ({}));
      results.push(
        body.ok
          ? `${chatId}: ok`
          : `${chatId}: ${body.description || `HTTP ${resp.status}`}`
      );
    } catch (err) {
      results.push(`${chatId}: ${err && err.message ? err.message : err}`);
    }
  }

  const ok = results.every((r) => r.endsWith(": ok"));
  if (ok) {
    return json(200, { ok: true, telegram: results.join("; ") });
  }
  return json(502, {
    ok: false,
    error: "Telegram delivery failed. Please try again.",
    detail: results.join("; "),
  });
}
