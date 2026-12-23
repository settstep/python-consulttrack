"""
ConsultTrack production WSGI server.

Runs the Flask application using Waitress instead
of the built-in development server.
"""

from waitress import serve

from app import create_app
from config import HOST, PORT


def main():
    """
    Start ConsultTrack using the Waitress WSGI server.
    """

    app = create_app()

    serve(
        app,
        host=HOST,
        port=PORT,
        threads=2
    )


if __name__ == "__main__":
    main()