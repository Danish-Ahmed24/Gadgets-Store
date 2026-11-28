/**
 * Order confirmation receipt & Order History views (FR-18, FR-19).
 */

import { api } from "./api.js";
import { escapeHtml, state } from "./state.js";

let onNavigate = () => {};

function formatDate(isoStr) {
  try {
    return new Date(isoStr).toLocaleString(undefined, {
      year: "numeric",
      month: "short",
      day: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  } catch {
    return isoStr;
  }
}

export function renderOrderConfirmation(order) {
  const el = document.getElementById("confirmation-content");
  if (!order) return;

  el.innerHTML = `
    <div class="confirm-banner">
      <span class="confirm-check" aria-hidden="true">✓</span>
      <div>
        <h1 class="page-title" style="font-size: 1.3rem;">Order Confirmed</h1>
        <p style="margin: 0.2rem 0 0; font-size: 0.9rem; color: var(--signal-green);">
          Order <strong class="tabular-nums" data-testid="confirmed-order-number">${escapeHtml(order.order_number)}</strong>
          placed on ${escapeHtml(formatDate(order.created_at))}. Stock has been reserved.
        </p>
      </div>
    </div>

    <div class="confirm-meta-grid">
      <div>
        <h3>Shipping To</h3>
        <p><strong>${escapeHtml(order.shipping.full_name)}</strong></p>
        <p>${escapeHtml(order.shipping.shipping_address)}</p>
        <p>${escapeHtml(order.shipping.city)}, ${escapeHtml(order.shipping.postal_code)}</p>
        <p class="tabular-nums">Tel: ${escapeHtml(order.shipping.phone)}</p>
      </div>
      <div>
        <h3>Payment</h3>
        <p class="tabular-nums">${escapeHtml(order.payment.card_masked)}</p>
        <p>Status: <strong>${escapeHtml(order.status)}</strong></p>
        ${order.promo_code ? `<p>Promo: <span class="promo-pill">${escapeHtml(order.promo_code)}</span></p>` : ""}
      </div>
    </div>

    <div>
      <h2 class="section-heading">Items Ordered</h2>
      <ul class="summary-items">
        ${order.items
          .map(
            (item) => `
            <li class="summary-item">
              <div>
                <strong>${escapeHtml(item.product_name)}</strong>
                <span class="summary-item-sub tabular-nums">Qty ${item.quantity} × ${escapeHtml(item.unit_price_formatted)}</span>
              </div>
              <span class="tabular-nums">${escapeHtml(item.line_total_formatted)}</span>
            </li>
          `
          )
          .join("")}
      </ul>

      <dl class="totals-list tabular-nums">
        <div class="totals-row">
          <dt>Subtotal</dt>
          <dd>${escapeHtml(order.subtotal_formatted)}</dd>
        </div>
        ${
          order.discount_cents > 0
            ? `<div class="totals-row">
                <dt>Discount (${escapeHtml(order.promo_code || "Promo")})</dt>
                <dd class="text-success">-${escapeHtml(order.discount_formatted)}</dd>
               </div>`
            : ""
        }
        <div class="totals-row">
          <dt>Shipping</dt>
          <dd>Free</dd>
        </div>
        <div class="totals-row totals-grand">
          <dt>Total Paid</dt>
          <dd data-testid="confirmed-order-total">${escapeHtml(order.total_formatted)}</dd>
        </div>
      </dl>
    </div>

    <div class="confirm-actions">
      <button type="button" class="btn btn-primary btn-sm" id="confirm-continue-btn" data-testid="confirm-continue-btn">
        Continue Shopping
      </button>
      <button type="button" class="btn btn-secondary btn-sm" id="confirm-history-btn" data-testid="confirm-history-btn">
        View Order History
      </button>
    </div>
  `;

  document.getElementById("confirm-continue-btn").addEventListener("click", () => onNavigate("catalog"));
  document.getElementById("confirm-history-btn").addEventListener("click", () => onNavigate("orders"));
}

export async function loadOrderHistory() {
  const listEl = document.getElementById("orders-list");
  if (!state.user) {
    listEl.innerHTML = `
      <div class="empty-state">
        <h2>Sign in to view your orders</h2>
        <p>Your past orders and confirmation receipts appear here once signed in.</p>
      </div>
    `;
    return;
  }

  listEl.innerHTML = `<p style="color: var(--text-secondary);">Loading orders…</p>`;
  try {
    const data = await api.listOrders();
    if (!data.orders.length) {
      listEl.innerHTML = `
        <div class="empty-state" data-testid="orders-empty">
          <h2>No orders yet</h2>
          <p>Completed purchases will appear here with full item and pricing breakdowns.</p>
        </div>
      `;
      return;
    }

    listEl.innerHTML = data.orders
      .map(
        (order) => `
        <article class="order-card" data-testid="order-card-${escapeHtml(order.order_number)}">
          <div class="order-card-head">
            <div>
              <span class="order-num tabular-nums">${escapeHtml(order.order_number)}</span>
              <span style="margin-inline-start: 0.65rem; font-size: 0.82rem; color: var(--text-secondary);">
                ${escapeHtml(formatDate(order.created_at))}
              </span>
            </div>
            <div style="display: flex; align-items: center; gap: 0.75rem;">
              <span class="order-status">${escapeHtml(order.status)}</span>
              <strong class="tabular-nums">${escapeHtml(order.total_formatted)}</strong>
            </div>
          </div>

          <ul class="summary-items" style="margin-block-end: 0.5rem; padding-block-end: 0.5rem;">
            ${order.items
              .map(
                (i) => `
                <li class="summary-item">
                  <span>${escapeHtml(i.product_name)} <span style="color: var(--text-secondary);">× ${i.quantity}</span></span>
                  <span class="tabular-nums">${escapeHtml(i.line_total_formatted)}</span>
                </li>
              `
              )
              .join("")}
          </ul>

          <div style="display: flex; flex-wrap: wrap; justify-content: space-between; gap: 0.5rem; font-size: 0.8rem; color: var(--text-secondary);">
            <span>Shipped to ${escapeHtml(order.shipping.full_name)}, ${escapeHtml(order.shipping.city)}</span>
            <span class="tabular-nums">Card ${escapeHtml(order.payment.card_masked)}${order.promo_code ? ` · Promo ${escapeHtml(order.promo_code)}` : ""}</span>
          </div>
        </article>
      `
      )
      .join("");
  } catch (err) {
    listEl.innerHTML = `<div class="inline-alert is-error">${escapeHtml(err.message)}</div>`;
  }
}

export function initOrders(navigateFn) {
  onNavigate = navigateFn;
  document.getElementById("orders-shop-btn").addEventListener("click", () => onNavigate("catalog"));
}
