/**
 * Authentication controller: Sign In / Create Account dialog, Logout, header state.
 */

import { api } from "./api.js";
import { applyFieldErrors, clearFormErrors, escapeHtml, showToast, state } from "./state.js";

let onAuthChangedCallback = () => {};

const dialog = () => document.getElementById("auth-dialog");
const loginForm = () => document.getElementById("login-form");
const signupForm = () => document.getElementById("signup-form");
const authErrorEl = () => document.getElementById("auth-error");

function setAlert(message) {
  const el = authErrorEl();
  if (!message) {
    el.hidden = true;
    el.textContent = "";
  } else {
    el.textContent = message;
    el.hidden = false;
  }
}

export function openAuthDialog(mode = "login") {
  switchAuthTab(mode);
  setAlert("");
  clearFormErrors(loginForm());
  clearFormErrors(signupForm());
  const dlg = dialog();
  if (!dlg.open) dlg.showModal();
  const focusTarget = mode === "signup"
    ? document.getElementById("signup-name")
    : document.getElementById("login-email");
  focusTarget?.focus();
}

function switchAuthTab(mode) {
  const isSignup = mode === "signup";
  document.getElementById("auth-dialog-title").textContent = isSignup ? "Create account" : "Sign in";
  document.getElementById("tab-login").classList.toggle("is-active", !isSignup);
  document.getElementById("tab-login").setAttribute("aria-selected", String(!isSignup));
  document.getElementById("tab-signup").classList.toggle("is-active", isSignup);
  document.getElementById("tab-signup").setAttribute("aria-selected", String(isSignup));
  loginForm().hidden = isSignup;
  signupForm().hidden = !isSignup;
  setAlert("");
}

export function renderAuthHeader() {
  const container = document.getElementById("auth-controls");
  if (!state.user) {
    container.innerHTML = `
      <button type="button" class="btn btn-ghost btn-sm" id="open-login-btn" data-testid="header-login-btn">Sign in</button>
      <button type="button" class="btn btn-primary btn-sm" id="open-signup-btn" data-testid="header-signup-btn">Create account</button>
    `;
    document.getElementById("open-login-btn").addEventListener("click", () => openAuthDialog("login"));
    document.getElementById("open-signup-btn").addEventListener("click", () => openAuthDialog("signup"));
  } else {
    container.innerHTML = `
      <span class="user-pill" data-testid="user-greeting">
        Signed in as <strong>${escapeHtml(state.user.name)}</strong>
      </span>
      <button type="button" class="btn btn-ghost btn-sm" id="logout-btn" data-testid="logout-btn">Sign out</button>
    `;
    document.getElementById("logout-btn").addEventListener("click", handleLogout);
  }
}

async function handleLogout() {
  try {
    await api.logout();
    state.user = null;
    renderAuthHeader();
    showToast("Signed out.");
    await onAuthChangedCallback();
  } catch (err) {
    showToast(err.message, true);
  }
}

export function initAuth(onAuthChanged) {
  onAuthChangedCallback = onAuthChanged;

  document.getElementById("close-auth-btn").addEventListener("click", () => dialog().close());
  document.getElementById("tab-login").addEventListener("click", () => switchAuthTab("login"));
  document.getElementById("tab-signup").addEventListener("click", () => switchAuthTab("signup"));

  // Accessible Show/Hide password buttons
  document.querySelectorAll(".password-toggle").forEach((btn) => {
    btn.addEventListener("click", () => {
      const input = document.getElementById(btn.dataset.toggleTarget);
      if (!input) return;
      const showing = input.type === "text";
      input.type = showing ? "password" : "text";
      btn.setAttribute("aria-pressed", String(!showing));
      btn.textContent = showing ? "Show" : "Hide";
    });
  });

  // Quick-fill seeded test user
  document.getElementById("fill-demo-user-btn").addEventListener("click", () => {
    document.getElementById("login-email").value = "alex.tester@gadgets-store.test";
    document.getElementById("login-password").value = "Password123";
  });

  // Clear field error on input
  [loginForm(), signupForm()].forEach((form) => {
    form.addEventListener("input", (e) => {
      const target = e.target;
      if (target.getAttribute("aria-invalid") === "true") {
        target.setAttribute("aria-invalid", "false");
        const errEl = form.querySelector(`[data-field-error="${target.name}"]`);
        if (errEl) errEl.textContent = "";
      }
    });
  });

  loginForm().addEventListener("submit", async (e) => {
    e.preventDefault();
    const form = e.currentTarget;
    clearFormErrors(form);
    setAlert("");

    const submitBtn = form.querySelector('button[type="submit"]');
    submitBtn.disabled = true;
    try {
      const fd = new FormData(form);
      const data = await api.login({
        email: String(fd.get("email") || ""),
        password: String(fd.get("password") || ""),
      });
      state.user = data.user;
      dialog().close();
      form.reset();
      renderAuthHeader();
      showToast(`Welcome back, ${data.user.name}.`);
      await onAuthChangedCallback();
    } catch (err) {
      if (Object.keys(err.fieldErrors || {}).length) {
        applyFieldErrors(form, err.fieldErrors);
      } else {
        setAlert(err.message);
      }
    } finally {
      submitBtn.disabled = false;
    }
  });

  signupForm().addEventListener("submit", async (e) => {
    e.preventDefault();
    const form = e.currentTarget;
    clearFormErrors(form);
    setAlert("");

    const submitBtn = form.querySelector('button[type="submit"]');
    submitBtn.disabled = true;
    try {
      const fd = new FormData(form);
      const data = await api.signup({
        name: String(fd.get("name") || ""),
        email: String(fd.get("email") || ""),
        password: String(fd.get("password") || ""),
      });
      state.user = data.user;
      dialog().close();
      form.reset();
      renderAuthHeader();
      showToast(`Account created. Welcome, ${data.user.name}.`);
      await onAuthChangedCallback();
    } catch (err) {
      if (Object.keys(err.fieldErrors || {}).length) {
        applyFieldErrors(form, err.fieldErrors);
      } else {
        setAlert(err.message);
      }
    } finally {
      submitBtn.disabled = false;
    }
  });

  renderAuthHeader();
}
