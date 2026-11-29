const API = "https://googleads.googleapis.com/v26";
const markets = {
  KR: { language: "languageConstants/1012", geo: "geoTargetConstants/2410" },
  US: { language: "languageConstants/1000", geo: "geoTargetConstants/2840" },
};
const customerIdPattern = /^\d{10}$/;
const cleanId = value => String(value ?? "").replace(/-/g, "");
const safeCode = value => String(value ?? "").replace(/[^A-Z0-9_]/gi, "").slice(0, 85);

export function customerIds(data) {
  return (Array.isArray(data.resourceNames) ? data.resourceNames : [])
    .map(value => typeof value === "string" ? value.replace(/^customers\//, "") : "")
    .filter(id => customerIdPattern.test(id));
}

export function keywordInput(body) {
  const customerId = cleanId(body?.customerId);
  const loginCustomerId = cleanId(body?.loginCustomerId);
  const mode = body?.mode ?? "ideas";
  const target = body?.target ?? "KR";
  const keywords = body?.keywords;
  if (!customerIdPattern.test(customerId) || (loginCustomerId && !customerIdPattern.test(loginCustomerId)) ||
      !Array.isArray(keywords) || keywords.length < 1 || keywords.length > 20 ||
      keywords.some(value => typeof value !== "string" || value.trim().length < 2 || value.length > 100)) {
    return { error: "invalid_keywords_or_account" };
  }
  if (typeof target !== "string" || !Object.hasOwn(markets, target)) return { error: "invalid_target" };
  if (mode !== "ideas" && mode !== "historical") return { error: "invalid_mode" };
  return { customerId, loginCustomerId, mode, target, keywords: [...new Set(keywords.map(value => value.trim()))] };
}

export async function adsRequest(token, path, body, loginCustomerId, fetcher = fetch) {
  const headers = { Authorization: "Bearer " + token };
  if (loginCustomerId) headers["login-customer-id"] = loginCustomerId;
  const options = { headers, signal: AbortSignal.timeout(18000) };
  if (body !== undefined) {
    headers["Content-Type"] = "application/json";
    options.method = "POST";
    options.body = JSON.stringify(body);
  }
  const response = await fetcher(API + "/" + path, options);
  const json = await response.json().catch(() => null);
  if (response.ok && json && typeof json === "object") return { status: 200, data: json };
  const error = json?.error ?? {};
  const details = Array.isArray(error.details) ? error.details : [];
  const failure = details.flatMap(detail => Array.isArray(detail.errors) ? detail.errors : [])[0];
  const reason = details.find(detail => typeof detail.reason === "string")?.reason;
  const code = safeCode(Object.values(failure?.errorCode ?? {})[0] ?? reason ?? error.status) || "UNKNOWN";
  const requestId = String(response.headers.get("request-id") ?? "").replace(/[^a-zA-Z0-9_-]/g, "").slice(0, 80);
  return {
    status: response.status === 429 ? 429 : 502,
    data: { error: "google_ads_keyword_request_failed", httpStatus: response.status, googleStatus: safeCode(error.status), googleCode: code, requestId },
  };
}

export async function findProductionAccount(token, fetcher = fetch) {
  const accessible = await adsRequest(token, "customers:listAccessibleCustomers", undefined, undefined, fetcher);
  if (accessible.status !== 200) return accessible;
  const accounts = customerIds(accessible.data);
  if (!accounts.length || accounts.length > 10) {
    return { status: 409, data: { error: accounts.length ? "account_selection_required" : "no_accessible_account" } };
  }
  const results = await Promise.all(accounts.map(async customerId => {
    const result = await adsRequest(token, "customers/" + customerId + "/googleAds:search", {
      query: "SELECT customer.descriptive_name, customer.manager, customer.test_account, customer.status FROM customer LIMIT 1",
    }, undefined, fetcher);
    return { customerId, result };
  }));
  const failed = results.find(({result}) => result.status !== 200 && result.data.googleCode !== "CUSTOMER_NOT_ENABLED");
  if (failed) return failed.result;
  const namedAccounts = new Set(["abreda", "abredacom", "아브레다", "작은도구함", "smalltoolbox", "toolbox"]);
  const candidates = results.flatMap(({customerId,result}) => {
    const customer = result.data?.results?.[0]?.customer;
    if (!customer || customer.manager || customer.testAccount || customer.status !== "ENABLED") return [];
    const label = String(customer.descriptiveName ?? "").toLowerCase().replace(/[\s.-]/g, "");
    return [{customerId, named: namedAccounts.has(label)}];
  });
  const matched = candidates.filter(account => account.named);
  const chosen = matched.length === 1 ? matched[0] : candidates.length === 1 ? candidates[0] : null;
  return chosen
    ? { status: 200, data: { customerId: chosen.customerId } }
    : { status: 409, data: { error: "account_selection_required" } };
}

export async function lookupKeywords(token, input, fetcher = fetch) {
  const { customerId, loginCustomerId, target, keywords, mode } = input;
  const market = markets[target];
  const seed = mode === "ideas"
    ? { keywordSeed: { keywords }, pageSize: 50, includeAdultKeywords: false }
    : { keywords, includeAdultKeywords: false };
  const request = await adsRequest(token, "customers/" + customerId +
    (mode === "ideas" ? ":generateKeywordIdeas" : ":generateKeywordHistoricalMetrics"), {
    ...seed, language: market.language, geoTargetConstants: [market.geo], keywordPlanNetwork: "GOOGLE_SEARCH",
  }, loginCustomerId, fetcher);
  if (request.status !== 200) return request;
  const currency = await adsRequest(token, "customers/" + customerId + "/googleAds:search", {
    query: "SELECT customer.currency_code FROM customer LIMIT 1",
  }, loginCustomerId, fetcher).catch(() => null);
  const code = currency?.data?.results?.[0]?.customer?.currencyCode;
  const results = Array.isArray(request.data.results) ? request.data.results : [];
  return { status: 200, data: {
    source: "Google Ads Keyword Planner", fetchedAt: new Date().toISOString(), target, mode,
    language: target === "KR" ? "ko" : "en",
    currencyCode: typeof code === "string" && /^[A-Z]{3}$/.test(code) ? code : null,
    results: results.slice(0, 50).map(row => ({
      keyword: row.text,
      closeVariants: Array.isArray(row.closeVariants) ? row.closeVariants : [],
      metrics: (mode === "ideas" ? row.keywordIdeaMetrics : row.keywordMetrics) ?? null,
    })),
    nextPageToken: request.data.nextPageToken ?? null,
  }};
}
