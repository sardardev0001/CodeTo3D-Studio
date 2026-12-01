import argparse, os, threading, webbrowser
import uvicorn
from .api import create_app

def main():
    parser=argparse.ArgumentParser(description='CodeTo3D Studio'); parser.add_argument('--port',type=int,default=8765); parser.add_argument('--workspace'); parser.add_argument('--no-browser',action='store_true'); args=parser.parse_args()
    app=create_app(args.workspace)
    if not args.no_browser: threading.Timer(1,lambda:webbrowser.open(f'http://127.0.0.1:{args.port}')).start()
    uvicorn.run(app,host='127.0.0.1',port=args.port,access_log=False)
if __name__=='__main__': main()
