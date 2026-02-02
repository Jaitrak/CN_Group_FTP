# Secure Multi-Client FTP System

A Python-based FTP Server and Client project for Computer Networks.

## Features
- Multi-threaded Server (Handles multiple clients simultaneously)
- User Authentication
- Passive Mode Data Transfer
- Supports: Upload, Download, List, Delete, Rename

## Project Structure
```
/
├── server/
│   ├── ftp_server.py      # Main Server Code
│   └── storage/           # Directory where server files are stored
├── client/
│   └── ftp_client.py      # Client CLI Code
├── docs/
│   ├── ARCHITECTURE.md    # System Design & Diagrams
│   └── VIVA.md           # Questions and Answers for Viva
└── README.md
```

## Prerequisites
- Python 3.x installed.
- Network access (localhost or LAN).

## How to Run

### Step 1: Start the Server
Open a terminal (Command Prompt or PowerShell) and navigate to the project folder:
```bash
python server/ftp_server.py
```
*You should see:* `[STARTING] Server is starting on 0.0.0.0:2121`

### Step 2: Start the Client
Open a **new** terminal window and run:
```bash
python client/ftp_client.py
```

### Step 3: Login
Use the following default credentials:
- **Username**: `admin`
- **Password**: `admin123`
*(Or `user1` / `pass123`)*

### Step 4: Use Commands
In the client shell `fsftp>`, you can use:
- `list` : View files on server.
- `upload <filename>` : Upload a file from your current folder.
- `download <filename>` : Download a file from server.
- `delete <filename>` : Delete a file on server.
- `rename <old> <new>` : Rename a file.
- `quit` : Exit.

## Example Session
```text
fsftp> list
--- Directory Listing ---
notes.txt
image.png
-------------------------

fsftp> upload test.txt
226 Transfer complete.

fsftp> download notes.txt
226 Transfer complete.
```