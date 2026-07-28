import argparse
import sys
from .engine import TTSEngine

def main():
    parser = argparse.ArgumentParser(description="🗣️ Advanced TTS Engine CLI")
    subparsers = parser.add_subparsers(dest="command", help="Commands")

    # Command: SPEAK
    speak_parser = subparsers.add_parser("speak", help="Speak text")
    speak_parser.add_argument("text", type=str, help="Text to say")
    speak_parser.add_argument("--block", action="store_true", help="Block until finished")

    # Command: SAVE
    save_parser = subparsers.add_parser("save", help="Save text to file")
    save_parser.add_argument("filename", type=str, help="Output filename")
    save_parser.add_argument("text", type=str, help="Text to say")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    print("🚀 Initializing TTS Engine...")
    tts = TTSEngine()

    if args.command == "speak":
        print(f"🗣️  Saying: {args.text}")
        tts.speak(args.text, blocking=args.block)
        if not args.block:
            import time
            time.sleep(1) # Keep alive for async startup
        
    elif args.command == "save":
        print(f"💾 Saving to {args.filename}...")
        res = tts.save(args.filename, args.text)
        print(f"✅ Saved ({res.file_path}) using {res.backend_name}")

if __name__ == "__main__":
    main()
