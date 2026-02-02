# System Architecture: Secure Multi-Client FTP

## Overview
This project implements a File Transfer Protocol (FTP) system using Python's socket programming. It follows the Client-Server architecture and supports multiple concurrent clients using threading. The system is designed to mimic the standard FTP protocol (RFC 959) with a simplified command set.

## Architecture Diagram

```mermaid
graph TD
    Client1[FTP Client 1] <-->|Control (TCP 2121)| Server[FTP Server]
    Client1 <-->|Data (Ephemeral Port)| Server
    Client2[FTP Client 2] <-->|Control (TCP 2121)| Server
    Client2 <-->|Data (Ephemeral Port)| Server
    Server --> Storage[File Storage Directory]
    Server --> Auth[User Database]
```

## detailed Components

### 1. FTP Server (`server/ftp_server.py`)
the server is the core component responsible for handling client requests and managing files.
- **Socket Creation**: Uses `socket.AF_INET` (IPv4) and `socket.SOCK_STREAM` (TCP).
- **Multi-threading**: The server listens on a main port (2121). When a client connects, a new `ClientHandler` thread is spawned to handle that specific client independently.
- **Control Connection**: A persistent TCP connection used for sending commands (e.g., `USER`, `LIST`, `RETR`) and receiving responses (e.g., `200 OK`, `550 Error`).
- **Data Connection (Passive Mode)**: For file transfers and directory listings, a separate temporary TCP connection is established. The server opens a random port and sends the IP/Port to the client via the `227 Entering Passive Mode` response.
- **State Management**: Key internal states include `authenticated` (boolean), `cwd` (current working directory), and `pasv_mode` (boolean).

### 2. FTP Client (`client/ftp_client.py`)
The client provides a Command Line Interface (CLI) for users to interact with the server.
- **Command Parsing**: Translates user inputs (e.g., `upload file.txt`) into standard FTP commands (e.g., `STOR file.txt`).
- **Dual-Socket Communication**: Maintains the control connection while dynamically creating/destroying data connections as needed for each transfer.

## Protocol Flow

### Authentication
1. Client connects to Server:2121.
2. Server sends `220 Welcome`.
3. Client sends `USER admin`.
4. Server sends `331 Password required`.
5. Client sends `PASS admin123`.
6. Server validates and sends `230 Login successful`.

### File Download (Passive Mode)
1. Client sends `PASV`.
2. Server opens random port (e.g., 5000) and sends `227 Entering Passive Mode (...,19,136)`.
3. Client parses port and connects a new data socket to Server:5000.
4. Client sends `RETR filename.txt` on control connection.
5. Server reads file and sends bytes over data connection.
6. Server closes data connection.
7. Server sends `226 Transfer complete` on control connection.

## Security Features
- **Authentication**: Simple username/password verification.
- **Directory Confinement**: Users are restricted to the `server/storage` directory (basic chroot-like behavior).
- **Separate Data Channels**: Prevents blocking the control channel during large file transfers.
