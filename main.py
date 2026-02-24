#!/usr/bin/env python3
"""
LuxeBeautyBible CEO Telegram Bot — Railway Deployment Entry Point
"""
import os
import sys

# Ensure the bot directory is in the path
sys.path.insert(0, os.path.dirname(__file__))

# Import and run the bot
from bot import main

if __name__ == "__main__":
    main()
