import subprocess
import time
import sys

def print_banner(title):
    print("\n" + "="*80)
    print(f" {title.center(78)} ")
    print("="*80)

def run_command(cmd, description):
    print_banner(description)
    print(f"Executing: {' '.join(cmd)}\n")
    time.sleep(1)
    
    process = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1
    )
    
    # Live output stream
    for line in process.stdout:
        print(line, end="")
        sys.stdout.flush()
        
    process.wait()
    return process.returncode == 0

def main():
    python_bin = ".venv/bin/python3"
    pytest_bin = ".venv/bin/pytest"
    
    all_success = True
    
    # 1. Simulated Market Order
    cmd1 = [python_bin, "-m", "trading_bot", "--symbol", "BTCUSDT", "--side", "BUY", "--order-type", "MARKET", "--quantity", "0.002", "--simulate"]
    success1 = run_command(cmd1, "Scenario 1: Simulated MARKET BUY Order")
    all_success = all_success and success1
    
    # 2. Simulated Limit Order
    cmd2 = [python_bin, "-m", "trading_bot", "--symbol", "ETHUSDT", "--side", "SELL", "--order-type", "LIMIT", "--quantity", "0.05", "--price", "3450.75", "--simulate"]
    success2 = run_command(cmd2, "Scenario 2: Simulated LIMIT SELL Order")
    all_success = all_success and success2
    
    # 3. Live Market Order (via Mock Server)
    cmd3 = [python_bin, "-m", "trading_bot", "--symbol", "BTCUSDT", "--side", "BUY", "--order-type", "MARKET", "--quantity", "0.001"]
    success3 = run_command(cmd3, "Scenario 3: Live MARKET BUY Order (Routed via Local Mock Server)")
    all_success = all_success and success3

    # 4. Live Limit Order (via Mock Server)
    cmd4 = [python_bin, "-m", "trading_bot", "--symbol", "ETHUSDT", "--side", "SELL", "--order-type", "LIMIT", "--quantity", "0.02", "--price", "3500.5"]
    success4 = run_command(cmd4, "Scenario 4: Live LIMIT SELL Order (Routed via Local Mock Server)")
    all_success = all_success and success4

    # 5. Unit Tests
    cmd5 = [pytest_bin]
    success5 = run_command(cmd5, "Scenario 5: Run Automated Unit Tests (pytest)")
    all_success = all_success and success5

    print_banner("DEMO RUN SUMMARY")
    if all_success:
        print("  [SUCCESS] All order scenarios and unit tests completed successfully!")
    else:
        print("  [FAILURE] Some execution scenarios returned errors. Check logs above.")
    print("="*80 + "\n")

if __name__ == "__main__":
    main()
