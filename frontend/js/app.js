/**
 * Application entry point: view router, initial session/catalog hydration,
 * dialog fallback setup, and SQE QA footer controls.
 */

import { api } from "./api.js";
import { initAuth, openAuthDialog, renderAuthHeader } from "./auth.js";
import { initCart, refreshCart, renderCart, resetEmptyCartState } from "./cart.js";
import { initCatalog, loadProducts, resetFilters } from "./catalog.js";
import { initCheckout, renderCheckoutSummary } from "./checkout.js";
import { initOrders, loadOrderHistory, renderOrderConfirmation } from "./orders.js";
import { initDialogLightDismissFallback, showToast, state } from "./state.js";

function navigateTo(viewName) {
  if (viewName === "checkout") {
    if (!state.user) {
      openAuthDialog("login");
      return;
    }
    if (!state.cart.items || state.cart.items.length === 0) {
      showToast("Add at least one item before checking out.", true);
      viewName = "catalog";
    }
  }

  state.activeView = viewName;
  document.querySelectorAll(".view").forEach((section) => {
    section.hidden = section.dataset.view !== viewName;
  });

  document.querySelectorAll(".nav-link").forEach((btn) => {
    btn.classList.toggle("is-active", btn.dataset.nav === viewName);
  });

  if (viewName === "checkout") {
    renderCheckoutSummary();
  } else if (viewName === "orders") {
    loadOrderHistory();
  } else if (viewName === "catalog") {
    loadProducts();
  }
  window.scrollTo({ top: 0, behavior: "instant" });
}

function initQAControls() {
  document.querySelectorAll("[data-reset-state]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const targetState = btn.dataset.resetState;
      btn.disabled = true;
      try {
        const res = await api.resetBaseState(targetState);
        const me = await api.me();
        state.user = me.user;
        renderAuthHeader();
        resetFilters();
        await refreshCart();
        navigateTo("catalog");
        showToast(`Reset to ${res.state}: ${res.description}`);
      } catch (err) {
        showToast(err.message, true);
      } finally {
        btn.disabled = false;
      }
    });
  });
}

async function bootstrap() {
  initDialogLightDismissFallback();

  // Primary navigation
  document.getElementById("brand-home").addEventListener("click", (e) => {
    e.preventDefault();
    navigateTo("catalog");
  });
  document.querySelectorAll("[data-nav]").forEach((btn) => {
    btn.addEventListener("click", () => navigateTo(btn.dataset.nav));
  });

  // Hydrate auth session first (FR-3)
  try {
    const me = await api.me();
    state.user = me.user;
  } catch {
    state.user = null;
  }

  initAuth(async () => {
    if (state.user) {
      await refreshCart();
    } else {
      resetEmptyCartState();
      if (state.activeView === "checkout") navigateTo("catalog");
    }
    if (state.activeView === "orders") await loadOrderHistory();
  });

  initCart(() => navigateTo("checkout"));

  initCheckout({
    onBackToCatalog: () => navigateTo("catalog"),
    onOrderSuccess: async (order) => {
      await refreshCart();
      await loadProducts();
      renderOrderConfirmation(order);
      navigateTo("confirmation");
    },
  });

  initOrders(navigateTo);
  initQAControls();

  await Promise.all([
    initCatalog(() => renderCart()),
    refreshCart(),
  ]);
}

bootstrap();
