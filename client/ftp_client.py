import socket
import os
import sys

# Configuration
SERVER_HOST = '127.0.0.1'
SERVER_PORT = 2121

class FTPClient:
    def __init__(self):
        self.control_socket = None
        self.connected = False

    def connect(self, host, port):
        try:
            self.control_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.control_socket.connect((host, port))
            self.connected = True
            print(self.receive_response()) # Welcome message
        except Exception as e:
            print(f"Connection failed: {e}")
            sys.exit(1)

    def receive_response(self):
        try:
            response = self.control_socket.recv(4096).decode('utf-8')
            return response.strip()
        except:
            return ""

    def send_command(self, cmd, arg=""):
        command = f"{cmd} {arg}".strip() + "\r\n"
        self.control_socket.send(command.encode('utf-8'))
        return self.receive_response()

    def authenticate(self):
        user = input("Username: ")
        print(self.send_command("USER", user))
        password = input("Password: ")
        resp = self.send_command("PASS", password)
        print(resp)
        if "230" in resp: # 230 User logged in
            return True
        return False

    def parse_pasv_response(self, response):
        # Response: 227 Entering Passive Mode (127,0,0,1,123,45)
        try:
            start = response.find('(')
            end = response.find(')')
            nums = response[start+1:end].split(',')
            ip = ".".join(nums[:4])
            port = int(nums[4]) * 256 + int(nums[5])
            return ip, port
        except:
            return None, None

    def get_data_socket(self):
        # 1. Send PASV
        resp = self.send_command("PASV")
        print(resp)
        if "227" not in resp:
            return None
        
        # 2. Parse IP/Port
        ip, port = self.parse_pasv_response(resp)
        if not ip:
            return None

        # 3. Connect to data port
        data_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        data_socket.connect((ip, port))
        return data_socket

    def list_files(self):
        data_socket = self.get_data_socket()
        if not data_socket:
            print("Failed to establish data connection.")
            return

        resp = self.send_command("LIST")
        print(resp) # 150 Here comes...

        data = b""
        while True:
            chunk = data_socket.recv(4096)
            if not chunk:
                break
            data += chunk
        
        print("\n--- Directory Listing ---")
        print(data.decode('utf-8'))
        print("-------------------------")
        data_socket.close()
        print(self.receive_response()) # 226 Directory send OK

    def upload_file(self, local_path):
        if not os.path.exists(local_path):
            print("File not found.")
            return

        filename = os.path.basename(local_path)
        data_socket = self.get_data_socket()
        if not data_socket:
            return

        resp = self.send_command("STOR", filename)
        print(resp)
        
        with open(local_path, 'rb') as f:
            while True:
                chunk = f.read(4096)
                if not chunk:
                    break
                data_socket.send(chunk)
        
        data_socket.close()
        print(self.receive_response()) # 226 Transfer complete

    def download_file(self, filename):
        data_socket = self.get_data_socket()
        if not data_socket:
            return

        resp = self.send_command("RETR", filename)
        print(resp)
        
        if "550" in resp: # File not found
            data_socket.close()
            return

        with open(filename, 'wb') as f:
            while True:
                chunk = data_socket.recv(4096)
                if not chunk:
                    break
                f.write(chunk)
        
        data_socket.close()
        print(self.receive_response())

    def start_shell(self):
        while True:
            cmd = input("fsftp> ").strip().split()
            if not cmd:
                continue
            
            op = cmd[0].upper()
            
            if op == "QUIT":
                print(self.send_command("QUIT"))
                break
            elif op == "LIST" or op == "LS":
                self.list_files()
            elif op == "UPLOAD" or op == "PUT":
                if len(cmd) > 1:
                    self.upload_file(cmd[1])
                else:
                    print("Usage: upload <filename>")
            elif op == "DOWNLOAD" or op == "GET":
                if len(cmd) > 1:
                    self.download_file(cmd[1])
                else:
                    print("Usage: download <filename>")
            elif op == "DELETE" or op == "RM":
                 if len(cmd) > 1:
                    print(self.send_command("DELE", cmd[1]))
                 else:
                    print("Usage: delete <filename>")
            elif op == "RENAME":
                 if len(cmd) > 2:
                    print(self.send_command("RNFR", cmd[1]))
                    print(self.send_command("RNTO", cmd[2]))
                 else:
                    print("Usage: rename <old_name> <new_name>")
            else:
                print("Unknown command. Available: list, upload, download, delete, rename, quit")

if __name__ == "__main__":
    client = FTPClient()
    client.connect(SERVER_HOST, SERVER_PORT)
    if client.authenticate():
        client.start_shell()
