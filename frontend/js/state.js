/**
 * Minimal shared client state & UI helpers (toast, HTML escaping, field errors).
 */

export const state = {
  user: null,
  categories: [],
  products: [],
  cart: {
    items: [],
    item_count: 0,
    subtotal_formatted: "$0.00",
    discount_cents: 0,
    discount_formatted: "$0.00",
    total_formatted: "$0.00",
    promo: null,
  },
  filters: {
    q: "",
    case_sensitive: false,
    category: "All",
    min_price: "",
    max_price: "",
    in_stock_only: false,
    sort: "featured",
  },
  activeView: "catalog",
  lastOrder: null,
};

export function escapeHtml(str) {
  return String(str)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

export function showToast(message, isError = false) {
  const region = document.getElementById("toast-region");
  if (!region) return;
  const el = document.createElement("div");
  el.className = `toast${isError ? " is-error" : ""}`;
  el.textContent = message;
  region.append(el);
  setTimeout(() => {
    el.remove();
  }, 3200);
}

export function clearFormErrors(form) {
  form.querySelectorAll("[aria-invalid='true']").forEach((input) => {
    input.setAttribute("aria-invalid", "false");
  });
  form.querySelectorAll(".field-error").forEach((el) => {
    el.textContent = "";
  });
}

export function applyFieldErrors(form, fieldErrors) {
  let firstInvalid = null;
  Object.entries(fieldErrors || {}).forEach(([field, msg]) => {
    const input = form.querySelector(`[name="${field}"]`);
    const errEl = form.querySelector(`[data-field-error="${field}"]`);
    if (input) {
      input.setAttribute("aria-invalid", "true");
      if (!firstInvalid) firstInvalid = input;
    }
    if (errEl) {
      errEl.textContent = msg;
    }
  });
  if (firstInvalid) {
    firstInvalid.focus();
  }
}

/**
 * Progressive fallback for browsers lacking <dialog closedby="any"> (e.g., Safari).
 * Checks pointerdown + pointerup outside the dialog bounding box so text selection
 * drags onto the backdrop do not dismiss the dialog.
 */
export function initDialogLightDismissFallback() {
  if ("closedBy" in HTMLDialogElement.prototype) return;
  const isOutside = (e, dialog) => {
    const r = dialog.getBoundingClientRect();
    return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
  };
  document.querySelectorAll('dialog[closedby="any"]').forEach((dialog) => {
    let pressedOutside = false;
    dialog.addEventListener("pointerdown", (e) => {
      pressedOutside = isOutside(e, dialog);
    });
    dialog.addEventListener("pointerup", (e) => {
      if (pressedOutside && isOutside(e, dialog)) dialog.close();
    });
  });
}
