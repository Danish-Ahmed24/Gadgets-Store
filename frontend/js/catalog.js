/**
 * Product catalog controller: search (with case-sensitive toggle), category/price/stock
 * filters, deterministic sorting, and Add-to-Cart actions.
 */

import { api } from "./api.js";
import { openAuthDialog } from "./auth.js";
import { escapeHtml, showToast, state } from "./state.js";

let onCartUpdatedCallback = () => {};

function setFilterError(message) {
  const el = document.getElementById("filter-error");
  if (!message) {
    el.hidden = true;
    el.textContent = "";
  } else {
    el.textContent = message;
    el.hidden = false;
  }
}

export function renderCategoryPills() {
  const strip = document.getElementById("category-pills");
  const allCats = ["All", ...state.categories];
  strip.innerHTML = allCats
    .map((cat) => {
      const active = state.filters.category === cat ? " is-active" : "";
      return `
        <button
          type="button"
          class="category-pill${active}"
          data-category="${escapeHtml(cat)}"
          data-testid="cat-pill-${escapeHtml(cat.toLowerCase().replace(/\s+/g, "-"))}"
          aria-pressed="${state.filters.category === cat}"
        >
          ${escapeHtml(cat)}
        </button>
      `;
    })
    .join("");

  strip.querySelectorAll(".category-pill").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.filters.category = btn.dataset.category;
      renderCategoryPills();
      loadProducts();
    });
  });
}

export function renderProducts() {
  const grid = document.getElementById("product-grid");
  const summary = document.getElementById("catalog-summary");
  const count = state.products.length;
  summary.textContent = `${count} ${count === 1 ? "product" : "products"} shown`;

  if (count === 0) {
    grid.innerHTML = `
      <div class="empty-state" data-testid="empty-catalog">
        <h2>No products match your search or filters</h2>
        <p>Try adjusting your search query, turning off Match Case, or widening the price range.</p>
        <button type="button" class="btn btn-secondary btn-sm" id="empty-reset-btn">Clear all filters</button>
      </div>
    `;
    document.getElementById("empty-reset-btn")?.addEventListener("click", resetFilters);
    return;
  }

  grid.innerHTML = state.products
    .map((p) => {
      const out = p.stock <= 0;
      const catSlug = p.category.toLowerCase().replace(/\s+/g, "-");
      return `
        <article class="product-card" data-product-id="${p.id}" data-testid="product-card-${p.id}">
          <img src="${escapeHtml(p.image_url)}" alt="${escapeHtml(p.name)}" loading="lazy">
          <header>
            <div class="product-meta-row">
              <span class="product-cat cat-${escapeHtml(catSlug)}">${escapeHtml(p.category)}</span>
              <span class="stock-badge ${p.stock_status}" data-testid="stock-badge-${p.id}">
                ${escapeHtml(p.stock_label)}
              </span>
            </div>
            <h2 class="product-title">${escapeHtml(p.name)}</h2>
          </header>
          <p class="product-desc">${escapeHtml(p.description)}</p>
          <footer>
            <span class="product-price tabular-nums" data-testid="price-${p.id}">${escapeHtml(p.price_formatted)}</span>
            <div class="card-actions">
              <label for="qty-${p.id}" class="visually-hidden">Quantity for ${escapeHtml(p.name)}</label>
              <input
                type="text"
                inputmode="numeric"
                id="qty-${p.id}"
                class="qty-mini"
                value="1"
                ${out ? "disabled" : ""}
                data-testid="add-qty-${p.id}"
              >
              <button
                type="button"
                class="btn btn-primary btn-sm add-to-cart-btn"
                data-product-id="${p.id}"
                ${out ? "disabled" : ""}
                data-testid="add-to-cart-${p.id}"
              >
                ${out ? "Out of Stock" : "Add to Cart"}
              </button>
            </div>
          </footer>
        </article>
      `;
    })
    .join("");

  grid.querySelectorAll(".add-to-cart-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      if (!state.user) {
        showToast("Please sign in to add items to your cart.");
        openAuthDialog("login");
        return;
      }

      const productId = Number(btn.dataset.productId);
      const qtyInput = document.getElementById(`qty-${productId}`);
      const rawQty = qtyInput ? qtyInput.value.trim() : "1";
      const parsedQty = Number(rawQty);

      if (!Number.isInteger(parsedQty)) {
        showToast("Quantity must be a whole number.", true);
        return;
      }

      btn.disabled = true;
      try {
        const cart = await api.addCartItem(productId, parsedQty);
        state.cart = cart;
        onCartUpdatedCallback();
        showToast("Added to cart.");
      } catch (err) {
        showToast(err.message, true);
      } finally {
        btn.disabled = false;
      }
    });
  });
}

