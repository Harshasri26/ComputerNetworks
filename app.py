import tkinter as tk
from tkinter import ttk, messagebox
import threading
import random
import time

# ---------------- Block Rules ----------------
blocked_ips = set()
blocked_ports = set()
blocked_protocols = set()
blocked_domains = set()

# ---------------- GUI Setup ----------------
root = tk.Tk()
root.title("Simulated Firewall with Domains")
root.geometry("1000x600")

# Packet Table
tree = ttk.Treeview(root, columns=("Source", "Destination", "Port", "Protocol", "Domain", "Status"), show="headings")
for col in tree["columns"]:
    tree.heading(col, text=col)
tree.pack(fill=tk.BOTH, expand=True, pady=10)

# Rule Frame
rule_frame = tk.Frame(root)
rule_frame.pack(fill=tk.X, pady=10)

tk.Label(rule_frame, text="Block IP:").grid(row=0, column=0)
ip_entry = tk.Entry(rule_frame)
ip_entry.grid(row=0, column=1)

tk.Label(rule_frame, text="Block Port:").grid(row=1, column=0)
port_entry = tk.Entry(rule_frame)
port_entry.grid(row=1, column=1)

tk.Label(rule_frame, text="Block Protocol (TCP/UDP/HTTP/HTTPS):").grid(row=2, column=0)
proto_entry = tk.Entry(rule_frame)
proto_entry.grid(row=2, column=1)

tk.Label(rule_frame, text="Block Domain:").grid(row=3, column=0)
domain_entry = tk.Entry(rule_frame)
domain_entry.grid(row=3, column=1)

def add_rule():
    ip = ip_entry.get().strip()
    port = port_entry.get().strip()
    proto = proto_entry.get().strip().upper()
    domain = domain_entry.get().strip()
    
    if ip:
        blocked_ips.add(ip)
    if port.isdigit():
        blocked_ports.add(int(port))
    if proto in ["TCP", "UDP", "HTTP", "HTTPS"]:
        blocked_protocols.add(proto)
    if domain:
        blocked_domains.add(domain)
    messagebox.showinfo("Rule Added", "Rule successfully added!")

tk.Button(rule_frame, text="Add Rule", command=add_rule).grid(row=4, column=1, pady=5)

# ---------------- Packet Simulation ----------------
fake_domains = ["google.com", "youtube.com", "example.com", "wikipedia.org", "openai.com"]

def generate_packet():
    src = f"192.168.1.{random.randint(1, 254)}"
    dst = f"192.168.1.{random.randint(1, 254)}"
    proto = random.choice(["TCP", "UDP", "HTTP", "HTTPS"])
    port = 80 if proto == "HTTP" else 443 if proto == "HTTPS" else random.randint(1, 1024)
    domain = random.choice(fake_domains) if proto in ["HTTP", "HTTPS"] else ""
    return src, dst, port, proto, domain

def process_packet(packet):
    src, dst, port, proto, domain = packet
    status = "Accepted"
    # Check blocks
    if src in blocked_ips or dst in blocked_ips:
        status = "Blocked"
    if port in blocked_ports:
        status = "Blocked"
    if proto in blocked_protocols:
        status = "Blocked"
    if domain in blocked_domains:
        status = "Blocked"

    # Insert into table
    tree.insert("", 0, values=(src, dst, port, proto, domain, status),
                tags=("blocked" if status == "Blocked" else "accepted"))
    tree.tag_configure("blocked", background="red")
    tree.tag_configure("accepted", background="green")

stop_event = threading.Event()

def start_simulation():
    stop_event.clear()
    while not stop_event.is_set():
        pkt = generate_packet()
        process_packet(pkt)
        time.sleep(0.5)  # simulate packet arrival

def run_simulation():
    threading.Thread(target=start_simulation, daemon=True).start()
    messagebox.showinfo("Simulation", "Packet simulation started!")

def stop_simulation():
    stop_event.set()
    messagebox.showinfo("Simulation", "Simulation stopped!")

# ---------------- Buttons ----------------
tk.Button(root, text="Start Simulation", command=run_simulation).pack(pady=5)
tk.Button(root, text="Stop Simulation", command=stop_simulation).pack(pady=5)

root.mainloop()