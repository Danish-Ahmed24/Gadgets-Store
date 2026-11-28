/**
 * Slide-over cart drawer controller: item quantities, removal, promo code engine,
 * live subtotal/discount/total calculation.
 */

import { api } from "./api.js";
import { openAuthDialog } from "./auth.js";
import { escapeHtml, showToast, state } from "./state.js";

let onNavigateCheckout = () => {};

const drawer = () => document.getElementById("cart-drawer");

function setCartAlert(message) {
  const el = document.getElementById("cart-alert");
  if (!message) {
    el.hidden = true;
    el.textContent = "";
  } else {
    el.textContent = message;
    el.hidden = false;
  }
}

function setPromoFeedback(message, isError = false) {
  const el = document.getElementById("promo-feedback");
  el.textContent = message || "";
  el.className = `promo-feedback${message ? (isError ? " is-error" : " is-success") : ""}`;
}

export function resetEmptyCartState() {
  state.cart = {
    items: [],
    item_count: 0,
    subtotal_cents: 0,
    subtotal_formatted: "$0.00",
    discount_cents: 0,
    discount_formatted: "$0.00",
    total_cents: 0,
    total_formatted: "$0.00",
    promo: null,
  };
  renderCart();
}

export async function refreshCart() {
  if (!state.user) {
    resetEmptyCartState();
    return;
  }
  try {
    state.cart = await api.getCart();
    renderCart();
  } catch {
    resetEmptyCartState();
  }
}

export function openCartDrawer() {
  if (!state.user) {
    showToast("Sign in to view your shopping cart.");
    openAuthDialog("login");
    return;
  }
  setCartAlert("");
  setPromoFeedback("");
  renderCart();
  const dlg = drawer();
  if (!dlg.open) dlg.showModal();
}

export function closeCartDrawer() {
  const dlg = drawer();
  if (dlg.open) dlg.close();
}

