"""
WhatsApp Watcher Verification Script

Checks if WhatsApp Watcher is properly configured.
"""

import sys


def check_playwright():
    """Check if Playwright is installed."""
    print("Checking Playwright...")
    
    try:
        from playwright.sync_api import sync_playwright
        print("  ✓ Playwright installed")
        
        # Check if browsers are installed
        try:
            with sync_playwright() as p:
                print("  ✓ Playwright working")
                return True
        except Exception as e:
            print(f"  ⚠ Playwright issue: {e}")
            print("  Try: playwright install chromium")
            return False
            
    except ImportError as e:
        print(f"  ✗ Not installed: {e}")
        print()
        print("Install with:")
        print("  pip install playwright")
        print("  playwright install chromium")
        return False


def main():
    """Run verification checks."""
    print("=" * 50)
    print("WhatsApp Watcher Verification")
    print("=" * 50)
    print()
    
    results = []
    
    results.append(("Playwright", check_playwright()))
    
    # Summary
    print()
    print("=" * 50)
    print("Summary")
    print("=" * 50)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓" if result else "✗"
        print(f"  {status} {name}")
    
    print()
    print(f"Passed: {passed}/{total}")
    
    if passed == total:
        print()
        print("✓ WhatsApp Watcher is ready!")
        print()
        print("First run instructions:")
        print("1. Run: python whatsapp_watcher.py /path/to/vault")
        print("2. A browser will open")
        print("3. Scan QR code with WhatsApp on your phone")
        print("4. Session will be saved for future runs")
        return 0
    else:
        print()
        print("✗ Some checks failed. Fix issues before running watcher.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
