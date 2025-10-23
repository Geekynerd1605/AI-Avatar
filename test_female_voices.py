#!/usr/bin/env python3
"""
Female Voice Test Script
========================

Test different female voices to find the best one for your avatar.
"""

import subprocess
import os
from pathlib import Path

def test_female_voices():
    """Test different female voices"""
    print("🎤 Testing Female Voices for AI Avatar")
    print("=" * 50)
    
    test_text = "Hello! I'm Sarah, your AI Avatar. I can speak any text you provide."
    
    # List of female voices to test
    female_voices = [
        ("en+f3", "Female voice 3 (highest pitch)"),
        ("en+f2", "Female voice 2 (medium pitch)"),
        ("en+f1", "Female voice 1 (lower pitch)"),
        ("en-us+f3", "US Female voice 3"),
        ("en-us+f2", "US Female voice 2"),
        ("en-us+f1", "US Female voice 1"),
        ("en-gb+f3", "British Female voice 3"),
        ("en-gb+f2", "British Female voice 2"),
        ("en-gb+f1", "British Female voice 1"),
    ]
    
    successful_voices = []
    
    for voice_code, voice_name in female_voices:
        print(f"\n🎤 Testing: {voice_name}")
        print(f"   Voice code: {voice_code}")
        
        output_file = f"test_{voice_code.replace('+', '_')}.wav"
        
        try:
            cmd = [
                "espeak",
                "-s", "150",  # Speed
                "-v", voice_code,
                "-w", output_file,
                test_text
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if os.path.exists(output_file):
                file_size = os.path.getsize(output_file)
                print(f"   ✅ File created: {file_size} bytes")
                
                if file_size > 1000:
                    successful_voices.append((voice_code, voice_name, output_file))
                    print(f"   🎉 SUCCESS! Voice works")
                    
                    # Play the audio for testing
                    try:
                        print(f"   🔊 Playing audio...")
                        subprocess.run(["afplay", output_file], timeout=5)
                        print(f"   ✅ Audio played successfully")
                    except Exception as e:
                        print(f"   ⚠️ Could not play audio: {str(e)}")
                else:
                    print(f"   ⚠️ File too small: {file_size} bytes")
                    os.remove(output_file)
            else:
                print(f"   ❌ No file created")
                
        except subprocess.TimeoutExpired:
            print(f"   ⏰ Command timed out")
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")
    
    # Summary
    print("\n" + "=" * 50)
    print("📋 Summary")
    print("=" * 50)
    
    if successful_voices:
        print(f"✅ Found {len(successful_voices)} working female voices:")
        for voice_code, voice_name, output_file in successful_voices:
            print(f"  🎤 {voice_name} ({voice_code})")
            print(f"     File: {output_file}")
        
        print(f"\n💡 Recommended voices (in order of preference):")
        for i, (voice_code, voice_name, _) in enumerate(successful_voices[:3], 1):
            print(f"  {i}. {voice_name} ({voice_code})")
        
        print(f"\n🎯 To use a specific voice in your demo:")
        print(f"   Edit human_avatar_demo_fixed.py")
        print(f"   Change the voice_code in the female_voices list")
        
    else:
        print("❌ No female voices worked")
        print("\n🔧 Troubleshooting:")
        print("  1. Check espeak installation: brew install espeak")
        print("  2. Check available voices: espeak --voices")
        print("  3. Try basic test: espeak -v en+f3 'hello'")

def list_all_voices():
    """List all available voices"""
    print("\n🎤 All Available Voices")
    print("=" * 30)
    
    try:
        result = subprocess.run(["espeak", "--voices"], capture_output=True, text=True)
        print(result.stdout)
    except Exception as e:
        print(f"❌ Could not list voices: {str(e)}")

def main():
    """Main function"""
    test_female_voices()
    
    # Ask if user wants to see all voices
    response = input("\nWould you like to see all available voices? (y/n): ").strip().lower()
    if response == 'y':
        list_all_voices()

if __name__ == "__main__":
    main()
