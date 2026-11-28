"""Single-command launcher for Gadgets Store (Mini E-Commerce Storefront · SQE Edition)."""

import uvicorn

from backend.bugs_config import get_bug_flags


def main() -> None:
    flags = get_bug_flags()
    active_bugs = [k for k, v in flags.items() if v]
    print("\n" + "=" * 64)
    print("  Gadgets Store — Mini E-Commerce Storefront (SQE Edition)")
    print("=" * 64)
    print("  Storefront URL : http://127.0.0.1:8000")
    print("  API Docs       : http://127.0.0.1:8000/docs")
    print("  Seeded Account : alex.tester@gadgets-store.test / Password123")
    print("  Promo Codes    : SAVE10 (10% off) | EXPIRED20 (expired)")
    print(f"  v1.0 Bug Flags : {len(active_bugs)} active ({', '.join(active_bugs) or 'none'})")
    print("=" * 64 + "\n")
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=False)


if __name__ == "__main__":
    main()
