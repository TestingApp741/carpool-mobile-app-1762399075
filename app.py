from flask import Flask, jsonify, send_from_directory, request
from pathlib import Path
import os
import sys
import argparse
import socket
import logging

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

app = Flask(__name__)
app.config['JSON_SORT_KEYS'] = False  # Preserve order in JSON responses if needed

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] %(levelname)s in %(module)s: %(message)s'
)
logger = logging.getLogger(__name__)


@app.route("/", methods=["GET"])
def serve_smoke_test():
    """
    Serve the smoke-test HTML file to verify UI rendering without static folder setup.
    """
    base_dir = Path(__file__).resolve().parent
    test_file = "test_index.html"
    test_path = base_dir / test_file
    if not test_path.is_file():
        logger.error(f"Smoke test file '{test_file}' not found in {base_dir}")
        return (
            "<h1>Smoke test file not found</h1>"
            "<p>Please ensure 'test_index.html' exists in the application directory.</p>",
            404,
        )
    return send_from_directory(base_dir, test_file)


@app.route("/api/health", methods=["GET"])
def health_check():
    """
    Health check endpoint for automated monitoring.
    """
    return jsonify({"status": "ok"}), 200


def find_free_port():
    """
    Find a free port on localhost by binding to port 0.
    """
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("", 0))
        return s.getsockname()[1]


def parse_cli_args():
    """
    Parse command line arguments for host and port.
    """
    parser = argparse.ArgumentParser(description="Run the Carpool backend Flask server.")
    parser.add_argument(
        "--host",
        type=str,
        default=None,
        help="Host IP address to listen on (default: 0.0.0.0)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=None,
        help="Port number to listen on (default: environment variable or random free port)",
    )
    args, unknown = parser.parse_known_args()
    return args


def get_server_config():
    """
    Determine host and port configuration for the Flask server.
    Priority:
    1. CLI arguments
    2. Environment variables PREVIEW_SERVER_PORT or PORT
    3. Defaults: host=0.0.0.0, port=random free port
    """
    args = parse_cli_args()

    host = args.host if args.host else "0.0.0.0"

    if args.port:
        port = args.port
    else:
        env_port = os.getenv("PREVIEW_SERVER_PORT") or os.getenv("PORT")
        if env_port and env_port.isdigit():
            port = int(env_port)
        else:
            port = find_free_port()

    return host, port


if __name__ == "__main__":
    host, port = get_server_config()
    logger.info(f"Starting Flask server on {host}:{port} (debug=False)")
    # Critical: debug=False to avoid multiprocessing semaphore leaks
    app.run(host=host, port=port, debug=False)