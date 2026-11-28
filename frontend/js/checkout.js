/**
 * Checkout controller: renders live order summary, submits shipping/payment payload,
 * displays field-level validation errors, and handles order confirmation handoff.
 */

import { api } from "./api.js";
import { applyFieldErrors, clearFormErrors, escapeHtml, showToast, state } from "./state.js";

let onOrderSuccess = () => {};
let onBackToCatalog = () => {};

function setCheckoutAlert(message) {
  const el = document.getElementById("checkout-form-alert");
  if (!message) {
    el.hidden = true;
    el.textContent = "";
  } else {
    el.textContent = message;
    el.hidden = false;
  }
}

export function renderCheckoutSummary() {
  const list = document.getElementById("checkout-items-list");
  const items = state.cart.items || [];

  list.innerHTML = items
    .map(
      (item) => `
      <li class="summary-item">
        <div>
          <strong>${escapeHtml(item.name)}</strong>
          <span class="summary-item-sub tabular-nums">Qty ${item.quantity} × ${escapeHtml(item.unit_price_formatted)}</span>
        </div>
        <span class="tabular-nums">${escapeHtml(item.line_total_formatted)}</span>
      </li>
    `
    )
    .join("");

  document.getElementById("co-subtotal").textContent = state.cart.subtotal_formatted || "$0.00";
  document.getElementById("co-total").textContent = state.cart.total_formatted || "$0.00";

  const discRow = document.getElementById("co-discount-row");
  if (state.cart.promo) {
    discRow.hidden = false;
    document.getElementById("co-promo-tag").textContent = state.cart.promo.code;
    document.getElementById("co-discount").textContent = `-${state.cart.discount_formatted}`;
  } else {
    discRow.hidden = true;
  }

  const payBtn = document.getElementById("place-order-btn");
  payBtn.textContent = `Place Order · ${state.cart.total_formatted || "$0.00"}`;

  // Pre-fill full name from authenticated profile if field is empty
  const nameInput = document.getElementById("co-full-name");
  if (state.user && nameInput && !nameInput.value.trim()) {
    nameInput.value = state.user.name;
  }
}

export function initCheckout(callbacks) {
  onOrderSuccess = callbacks.onOrderSuccess;
  onBackToCatalog = callbacks.onBackToCatalog;

  document.getElementById("back-to-catalog-btn").addEventListener("click", () => {
    onBackToCatalog();
  });

  const form = document.getElementById("checkout-form");

  // Clear field errors on user edit
  form.addEventListener("input", (e) => {
    const target = e.target;
    if (target.getAttribute("aria-invalid") === "true") {
      target.setAttribute("aria-invalid", "false");
      const errEl = form.querySelector(`[data-field-error="${target.name}"]`);
      if (errEl) errEl.textContent = "";
    }
  });

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    clearFormErrors(form);
    setCheckoutAlert("");

    const submitBtn = document.getElementById("place-order-btn");
    submitBtn.disabled = true;

    try {
      const fd = new FormData(form);
      const payload = {
        full_name: String(fd.get("full_name") || ""),
        shipping_address: String(fd.get("shipping_address") || ""),
        city: String(fd.get("city") || ""),
        postal_code: String(fd.get("postal_code") || ""),
        phone: String(fd.get("phone") || ""),
        card_number: String(fd.get("card_number") || ""),
        card_expiry: String(fd.get("card_expiry") || ""),
        card_cvv: String(fd.get("card_cvv") || ""),
      };

      const order = await api.createOrder(payload);
      form.reset();
      state.lastOrder = order;
      showToast(`Order ${order.order_number} confirmed!`);
      await onOrderSuccess(order);
    } catch (err) {
      if (Object.keys(err.fieldErrors || {}).length) {
        applyFieldErrors(form, err.fieldErrors);
        setCheckoutAlert("Please fix the highlighted fields before placing your order.");
      } else {
        setCheckoutAlert(err.message);
      }
    } finally {
      submitBtn.disabled = false;
    }
  });
}
