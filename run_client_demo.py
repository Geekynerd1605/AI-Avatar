#!/usr/bin/env python3
"""
AI Avatar POC - Complete Demo Runner
====================================

This script runs the complete POC demonstration with enhanced features
for client presentations.
"""

import os
import sys
import time
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def print_banner():
    """Print demo banner"""
    banner = """
    ╔══════════════════════════════════════════════════════════════╗
    ║                    AI AVATAR POC DEMO                        ║
    ║                                                              ║
    ║  🎯 Text-to-Speech Generation                                ║
    ║  👄 Lip-Sync Animation (Wav2Lip)                             ║
    ║  🎬 Video Compositing with Background                        ║
    ║  🚀 Real-time Processing Pipeline                            ║
    ║                                                              ║
    ║  Perfect for Client Demonstrations!                          ║
    ╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)


def run_demo_with_progress():
    """Run demo with progress indicators"""
    print_banner()
    
    # Demo scenarios
    scenarios = [
        {
            "name": "Business Presentation",
            "text": "Welcome to our AI Avatar technology demonstration. This innovative solution can revolutionize how your company creates video content, reducing costs by 90% while maintaining professional quality.",
            "output_dir": "demo_business"
        },
        {
            "name": "Educational Content",
            "text": "Hello students! Today we'll learn about artificial intelligence and how it's transforming the way we create educational content. This technology makes learning more engaging and accessible.",
            "output_dir": "demo_education"
        },
        {
            "name": "Marketing Demo",
            "text": "Introducing the future of video marketing! Our AI Avatar technology creates personalized, professional videos at scale. Perfect for social media, presentations, and customer engagement.",
            "output_dir": "demo_marketing"
        }
    ]
    
    print("🎬 Available Demo Scenarios:")
    print("=" * 50)
    for i, scenario in enumerate(scenarios, 1):
        print(f"{i}. {scenario['name']}")
        print(f"   Text: {scenario['text'][:60]}...")
        print()
    
    # Let user choose or run all
    choice = input("Choose scenario (1-3) or 'all' to run all demos: ").strip().lower()
    
    if choice == 'all':
        scenarios_to_run = scenarios
    elif choice.isdigit() and 1 <= int(choice) <= 3:
        scenarios_to_run = [scenarios[int(choice) - 1]]
    else:
        print("❌ Invalid choice. Running default scenario...")
        scenarios_to_run = [scenarios[0]]
    
    # Run selected scenarios
    for i, scenario in enumerate(scenarios_to_run, 1):
        print(f"\n🎯 Running Scenario {i}: {scenario['name']}")
        print("=" * 60)
        
        # Import and run the demo
        try:
            from poc_demo import AvatarPOC
            
            poc = AvatarPOC(scenario['output_dir'])
            start_time = time.time()
            
            final_video = poc.run_demo(scenario['text'])
            
            end_time = time.time()
            duration = end_time - start_time
            
            print(f"\n✅ Scenario {i} Complete!")
            print(f"⏱️  Processing time: {duration:.1f} seconds")
            print(f"🎬 Output video: {final_video}")
            
            if i < len(scenarios_to_run):
                print("\n" + "⏳ Preparing next scenario..." + "\n")
                time.sleep(2)
                
        except Exception as e:
            logger.error(f"❌ Scenario {i} failed: {str(e)}")
            continue
    
    # Final summary
    print("\n" + "=" * 60)
    print("🎉 ALL DEMOS COMPLETE!")
    print("=" * 60)
    print("📁 Check the following directories for results:")
    for scenario in scenarios_to_run:
        output_dir = Path(scenario['output_dir'])
        if output_dir.exists():
            print(f"  📂 {scenario['output_dir']}/")
            for file in output_dir.glob("*.mp4"):
                print(f"    🎬 {file.name}")
    
    print("\n💡 Client Presentation Tips:")
    print("  • Show the processing pipeline step by step")
    print("  • Highlight the speed and quality")
    print("  • Demonstrate customization options")
    print("  • Discuss scalability and cost benefits")


def interactive_demo():
    """Interactive demo mode"""
    print_banner()
    
    print("🎤 Interactive Demo Mode")
    print("=" * 30)
    
    # Get custom text from user
    print("\nEnter your custom text for the AI Avatar:")
    print("(Press Enter twice when done)")
    
    lines = []
    while True:
        line = input()
        if line == "" and lines:
            break
        lines.append(line)
    
    custom_text = "\n".join(lines).strip()
    
    if not custom_text:
        custom_text = "Hello! This is a custom AI Avatar demonstration created just for you."
    
    print(f"\n📝 Text to process: {custom_text[:100]}...")
    
    # Get output directory
    output_dir = input("\n📁 Output directory name (press Enter for 'custom_demo'): ").strip()
    if not output_dir:
        output_dir = "custom_demo"
    
    # Run demo
    print(f"\n🚀 Starting custom demo...")
    try:
        from poc_demo import AvatarPOC
        
        poc = AvatarPOC(output_dir)
        final_video = poc.run_demo(custom_text)
        
        print(f"\n✅ Custom demo complete!")
        print(f"🎬 Your video: {final_video}")
        
    except Exception as e:
        logger.error(f"❌ Custom demo failed: {str(e)}")


def main():
    """Main function"""
    if len(sys.argv) > 1 and sys.argv[1] == "--interactive":
        interactive_demo()
    else:
        run_demo_with_progress()


if __name__ == "__main__":
    main()
