#!/usr/bin/env python3
"""
TTS Test Script
===============

Test different text-to-speech methods to find what works.
"""

import subprocess
import os
import sys
from pathlib import Path

def test_macos_say():
    """Test macOS 'say' command"""
    print("🎤 Testing macOS 'say' command...")
    
    test_text = "Hello, this is a test of text to speech."
    output_file = "test_say.wav"
    
    try:
        # Try different 'say' command variations
        commands = [
            # Basic command
            ["say", "-v", "Alex", "-o", output_file, test_text],
            # With rate
            ["say", "-v", "Alex", "-r", "200", "-o", output_file, test_text],
            # With format specification
            ["say", "-v", "Alex", "--file-format=WAVE", "-o", output_file, test_text],
            # Try different voice
            ["say", "-v", "Samantha", "-o", output_file, test_text],
        ]
        
        for i, cmd in enumerate(commands):
            print(f"  Trying command {i+1}: {' '.join(cmd)}")
            try:
                result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                
                if os.path.exists(output_file):
                    file_size = os.path.getsize(output_file)
                    print(f"    ✅ File created: {file_size} bytes")
                    
                    if file_size > 1000:
                        print(f"    🎉 SUCCESS! Audio file created with {file_size} bytes")
                        return output_file
                    else:
                        print(f"    ⚠️ File too small: {file_size} bytes")
                        os.remove(output_file)
                else:
                    print(f"    ❌ No file created")
                    
            except subprocess.TimeoutExpired:
                print(f"    ⏰ Command timed out")
            except Exception as e:
                print(f"    ❌ Error: {str(e)}")
        
        print("  ❌ All 'say' commands failed")
        return None
        
    except Exception as e:
        print(f"❌ Error testing 'say': {str(e)}")
        return None

def test_espeak():
    """Test espeak command"""
    print("\n🎤 Testing espeak...")
    
    test_text = "Hello, this is a test of text to speech."
    output_file = "test_espeak.wav"
    
    try:
        cmd = ["espeak", "-s", "150", "-v", "en", "-w", output_file, test_text]
        print(f"  Running: {' '.join(cmd)}")
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if os.path.exists(output_file):
            file_size = os.path.getsize(output_file)
            print(f"  ✅ File created: {file_size} bytes")
            
            if file_size > 1000:
                print(f"  🎉 SUCCESS! Audio file created with {file_size} bytes")
                return output_file
            else:
                print(f"  ⚠️ File too small: {file_size} bytes")
                os.remove(output_file)
        else:
            print(f"  ❌ No file created")
            
    except FileNotFoundError:
        print("  ❌ espeak not installed")
    except subprocess.TimeoutExpired:
        print("  ⏰ Command timed out")
    except Exception as e:
        print(f"  ❌ Error: {str(e)}")
    
    return None

def test_ffmpeg_tts():
    """Test FFmpeg text-to-speech"""
    print("\n🎤 Testing FFmpeg TTS...")
    
    output_file = "test_ffmpeg.wav"
    
    try:
        # Create a simple audio file with FFmpeg
        cmd = [
            "ffmpeg",
            "-f", "lavfi",
            "-i", "sine=frequency=440:duration=3",
            "-y",
            output_file
        ]
        
        print(f"  Running: {' '.join(cmd)}")
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if os.path.exists(output_file):
            file_size = os.path.getsize(output_file)
            print(f"  ✅ File created: {file_size} bytes")
            return output_file
        else:
            print(f"  ❌ No file created")
            
    except Exception as e:
        print(f"  ❌ Error: {str(e)}")
    
    return None

def test_audio_playback(audio_file):
    """Test if audio file can be played"""
    print(f"\n🔊 Testing audio playback for {audio_file}...")
    
    if not os.path.exists(audio_file):
        print("  ❌ Audio file doesn't exist")
        return False
    
    file_size = os.path.getsize(audio_file)
    print(f"  📁 File size: {file_size} bytes")
    
    if file_size < 1000:
        print("  ⚠️ File too small, likely empty")
        return False
    
    # Try to play with different players
    players = [
        ["afplay", audio_file],  # macOS built-in
        ["play", audio_file],    # SoX
        ["aplay", audio_file],   # Linux
    ]
    
    for player_cmd in players:
        try:
            print(f"  Trying to play with: {player_cmd[0]}")
            result = subprocess.run(player_cmd, capture_output=True, timeout=5)
            print(f"  ✅ Playback successful with {player_cmd[0]}")
            return True
        except FileNotFoundError:
            print(f"  ❌ {player_cmd[0]} not found")
        except subprocess.TimeoutExpired:
            print(f"  ⏰ Playback timed out")
        except Exception as e:
            print(f"  ❌ Error: {str(e)}")
    
    print("  ❌ No working audio player found")
    return False

def main():
    """Main test function"""
    print("🧪 TTS Testing Script")
    print("=" * 40)
    
    # Test different TTS methods
    audio_files = []
    
    # Test macOS say
    say_file = test_macos_say()
    if say_file:
        audio_files.append(say_file)
    
    # Test espeak
    espeak_file = test_espeak()
    if espeak_file:
        audio_files.append(espeak_file)
    
    # Test FFmpeg
    ffmpeg_file = test_ffmpeg_tts()
    if ffmpeg_file:
        audio_files.append(ffmpeg_file)
    
    # Test audio playback
    print("\n" + "=" * 40)
    print("🔊 Audio Playback Tests")
    print("=" * 40)
    
    for audio_file in audio_files:
        test_audio_playback(audio_file)
    
    # Summary
    print("\n" + "=" * 40)
    print("📋 Summary")
    print("=" * 40)
    
    if audio_files:
        print(f"✅ Successfully created {len(audio_files)} audio files:")
        for audio_file in audio_files:
            print(f"  📁 {audio_file}")
        print("\n💡 You can use these files in your demo!")
    else:
        print("❌ No audio files were created successfully")
        print("\n🔧 Troubleshooting suggestions:")
        print("  1. Check if 'say' command works: say 'hello'")
        print("  2. Install espeak: brew install espeak")
        print("  3. Check FFmpeg: ffmpeg -version")

if __name__ == "__main__":
    main()