function syncFilterInputsFromState() {
  document.getElementById("search-input").value = state.filters.q;
  document.getElementById("case-sensitive-toggle").checked = state.filters.case_sensitive;
  document.getElementById("min-price").value = state.filters.min_price;
  document.getElementById("max-price").value = state.filters.max_price;
  document.getElementById("in-stock-toggle").checked = state.filters.in_stock_only;
  document.getElementById("sort-select").value = state.filters.sort;
}

export function resetFilters() {
  state.filters = {
    q: "",
    case_sensitive: false,
    category: "All",
    min_price: "",
    max_price: "",
    in_stock_only: false,
    sort: "featured",
  };
  syncFilterInputsFromState();
  renderCategoryPills();
  setFilterError("");
  loadProducts();
}

export async function loadProducts() {
  setFilterError("");
  const params = {
    q: state.filters.q,
    case_sensitive: state.filters.case_sensitive,
    category: state.filters.category === "All" ? "" : state.filters.category,
    in_stock_only: state.filters.in_stock_only,
    sort: state.filters.sort,
  };

  if (state.filters.min_price !== "") {
    const val = Number(state.filters.min_price);
    if (Number.isNaN(val)) {
      setFilterError("Minimum price must be a valid number.");
      return;
    }
    params.min_price = val;
  }
  if (state.filters.max_price !== "") {
    const val = Number(state.filters.max_price);
    if (Number.isNaN(val)) {
      setFilterError("Maximum price must be a valid number.");
      return;
    }
    params.max_price = val;
  }

  try {
    const data = await api.listProducts(params);
    state.products = data.products;
    renderProducts();
  } catch (err) {
    setFilterError(err.message);
  }
}

export async function initCatalog(onCartUpdated) {
  onCartUpdatedCallback = onCartUpdated;

  const catData = await api.listCategories();
  state.categories = catData.categories;
  renderCategoryPills();

  const form = document.getElementById("filter-form");
  form.addEventListener("submit", (e) => {
    e.preventDefault();
    state.filters.q = document.getElementById("search-input").value;
    state.filters.case_sensitive = document.getElementById("case-sensitive-toggle").checked;
    state.filters.min_price = document.getElementById("min-price").value.trim();
    state.filters.max_price = document.getElementById("max-price").value.trim();
    state.filters.in_stock_only = document.getElementById("in-stock-toggle").checked;
    state.filters.sort = document.getElementById("sort-select").value;
    loadProducts();
  });

  // Live toggle responsiveness for checkboxes & sort
  document.getElementById("case-sensitive-toggle").addEventListener("change", (e) => {
    state.filters.case_sensitive = e.target.checked;
    state.filters.q = document.getElementById("search-input").value;
    loadProducts();
  });
  document.getElementById("in-stock-toggle").addEventListener("change", (e) => {
    state.filters.in_stock_only = e.target.checked;
    loadProducts();
  });
  document.getElementById("sort-select").addEventListener("change", (e) => {
    state.filters.sort = e.target.value;
    loadProducts();
  });
  document.getElementById("reset-filters-btn").addEventListener("click", resetFilters);

  // Wire Paperpillar spotlight quick-category tiles
  document.querySelectorAll("[data-quick-category]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.filters.category = btn.dataset.quickCategory;
      renderCategoryPills();
      loadProducts();
      document.getElementById("catalog-grid-section")?.scrollIntoView({ behavior: "smooth" });
    });
  });

  await loadProducts();
}
