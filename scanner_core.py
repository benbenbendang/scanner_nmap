import socket
import threading
import psutil
from scapy.all import ARP, Ether, srp, IP, ICMP, sr1, conf
import platform

# Suppress Scapy warnings
conf.verb = 0

class ScannerCore:
    def __init__(self):
        pass

    def get_interfaces(self):
        """
        Get list of network interfaces with their IPv4 addresses.
        Returns a list of dicts: {'name': str, 'ip': str, 'netmask': str}
        """
        interfaces = []
        addrs = psutil.net_if_addrs()
        stats = psutil.net_if_stats()

        for name, addr_list in addrs.items():
            if name in stats and getattr(stats[name], 'isup', False):
                for addr in addr_list:
                    if addr.family == socket.AF_INET: # IPv4
                        interfaces.append({
                            'name': name,
                            'ip': addr.address,
                            'netmask': addr.netmask
                        })
        return interfaces

    def get_network_cidr(self, ip, netmask):
        """
        Calculate CIDR from IP and Netmask (e.g., 192.168.1.5, 255.255.255.0 -> 192.168.1.0/24)
        """
        # Simple string manipulation for common masks, or use ipaddress module
        import ipaddress
        try:
            network = ipaddress.IPv4Network(f"{ip}/{netmask}", strict=False)
            return str(network)
        except Exception:
            return None

    def arp_scan(self, interface_ip, interface_name, progress_callback=None):
        """
        Perform ARP scan on the local network of the given interface.
        """
        # Find the network for this IP
        addrs = psutil.net_if_addrs()
        netmask = None
        for addr in addrs.get(interface_name, []):
            if addr.family == socket.AF_INET and addr.address == interface_ip:
                netmask = addr.netmask
                break
        
        if not netmask:
            return []

        cidr = self.get_network_cidr(interface_ip, netmask)
        if not cidr:
            return []

        # Create ARP packet
        arp = ARP(pdst=cidr)
        ether = Ether(dst="ff:ff:ff:ff:ff:ff")
        packet = ether/arp

        # Send and receive
        try:
            result = srp(packet, timeout=2, verbose=0, iface=interface_name)[0]
        except Exception as e:
            print(f"Error in ARP scan: {e}")
            return []

        devices = []
        total = len(result)
        for i, (sent, received) in enumerate(result):
            devices.append({'ip': received.psrc, 'mac': received.hwsrc})
            if progress_callback:
                progress_callback((i + 1) / total * 50) # First 50% for discovery

        return devices

    def detect_os(self, ip):
        """
        Detect OS based on TTL of ICMP response.
        TTL 64: Linux/Android/Mac
        TTL 128: Windows
        TTL 255: Cisco/Network
        """
        try:
            pkt = IP(dst=ip)/ICMP()
            ans = sr1(pkt, timeout=1, verbose=0)
            if ans:
                ttl = ans.ttl
                if ttl <= 64:
                    return "Linux/Android"
                elif ttl <= 128:
                    return "Windows"
                elif ttl <= 255:
                    return "Network Device"
        except Exception:
            pass
        return "Unknown"

    def scan_ports(self, ip, ports=[21, 22, 80, 443, 445, 3389, 8080]):
        """
        Check if common ports are open using socket.
        """
        open_ports = []
        for port in ports:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(0.5)
                result = sock.connect_ex((ip, port))
                if result == 0:
                    open_ports.append(port)
                sock.close()
            except:
                pass
        return open_ports

    def full_scan(self, interface_ip, interface_name, progress_callback=None):
        """
        Orchestrate the full scan: Discovery -> OS Detect -> Port Scan
        """
        if progress_callback:
            progress_callback(0, "Discovering hosts...")
            
        hosts = self.arp_scan(interface_ip, interface_name, 
                              lambda p: progress_callback(p, "Discovering hosts...") if progress_callback else None)
        
        results = []
        total_hosts = len(hosts)
        
        for i, host in enumerate(hosts):
            ip = host['ip']
            mac = host['mac']
            
            if progress_callback:
                progress_callback(50 + (i / total_hosts * 50), f"Analyzing {ip}...")

            os_type = self.detect_os(ip)
            open_ports = self.scan_ports(ip)
            
            results.append({
                'ip': ip,
                'mac': mac,
                'os': os_type,
                'ports': open_ports
            })
            
        if progress_callback:
            progress_callback(100, "Scan Complete")
            
        return results

if __name__ == "__main__":
    # Test
    scanner = ScannerCore()
    ifaces = scanner.get_interfaces()
    print("Interfaces:", ifaces)
    if ifaces:
        # Pick the first one that looks like a real LAN (often starts with 192 or 10 or 172)
        target_iface = ifaces[0]
        for iface in ifaces:
            if iface['ip'].startswith('192') or iface['ip'].startswith('10'):
                target_iface = iface
                break
        
        print(f"Scanning {target_iface['name']} ({target_iface['ip']})...")
        results = scanner.full_scan(target_iface['ip'], target_iface['name'], lambda p, m: print(f"{p:.1f}% - {m}"))
        for res in results:
            print(res)
