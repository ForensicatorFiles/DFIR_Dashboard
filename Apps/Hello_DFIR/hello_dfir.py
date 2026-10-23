import argparse
import time

def main():
    parser = argparse.ArgumentParser(description="A simulated DFIR tool for testing the dashboard.")
    parser.add_argument("--target", required=True, help="The target file path or artifact to analyze.")
    parser.add_argument("--fast", action="store_true", help="Skip the deep scan simulation.")
    
    args = parser.parse_args()

    print(f"\n[*] Initializing mock analysis on target: {args.target}")
    
    if not args.fast:
        print("[*] Extracting simulated artifacts...")
        time.sleep(1)
        print("[*] Hashing target data...")
        time.sleep(1.5)
        print("[*] Cross-referencing mock IOCs...")
        time.sleep(1)
        
    print("\n[+] Analysis complete. Target data structured successfully.")

if __name__ == "__main__":
    main()