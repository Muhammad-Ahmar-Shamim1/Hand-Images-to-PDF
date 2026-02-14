"""
Script to add Poppler to PATH temporarily and verify installation.
"""

import os
import sys
import subprocess

def setup_poppler_path():
    """Add Poppler to PATH for this session."""
    
    # Possible Poppler locations
    poppler_paths = [
        r"C:\download\poppler-windows-25.12.0-0\Library\bin",
        r"C:\download\poppler-windows-25.12.0-0\bin",
        r"C:\Users\PC\Downloads\poppler-windows-25.12.0-0\Library\bin",
        r"C:\Users\PC\Downloads\poppler-windows-25.12.0-0\bin",
        r"C:\poppler\Library\bin",
        r"C:\poppler\bin",
    ]
    
    # Find the correct path
    poppler_bin = None
    for path in poppler_paths:
        pdfinfo_exe = os.path.join(path, "pdfinfo.exe")
        if os.path.exists(pdfinfo_exe):
            poppler_bin = path
            print(f"✓ Found Poppler at: {path}")
            break
    
    if not poppler_bin:
        print("✗ Poppler not found in expected locations:")
        for path in poppler_paths:
            print(f"  - {path}")
        print("\nPlease verify Poppler installation location.")
        return None
    
    # Add to PATH for this session
    if poppler_bin not in os.environ['PATH']:
        os.environ['PATH'] = poppler_bin + os.pathsep + os.environ['PATH']
        print(f"✓ Added Poppler to PATH for this session")
    
    return poppler_bin

def verify_tesseract():
    """Verify Tesseract installation."""
    try:
        result = subprocess.run(
            ["tesseract", "--version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            version = result.stdout.split('\n')[0]
            print(f"✓ Tesseract found: {version}")
            return True
        else:
            print("✗ Tesseract not working properly")
            return False
    except FileNotFoundError:
        print("✗ Tesseract not found in PATH")
        print("  Install from: https://github.com/UB-Mannheim/tesseract/wiki")
        return False
    except Exception as e:
        print(f"✗ Error checking Tesseract: {e}")
        return False

def verify_poppler():
    """Verify Poppler installation."""
    try:
        result = subprocess.run(
            ["pdfinfo", "-v"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0 or "pdfinfo version" in result.stderr.lower():
            version_line = result.stderr.split('\n')[0] if result.stderr else "Unknown version"
            print(f"✓ Poppler found: {version_line}")
            return True
        else:
            print("✗ Poppler not working properly")
            return False
    except FileNotFoundError:
        print("✗ Poppler not found in PATH")
        return False
    except Exception as e:
        print(f"✗ Error checking Poppler: {e}")
        return False

if __name__ == "__main__":
    print("=" * 70)
    print("System Dependencies Check")
    print("=" * 70)
    print()
    
    # Check Tesseract
    print("1. Checking Tesseract OCR...")
    tesseract_ok = verify_tesseract()
    print()
    
    # Setup and check Poppler
    print("2. Setting up Poppler...")
    poppler_path = setup_poppler_path()
    print()
    
    print("3. Checking Poppler...")
    poppler_ok = verify_poppler()
    print()
    
    # Summary
    print("=" * 70)
    print("Summary")
    print("=" * 70)
    print(f"Tesseract: {'✓ Ready' if tesseract_ok else '✗ Not Ready'}")
    print(f"Poppler:   {'✓ Ready' if poppler_ok else '✗ Not Ready'}")
    print()
    
    if tesseract_ok and poppler_ok:
        print("🎉 All dependencies are ready!")
        print("You can now run: python test_extraction.py")
        if poppler_path:
            print(f"\nNote: Poppler path for this session: {poppler_path}")
            print("To make permanent, add this to your system PATH.")
    else:
        print("⚠️  Some dependencies are missing. Please install them first.")
    
    print("=" * 70)