export function renderCart() {
  const badge = document.getElementById("header-cart-count");
  if (badge) badge.textContent = String(state.cart.item_count || 0);

  const container = document.getElementById("cart-items-container");
  const items = state.cart.items || [];

  if (items.length === 0) {
    container.innerHTML = `
      <div class="empty-state" data-testid="cart-empty">
        <h2>Your cart is empty</h2>
        <p>Add precision gadgets from the catalog to get started.</p>
      </div>
    `;
  } else {
    container.innerHTML = `
      <ul class="cart-list">
        ${items
          .map(
            (item) => `
            <li class="cart-item" data-product-id="${item.product_id}" data-testid="cart-item-${item.product_id}">
              <img class="cart-thumb" src="${escapeHtml(item.image_url)}" alt="${escapeHtml(item.name)}">
              <div class="cart-item-info">
                <div class="cart-item-top">
                  <p class="cart-item-name">${escapeHtml(item.name)}</p>
                  <strong class="tabular-nums" data-testid="cart-line-total-${item.product_id}">
                    ${escapeHtml(item.line_total_formatted)}
                  </strong>
                </div>
                <span class="cart-item-meta tabular-nums">
                  ${escapeHtml(item.unit_price_formatted)} each · ${item.stock} in stock
                </span>
                ${
                  item.exceeds_stock
                    ? `<span class="cart-item-warn" data-testid="cart-stock-warn-${item.product_id}">
                        Quantity (${item.quantity}) exceeds available stock (${item.stock})
                       </span>`
                    : ""
                }
                <div class="cart-item-controls">
                  <div class="qty-control">
                    <button type="button" class="qty-dec" data-product-id="${item.product_id}" aria-label="Decrease quantity" data-testid="cart-dec-${item.product_id}">−</button>
                    <input
                      type="text"
                      inputmode="numeric"
                      class="qty-input"
                      value="${item.quantity}"
                      data-product-id="${item.product_id}"
                      aria-label="Quantity for ${escapeHtml(item.name)}"
                      data-testid="cart-qty-input-${item.product_id}"
                    >
                    <button type="button" class="qty-inc" data-product-id="${item.product_id}" aria-label="Increase quantity" data-testid="cart-inc-${item.product_id}">+</button>
                  </div>
                  <button type="button" class="link-btn remove-item-btn" data-product-id="${item.product_id}" data-testid="cart-remove-${item.product_id}">
                    Remove
                  </button>
                </div>
              </div>
            </li>
          `
          )
          .join("")}
      </ul>
    `;

    container.querySelectorAll(".qty-dec").forEach((btn) => {
      btn.addEventListener("click", () => {
        const pid = Number(btn.dataset.productId);
        const item = state.cart.items.find((i) => i.product_id === pid);
        if (item) handleUpdateQuantity(pid, item.quantity - 1);
      });
    });

    container.querySelectorAll(".qty-inc").forEach((btn) => {
      btn.addEventListener("click", () => {
        const pid = Number(btn.dataset.productId);
        const item = state.cart.items.find((i) => i.product_id === pid);
        if (item) handleUpdateQuantity(pid, item.quantity + 1);
      });
    });

    container.querySelectorAll(".qty-input").forEach((input) => {
      input.addEventListener("change", () => {
        const pid = Number(input.dataset.productId);
        const val = Number(input.value.trim());
        if (!Number.isInteger(val)) {
          setCartAlert("Quantity must be a whole number.");
          renderCart();
          return;
        }
        handleUpdateQuantity(pid, val);
      });
    });

    container.querySelectorAll(".remove-item-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        setCartAlert("");
        try {
          state.cart = await api.removeCartItem(Number(btn.dataset.productId));
          renderCart();
        } catch (err) {
          setCartAlert(err.message);
        }
      });
    });
  }

  document.getElementById("cart-subtotal").textContent = state.cart.subtotal_formatted || "$0.00";
  document.getElementById("cart-total").textContent = state.cart.total_formatted || "$0.00";

  const discountRow = document.getElementById("cart-discount-row");
  if (state.cart.promo) {
    discountRow.hidden = false;
    document.getElementById("cart-promo-badge").textContent = state.cart.promo.code;
    document.getElementById("cart-discount").textContent = `-${state.cart.discount_formatted}`;
  } else {
    discountRow.hidden = true;
  }

  const checkoutBtn = document.getElementById("proceed-checkout-btn");
  const clearBtn = document.getElementById("clear-cart-btn");
  checkoutBtn.disabled = items.length === 0;
  clearBtn.disabled = items.length === 0;
}

async function handleUpdateQuantity(productId, newQty) {
  setCartAlert("");
  try {
    state.cart = await api.updateCartItem(productId, newQty);
    renderCart();
  } catch (err) {
    setCartAlert(err.message);
    renderCart();
  }
}

export function initCart(onCheckout) {
  onNavigateCheckout = onCheckout;

  document.getElementById("open-cart-btn").addEventListener("click", openCartDrawer);
  document.getElementById("close-cart-btn").addEventListener("click", closeCartDrawer);

  document.getElementById("promo-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    setCartAlert("");
    setPromoFeedback("");
    const input = document.getElementById("promo-code-input");
    const rawCode = input.value; // Intentionally preserved raw so backend handles/tests trimming (BUG-01)

    try {
      state.cart = await api.applyPromo(rawCode);
      input.value = "";
      renderCart();
      setPromoFeedback(`Applied ${state.cart.promo.code} (${state.cart.promo.description}).`);
    } catch (err) {
      setPromoFeedback(err.message, true);
    }
  });

  document.getElementById("remove-promo-btn").addEventListener("click", async () => {
    setCartAlert("");
    try {
      state.cart = await api.removePromo();
      renderCart();
      setPromoFeedback("Promo code removed.");
    } catch (err) {
      setCartAlert(err.message);
    }
  });

  document.getElementById("clear-cart-btn").addEventListener("click", async () => {
    setCartAlert("");
    try {
      state.cart = await api.clearCart();
      setPromoFeedback("");
      renderCart();
      showToast("Cart cleared.");
    } catch (err) {
      setCartAlert(err.message);
    }
  });

  document.getElementById("proceed-checkout-btn").addEventListener("click", () => {
    if (!state.cart.items || state.cart.items.length === 0) return;
    closeCartDrawer();
    onNavigateCheckout();
  });
}
