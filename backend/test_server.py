"""
Optional simple telemetry server (UDP) that other clients can send to.
This is intentionally minimal and safe for local testing.
Run: python backend/test_server.py
"""
import socket, threading

def serve(host='127.0.0.1', port=9999):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((host,port))
    print("Telemetry UDP server listening on", host, port)
    try:
        while True:
            data, addr = sock.recvfrom(65535)
            print("RX", addr, data.decode('utf-8','ignore')[:200])
    except KeyboardInterrupt:
        print("Server shutting down")
    finally:
        sock.close()

if __name__=='__main__':
    serve()
