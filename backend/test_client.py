"""
Sends demo telemetry UDP packets to the local server for testing.
Run: python backend/test_client.py
"""
import socket, time, json
def send(host='127.0.0.1', port=9999):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    for t in range(10):
        pkt = {'tick':t, 'msg':f'demo {t}'}
        sock.sendto(json.dumps(pkt).encode('utf-8'), (host,port))
        time.sleep(0.1)
    sock.close()

if __name__=='__main__':
    send()
