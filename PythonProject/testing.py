import ipaddress
import socket

Row = 16
Column = 16
print("For the correct execution of the program, disable the VPN, insert enter to continue")
input("> ") #Wait for the user to enter "enter"

# Get the list of IP addresses from the user

# Initialize matrix
matrix = []
#Get the IP addresses from the computer
hostname = socket.gethostname()
ip_address = socket.gethostbyname(hostname)
# Define the subnet and mask
subnet = ipaddress.ip_network(f"{ip_address}/24", strict=False) # A subnet is a group of IP addresses that are routed together.
# Create the object subnet
subnet_obj = ipaddress.ip_network(subnet, strict=False) # A subnet object is an instance of a class that represents this group of IP addresses and provides methods and attributes to work with it.

# Get the first and last IP addresses in the subnet
first_IP = str(subnet_obj[0])
last_IP = str(subnet_obj[-1])

# Create a list of IP addresses using the subnet
ip_addresses = [str(ip) for ip in subnet_obj]

selected_ips = [] #ask yhe user to insert the IP to scan

while True:
    print("Select an IP Address -- separate it using commas: ")
    for i,ip in enumerate(ip_addresses):
        # A for loop for row entries
        for row in range(Row):
            a = []
            # A for loop for column entries
            for column in range(Column):
                a.append(ip)  # Enter the entries row wise
            matrix.append(a)
        # For printing the matrix
        for row in range(Row):
            for column in range(Column):
                print(f"{i+1} . "+matrix[row][column], end=" ")
            print()
    selection = input("> ")
    try:
        selected_ips = [ip_addresses[int(x)-1] for x in selection.split(",")]
        break
    except ValueError:
        print("Invalid selection")