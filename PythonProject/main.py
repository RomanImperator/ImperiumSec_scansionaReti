import ipaddress
import socket
from concurrent.futures import ThreadPoolExecutor, as_completed
from scapy.all import ARP, Ether, srp  # Needed scapy library


def get_mac(ip):  # Function that retrieves the MAC address
    try:
        arp_request = ARP(pdst=ip)
        broadcast = Ether(dst="ff:ff:ff:ff:ff:ff")  # Create Ethernet frame
        arp_request_broadcast = broadcast / arp_request  # Send ARP request as a broadcast packet
        answered = srp(arp_request_broadcast, timeout=2, verbose=False)[0]
        for sent, received in answered:
            return received.hwsrc  # Contains the MAC address of the responding device
    except Exception:
        return None

def get_device_type(mac):
    if not mac:
        return "Unknown (MAC not found)"
    try:
        # Perform OUI lookup.
        url = f"https://api.macvendors.com/{mac}"
        import requests
        response = requests.get(url, timeout=5)
        return response.text
    except:
        return "Unknown (OUI lookup failed)"

def display_logo():
    logo = r"""
 _____                          _                 _____           
|_   _|                        (_)               /  ___|          
  | | _ __ ___  _ __   ___ _ __ _ _   _ _ __ ___ \ `--.  ___  ___ 
  | || '_ ` _ \| '_ \ / _ \ '__| | | | | '_ ` _ \ `--. \/ _ \/ __|
 _| || | | | | | |_) |  __/ |  | | |_| | | | | | /\__/ /  __/ (__ 
 \___/_| |_| |_| .__/ \___|_|  |_|\__,_|_| |_| |_\____/ \___|\___|
               | |                                                
               |_|                                                
"""
    print(logo)
    print("Welcome to ImperiumSec")


def scan_port(ip, port, timeout=1):
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(timeout)
            if s.connect_ex((ip, port)) == 0:
                return (ip, port)
    except Exception:
        pass
    return None


def threadPool(ips, port_range, num_threads=10):
    open_ports = []
    with ThreadPoolExecutor(max_workers=num_threads) as executor:
        futures = [
            executor.submit(scan_port, ip, port)
            for ip in ips
            for port in range(port_range[0], port_range[1] + 1)
        ]
        for future in as_completed(futures):
            result = future.result()
            if result:
                open_ports.append(result)
    return open_ports


def get_valid_number(prompt, min_value, max_value):
    while True:
        try:
            value = int(input(prompt))
            if min_value <= value <= max_value:
                return value
            else:
                print(f"Please enter a number between {min_value} and {max_value}.")
        except ValueError:
            print("Invalid input. Please enter a number.")


def scan_subnet(subnet, port_range, num_threads):
    ips = [str(ip) for ip in subnet]
    print(f"Scanning {len(ips)} IPs in subnet {subnet} from port {port_range[0]} to {port_range[1]}...")
    return threadPool(ips, port_range, num_threads)

def save_results(results):
    if not results:
        print("No results found.")
        return

    filename = input("Please enter the filename to save the results to (es: results.txt): ")

    try:
        with open(filename, "w") as f:
            for ip, port in results:
                if ip in selected_ips:
                    f.write(f"\n{ip} : {port}")
        print(f"Results saved to {filename}")
    except Exception as e:
        print(f"Something went wrong. {e}")

if __name__ == "__main__":
    display_logo()
    print("Starting the network scan...")
    input("For the correct execution of the program, disable the VPN. Press Enter to continue...")

    # Gets the PC's IP
    hostname = socket.gethostname()
    ip_address = socket.gethostbyname(hostname)
    subnet = ipaddress.ip_network(f"{ip_address}/24", strict=False)

    start_port = get_valid_number("Enter the start port: ", 1, 65535)
    end_port = get_valid_number("Enter the end port: ", start_port, 65535)
    port_range = (start_port, end_port)

    num_threads = get_valid_number("Enter the number of threads: ", 1, 100)

    # Scan the entire subnet
    results = scan_subnet(subnet, port_range, num_threads)

    # Ask how many IPs to display
    counter_ip = get_valid_number("How many IPs would you like to scan? -- 0 = ALL: ", 0, 256)

    # Select IPs to scan
    if counter_ip == 0:
        selected_ips = [str(ip) for ip in subnet]
    else:
        selected_ips = []
        for _ in range(counter_ip):
            while True:
                choice = input(f"Enter an IP address from subnet {subnet}: ").strip()
                if choice in [str(ip) for ip in subnet]:
                    selected_ips.append(choice)
                    break
                else:
                    print("Invalid IP address. Please enter a valid one.")

    wantToSave=bool(input("Would you like to save the results -- True or False? : "))

    # Filter results for selected IPs
    if results:
        print("\nOpen ports found:")
        for ip, port in results:
            if ip in selected_ips:
                print(f"{ip} : {port}")
        if wantToSave == True:
            save_results(results)
    else:
        print("\nNo open ports found.")