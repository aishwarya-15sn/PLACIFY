#!/usr/bin/env python3
"""Placify launcher.   python run.py [--port 8000] [--host 127.0.0.1] [--seed]"""
from dotenv import load_dotenv
load_dotenv()
import argparse
from placify import server, db, seed

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Placify - AI-Driven Career Intelligence Platform")
    ap.add_argument("--host", default="127.0.0.1"); ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--seed", action="store_true", help="create demo account demo@placify.dev / demo1234 with sample data")
    a = ap.parse_args()
    db.init()
    if a.seed: seed.run()
    server.serve(a.host, a.port)
