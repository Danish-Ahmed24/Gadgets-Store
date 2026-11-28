"""Single-command launcher for Gadgets Store (Mini E-Commerce Storefront)."""

import uvicorn


def main() -> None:
    print("\n" + "=" * 64)
    print("  Gadgets Store — Mini E-Commerce Storefront")
    print("=" * 64)
    print("  Storefront URL : http://127.0.0.1:8000")
    print("  API Docs       : http://127.0.0.1:8000/docs")
    print("  Demo Account   : alex.tester@gadgets-store.test / Password123")
    print("  Promo Codes    : SAVE10 (10% off) | EXPIRED20 (expired)")
    print("=" * 64 + "\n")
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=False)


if __name__ == "__main__":
    main()
