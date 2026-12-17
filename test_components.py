#!/usr/bin/env python3
"""
Test script to verify LibertySTT components
Run this to check if all dependencies are installed correctly
"""
import sys


def test_imports():
    """Test if all required modules can be imported"""
    print("Testing imports...")
    errors = []
    
    modules = [
        ("torch", "PyTorch"),
        ("whisper", "OpenAI Whisper"),
        ("sounddevice", "sounddevice"),
        ("numpy", "NumPy"),
        ("pynput", "pynput"),
        ("PyQt5", "PyQt5"),
        ("scipy", "SciPy"),
        ("pyperclip", "pyperclip"),
    ]
    
    for module, name in modules:
        try:
            __import__(module)
            print(f"  ✓ {name}")
        except ImportError as e:
            print(f"  ✗ {name} - {e}")
            errors.append(name)
    
    if errors:
        print(f"\n❌ Missing modules: {', '.join(errors)}")
        print("Run: pip install -r requirements.txt")
        return False
    else:
        print("\n✓ All modules imported successfully!")
        return True


def test_audio_devices():
    """Test audio input devices"""
    print("\nTesting audio devices...")
    try:
        import sounddevice as sd
        devices = sd.query_devices()
        
        print("\nAvailable input devices:")
        for i, device in enumerate(devices):
            if device['max_input_channels'] > 0:
                print(f"  [{i}] {device['name']} ({device['max_input_channels']} channels)")
        
        print("\n✓ Audio devices detected")
        return True
    except Exception as e:
        print(f"❌ Audio device error: {e}")
        return False


def test_whisper():
    """Test Whisper availability"""
    print("\nTesting Whisper...")
    try:
        import whisper
        print("  Available models:", whisper.available_models())
        print("✓ Whisper is ready")
        print("  Note: Models will be downloaded on first use")
        return True
    except Exception as e:
        print(f"❌ Whisper error: {e}")
        return False


def test_cuda():
    """Test CUDA availability"""
    print("\nTesting CUDA/GPU...")
    try:
        import torch
        if torch.cuda.is_available():
            print(f"  ✓ CUDA available: {torch.cuda.get_device_name(0)}")
            print(f"  GPU will be used for faster transcription")
        else:
            print("  ℹ️  CUDA not available, will use CPU")
            print("  (This is fine, but GPU would be faster)")
        return True
    except Exception as e:
        print(f"❌ CUDA test error: {e}")
        return False


def test_keyboard_control():
    """Test keyboard control"""
    print("\nTesting keyboard control...")
    try:
        from pynput.keyboard import Controller
        kb = Controller()
        print("✓ Keyboard control is available")
        return True
    except Exception as e:
        print(f"❌ Keyboard control error: {e}")
        return False


def main():
    """Run all tests"""
    print("="*60)
    print("🎤 LibertySTT Component Test")
    print("="*60)
    print()
    
    tests = [
        test_imports,
        test_audio_devices,
        test_whisper,
        test_cuda,
        test_keyboard_control,
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"❌ Test failed with exception: {e}")
            results.append(False)
        print()
    
    print("="*60)
    if all(results):
        print("✅ All tests passed!")
        print("You're ready to run LibertySTT!")
        print()
        print("Run: python3 main.py")
    else:
        print("⚠️  Some tests failed")
        print("Please fix the issues above before running LibertySTT")
    print("="*60)
    
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())





