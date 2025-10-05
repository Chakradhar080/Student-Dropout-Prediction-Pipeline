#!/usr/bin/env python3
"""
Main entry point for the Student Dropout Prediction Pipeline
"""

import argparse

def run_training():
    """Run the ML pipeline"""
    from src.ml_pipeline import main
    print("Running ML Training Pipeline...")
    main()

def run_api():
    """Run the FastAPI application"""
    import subprocess
    import sys
    
    print("Starting FastAPI application...")
    print("Access the API at: http://127.0.0.1:8000")
    print("Access the HTML frontend at: http://127.0.0.1:8080/frontend.html (after starting with 'python main.py frontend')")
    print("Access the Streamlit frontend at: http://127.0.0.1:8501 (after starting with 'python main.py streamlit')")
    subprocess.run([sys.executable, "-m", "uvicorn", "api.app:app", "--host", "127.0.0.1", "--port", "8000"])

def run_tests():
    """Run API tests"""
    import subprocess
    import sys
    
    print("Running API tests...")
    subprocess.run([sys.executable, "-m", "tests.test_api"])

def run_frontend():
    """Serve the HTML frontend application"""
    import subprocess
    import sys
    import webbrowser
    import time
    import threading
    import http.server
    import socketserver
    import os
    
    class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
        def end_headers(self):
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
            self.send_header('Access-Control-Allow-Headers', '*')
            super().end_headers()

    def start_server():
        PORT = 8080
        
        # Change to the project directory
        os.chdir(os.path.dirname(os.path.abspath(__file__)))
        
        Handler = MyHTTPRequestHandler
        httpd = socketserver.TCPServer(("", PORT), Handler)
        
        print(f"Frontend server running at http://localhost:{PORT}")
        print("Opening browser...")
        
        # Open browser
        def open_browser():
            time.sleep(1)
            webbrowser.open(f'http://localhost:{PORT}/frontend.html')
        
        threading.Thread(target=open_browser).start()
        
        try:
            print(f"Serving frontend... Press Ctrl+C to stop")
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nFrontend server stopped.")
            httpd.shutdown()

    start_server()


def run_streamlit():
    """Run the Streamlit frontend application"""
    import subprocess
    import sys
    import webbrowser
    import threading
    import time

    def open_browser():
        time.sleep(3)  # Wait for Streamlit to start
        webbrowser.open("http://localhost:8501")

    print("Starting Streamlit frontend...")
    print("Access the Streamlit app at: http://localhost:8501")
    
    # Open browser in a separate thread
    threading.Thread(target=open_browser, daemon=True).start()
    
    # Run Streamlit app
    subprocess.run([sys.executable, "-m", "streamlit", "run", "streamlit_app.py", "--server.port", "8501"])

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="Student Dropout Prediction Pipeline")
    parser.add_argument("command", choices=["train", "api", "test", "frontend", "streamlit"], 
                       help="Command to run: train (ML pipeline), api (FastAPI server), test (run tests), frontend (serve HTML frontend), or streamlit (run Streamlit app)")
    
    args = parser.parse_args()
    
    if args.command == "train":
        run_training()
    elif args.command == "api":
        run_api()
    elif args.command == "test":
        run_tests()
    elif args.command == "frontend":
        run_frontend()
    elif args.command == "streamlit":
        run_streamlit()
    else:
        parser.print_help()

if __name__ == "__main__":
    main()