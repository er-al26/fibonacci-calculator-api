#!/bin/bash
# EC2 Startup Script — Fibonacci Calculator API
# VCC Assignment 3 - Allabaksh S (M25AI2123)
#
# This script runs automatically when the EC2 instance boots.
# It installs dependencies and starts the FastAPI application.

set -e

echo ">> Updating system packages..."
apt-get update -y
apt-get upgrade -y

echo ">> Installing Python3, pip, and git..."
apt-get install -y python3 python3-pip git

echo ">> Cloning Fibonacci Calculator API repository..."
git clone https://github.com/er-al26/fibonacci-calculator-api.git /home/ubuntu/fibonacci_app

echo ">> Installing Python dependencies..."
cd /home/ubuntu/fibonacci_app
pip3 install -r requirements.txt

echo ">> Starting Fibonacci Calculator API on port 8000..."
nohup uvicorn app.main:app --host 0.0.0.0 --port 8000 > /home/ubuntu/fibonacci_app/api.log 2>&1 &

echo ">> Fibonacci Calculator API deployment complete."
