import socket
import threading
import os
import random

# Configuration
HOST = '0.0.0.0'
PORT = 2121
STORAGE_DIR = os.path.join(os.getcwd(), 'server', 'storage')

# Ensure storage directory exists
if not os.path.exists(STORAGE_DIR):
    os.makedirs(STORAGE_DIR)

# User Authentication Data (Mock Database)
USERS = {
    "admin": "admin123",
    "user1": "pass123"
}

class ClientHandler(threading.Thread):
    def __init__(self, conn, addr):
        super().__init__()
        self.conn = conn
        self.addr = addr
        self.username = None
        self.authenticated = False
        self.cwd = STORAGE_DIR
        self.data_socket = None
        self.pasv_mode = False
        self.pasv_ip = None
        self.pasv_port = None
        self.quit = False

    def run(self):
        print(f"[NEW CONNECTION] {self.addr} connected.")
        self.send_response(220, "Welcome to Secure FTP Server")

        while not self.quit:
            try:
                data = self.conn.recv(1024).decode('utf-8').strip()
                if not data:
                    break
                
                print(f"[{self.addr}] Command: {data}")
                self.handle_command(data)
            except ConnectionResetError:
                break
            except Exception as e:
                print(f"[{self.addr}] Error: {e}")
                break

        print(f"[DISCONNECT] {self.addr} disconnected.")
        self.conn.close()
        if self.data_socket:
            self.data_socket.close()

    def send_response(self, code, message):
        response = f"{code} {message}\r\n"
        self.conn.send(response.encode('utf-8'))

    def handle_command(self, data):
        parts = data.split(' ', 1)
        cmd = parts[0].upper()
        arg = parts[1] if len(parts) > 1 else ""

        if cmd == "USER":
            self.cmd_user(arg)
        elif cmd == "PASS":
            self.cmd_pass(arg)
        elif cmd == "QUIT":
            self.cmd_quit()
        elif not self.authenticated:
            self.send_response(530, "Please login with USER and PASS first.")
        elif cmd == "PWD":
            self.cmd_pwd()
        elif cmd == "CWD":
            self.cmd_cwd(arg)
        elif cmd == "PASV":
            self.cmd_pasv()
        elif cmd == "LIST":
            self.cmd_list()
        elif cmd == "RETR":
            self.cmd_retr(arg)
        elif cmd == "STOR":
            self.cmd_stor(arg)
        elif cmd == "DELE":
            self.cmd_dele(arg)
        elif cmd == "RNFR":
            self.cmd_rnfr(arg)
        elif cmd == "RNTO":
            self.cmd_rnto(arg)
        else:
            self.send_response(500, "Unknown command.")

    # --- Authentication Commands ---
    def cmd_user(self, username):
        self.username = username
        self.send_response(331, f"Password required for {username}")

    def cmd_pass(self, password):
        if self.username in USERS and USERS[self.username] == password:
            self.authenticated = True
            self.send_response(230, "User logged in, proceed.")
        else:
            self.send_response(530, "Login incorrect.")

    def cmd_quit(self):
        self.send_response(221, "Goodbye.")
        self.quit = True

    # --- Utility Commands ---
    def cmd_pwd(self):
        # Return relative path from STORAGE_DIR
        rel_path = os.path.relpath(self.cwd, STORAGE_DIR)
        if rel_path == ".":
            rel_path = "/"
        else:
            rel_path = "/" + rel_path.replace("\\", "/")
        self.send_response(257, f"\"{rel_path}\" is current directory.")

    def cmd_cwd(self, path):
        # Basic implementation: only support moving to root or subdirs for now
        # Security: Prevent traversing up out of STORAGE_DIR
        target = os.path.join(self.cwd, path)
        target = os.path.abspath(target)
        
        if target.startswith(STORAGE_DIR) and os.path.isdir(target):
            self.cwd = target
            self.send_response(250, "Directory successfully changed.")
        else:
            self.send_response(550, "Failed to change directory.")

    # --- Data Connection Handlers ---
    def cmd_pasv(self):
        # Create a socket for passive mode data transfer
        self.data_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.data_socket.bind((HOST, 0)) # Bind to random port
        self.data_socket.listen(1)
        port = self.data_socket.getsockname()[1]
        
        # Format IP and Port for PASV response (h1,h2,h3,h4,p1,p2)
        ip = "127.0.0.1".replace('.', ',') 
        p1 = port // 256
        p2 = port % 256
        
        self.send_response(227, f"Entering Passive Mode ({ip},{p1},{p2}).")
        self.pasv_mode = True

    def get_data_conn(self):
        if not self.pasv_mode or not self.data_socket:
            return None
        conn, addr = self.data_socket.accept()
        self.pasv_mode = False # Reset after acceptance
        self.data_socket.close() # Close listening socket (one-time use)
        self.data_socket = None
        return conn

    # --- File Transfer Commands ---
    def cmd_list(self):
        self.send_response(150, "Here comes the directory listing.")
        
        conn = self.get_data_conn()
        if conn:
            files = os.listdir(self.cwd)
            data = "\r\n".join(files) + "\r\n"
            conn.send(data.encode('utf-8'))
            conn.close()
            self.send_response(226, "Directory send OK.")
        else:
            self.send_response(425, "Use PASV or PORT first.")

    def cmd_retr(self, filename):
        file_path = os.path.join(self.cwd, filename)
        if not os.path.isfile(file_path):
            self.send_response(550, "File not found.")
            return

        self.send_response(150, "Opening data connection for file download.")
        conn = self.get_data_conn()
        if conn:
            try:
                with open(file_path, 'rb') as f:
                    while True:
                        bytes_read = f.read(4096)
                        if not bytes_read:
                            break
                        conn.send(bytes_read)
                conn.close()
                self.send_response(226, "Transfer complete.")
            except Exception as e:
                print(f"Error sending file: {e}")
                self.send_response(451, "Requested action aborted: local error in processing.")
        else:
             self.send_response(425, "Use PASV or PORT first.")

    def cmd_stor(self, filename):
        file_path = os.path.join(self.cwd, filename)
        
        self.send_response(150, "Ok to send data.")
        conn = self.get_data_conn()
        if conn:
            try:
                with open(file_path, 'wb') as f:
                    while True:
                        data = conn.recv(4096)
                        if not data:
                            break
                        f.write(data)
                conn.close()
                self.send_response(226, "Transfer complete.")
            except Exception as e:
                print(f"Error writing file: {e}")
                self.send_response(451, "Requested action aborted: local error in processing.")
        else:
             self.send_response(425, "Use PASV or PORT first.")
    
    def cmd_dele(self, filename):
        file_path = os.path.join(self.cwd, filename)
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
                self.send_response(250, "File deleted successfully.")
            except:
                self.send_response(550, "Could not delete file.")
        else:
            self.send_response(550, "File not found.")

    def cmd_rnfr(self, filename):
        self.rename_from = os.path.join(self.cwd, filename)
        if os.path.exists(self.rename_from):
            self.send_response(350, "Ready for RNTO.")
        else:
            self.send_response(550, "File not found.")

    def cmd_rnto(self, filename):
        if hasattr(self, 'rename_from'):
            rename_to = os.path.join(self.cwd, filename)
            try:
                os.rename(self.rename_from, rename_to)
                self.send_response(250, "File renamed successfully.")
            except:
                self.send_response(550, "Rename failed.")
            del self.rename_from
        else:
            self.send_response(503, "Bad sequence of commands.")

def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen()
    print(f"[STARTING] Server is starting on {HOST}:{PORT}")
    print(f"[STORAGE] Serving files from: {STORAGE_DIR}")

    while True:
        conn, addr = server.accept()
        thread = ClientHandler(conn, addr)
        thread.start()
        print(f"[ACTIVE CONNECTIONS] {threading.active_count() - 1}")

if __name__ == "__main__":
    start_server()
