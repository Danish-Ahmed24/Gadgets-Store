/**
 * Typed JSON API client for Gadgets Store backend.
 * Throws structured ApiError with HTTP status, detail message, and field_errors.
 */

export class ApiError extends Error {
  constructor(status, message, fieldErrors = {}) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.fieldErrors = fieldErrors;
  }
}

async function request(path, options = {}) {
  const config = {
    credentials: "same-origin",
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  };

  if (config.body && typeof config.body !== "string") {
    config.body = JSON.stringify(config.body);
  }

  const res = await fetch(path, config);
  let data = null;
  const contentType = res.headers.get("content-type") || "";
  if (contentType.includes("application/json")) {
    data = await res.json();
  }

  if (!res.ok) {
    const message = (data && data.detail) || `Request failed (${res.status})`;
    const fieldErrors = (data && data.field_errors) || {};
    throw new ApiError(res.status, message, fieldErrors);
  }
  return data;
}

export const api = {
  // Auth
  me: () => request("/api/auth/me"),
  signup: (payload) => request("/api/auth/signup", { method: "POST", body: payload }),
  login: (payload) => request("/api/auth/login", { method: "POST", body: payload }),
  logout: () => request("/api/auth/logout", { method: "POST" }),

  // Catalog
  listCategories: () => request("/api/categories"),
  listProducts: (params = {}) => {
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== "" && v !== null && v !== undefined && v !== false) {
        qs.set(k, String(v));
      }
    });
    const query = qs.toString();
    return request(`/api/products${query ? `?${query}` : ""}`);
  },

  // Cart & Promo
  getCart: () => request("/api/cart"),
  addCartItem: (product_id, quantity) =>
    request("/api/cart/items", { method: "POST", body: { product_id, quantity } }),
  updateCartItem: (product_id, quantity) =>
    request(`/api/cart/items/${product_id}`, { method: "PATCH", body: { quantity } }),
  removeCartItem: (product_id) =>
    request(`/api/cart/items/${product_id}`, { method: "DELETE" }),
  clearCart: () => request("/api/cart", { method: "DELETE" }),
  applyPromo: (code) => request("/api/cart/promo", { method: "POST", body: { code } }),
  removePromo: () => request("/api/cart/promo", { method: "DELETE" }),

  // Orders
  createOrder: (payload) => request("/api/orders", { method: "POST", body: payload }),
  listOrders: () => request("/api/orders"),

  // SQE Testing Helpers
  getTestingState: () => request("/api/testing/state"),
  resetBaseState: (stateId) =>
    request(`/api/testing/reset?state=${encodeURIComponent(stateId)}`, { method: "POST" }),
  updateBugFlags: (flags) =>
    request("/api/testing/bugs", { method: "PATCH", body: flags }),
};
