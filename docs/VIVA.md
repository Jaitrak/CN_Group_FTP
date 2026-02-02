# Computer Networks Viva Information

## Project Title: Secure Multi-Client FTP System

**Q1: What protocol does your project use?**
A: It uses TFTP/IP (Transmission Control Protocol / Internet Protocol). Specifically, we are implementing the Application Layer protocol FTP (File Transfer Protocol).

**Q2: Why did you use TCP instead of UDP?**
A: FTP requires reliable data delivery. File transfers must be error-free, and packets must arrive in order. UDP is unreliable and connectionless, making it unsuitable for file integrity without implementing complex reliability mechanisms manually.

**Q3: How does your server handle multiple clients?**
A: We used Multi-threading. The main server loop uses `server.accept()` to wait for a connection. When a client connects, the server spawns a new `threading.Thread` (our `ClientHandler` class) to manage that specific connection, allowing the main loop to go back to listening for new clients.

**Q4: What is the difference between Control and Data connections?**
A: 
- **Control Connection**: Established once and stays open. It is used to send commands (`LIST`, `RETR`) and receive status codes (`200 OK`). It sends very small amounts of text data.
- **Data Connection**: Temporary connection created *only* when transferring file content or directory lists. It is closed immediately after the transfer is finished.

**Q5: What is "Passive Mode" (PASV) and why did you use it?**
A: In Passive Mode, the server opens a port and tells the client where to connect for data transfer. This is firewall-friendly because the client initiates both the control and data connections (outbound). In Active Mode, the server tries to connect back to the client, which often gets blocked by client-side firewalls.

**Q6: Explain the 3-way handshake in your project.**
A: When our client calls `socket.connect()`, TCP performs:
1. **SYN**: Client sends connection request.
2. **SYN-ACK**: Server acknowledges and sends its own request.
3. **ACK**: Client acknowledges server's request.
This ensures a reliable session is established before we send any FTP commands.

**Q7: How is the file actually transferred?**
A: We read the file in binary chunks (e.g., 4096 bytes) using `f.read(4096)` and send it over the socket using `socket.send()`. On the receiving end, we loop `socket.recv(4096)` until 0 bytes are returned, writing each chunk to disk.

**Q8: What are some improvements you could add?**
A: 
- SSL/TLS implementation (FTPS) for encryption.
- User permission levels (Read-only vs Read-Write).
- Resume capability for interrupted transfers.
