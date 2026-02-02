import socket
import os
import time

HOST = '127.0.0.1'
PORT = 2121
USER = 'admin'
PASS = 'admin123'

def run_test():
    print("--- Starting Automated Test ---")
    
    # Create valid dummy file
    with open("test_upload.txt", "w") as f:
        f.write("This is a test file for FTP.")

    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect((HOST, PORT))
    print(s.recv(1024).decode()) # Welcome

    s.send(f"USER {USER}\r\n".encode())
    print(s.recv(1024).decode()) # Password required

    s.send(f"PASS {PASS}\r\n".encode())
    resp = s.recv(1024).decode()
    print(resp)
    if "230" not in resp:
        print("Login failed")
        return

    # Upload
    print("Testing Upload...")
    s.send("PASV\r\n".encode())
    pasv_resp = s.recv(1024).decode()
    print(pasv_resp)
    
    # Parse PASV
    start = pasv_resp.find('(')
    end = pasv_resp.find(')')
    nums = pasv_resp[start+1:end].split(',')
    port = int(nums[4]) * 256 + int(nums[5])
    
    data_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    data_sock.connect((HOST, port))
    
    s.send("STOR test_upload.txt\r\n".encode())
    print(s.recv(1024).decode()) # 150
    
    with open("test_upload.txt", "rb") as f:
        data_sock.send(f.read())
    data_sock.close()
    print(s.recv(1024).decode()) # 226

    # List
    print("Testing List...")
    s.send("PASV\r\n".encode())
    pasv_resp = s.recv(1024).decode()
    # Parse PASV again
    start = pasv_resp.find('(')
    end = pasv_resp.find(')')
    nums = pasv_resp[start+1:end].split(',')
    port = int(nums[4]) * 256 + int(nums[5])

    data_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    data_sock.connect((HOST, port))
    
    s.send("LIST\r\n".encode())
    print(s.recv(1024).decode()) # 150
    print(data_sock.recv(4096).decode()) # data
    data_sock.close()
    print(s.recv(1024).decode()) # 226

    # Download
    print("Testing Download...")
    s.send("PASV\r\n".encode())
    pasv_resp = s.recv(1024).decode()
    start = pasv_resp.find('(')
    end = pasv_resp.find(')')
    nums = pasv_resp[start+1:end].split(',')
    port = int(nums[4]) * 256 + int(nums[5])

    data_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    data_sock.connect((HOST, port))

    s.send("RETR test_upload.txt\r\n".encode())
    print(s.recv(1024).decode()) # 150
    downloaded = data_sock.recv(4096)
    data_sock.close()
    print(s.recv(1024).decode()) # 226
    
    print(f"Downloaded content: {downloaded.decode()}")
    assert downloaded.decode() == "This is a test file for FTP."
    print("Integrity Check Passed.")

    # Delete
    s.send("DELE test_upload.txt\r\n".encode())
    print(s.recv(1024).decode())

    s.send("QUIT\r\n".encode())
    s.close()
    print("--- Test Complete ---")

if __name__ == "__main__":
    try:
        run_test()
    except Exception as e:
        print(f"Test Failed: {e}")
