#!/bin/bash

# Port where Streamlit is running
PORT=8501

echo "--------------------------------------------------"
echo "🚀 Creating a public link for your project..."
echo "Project will still run on your desktop."
echo "--------------------------------------------------"

# Method 1: Using npx localtunnel (Recommended for Web Apps)
echo "Option 1: Using localtunnel (npx lt)"
echo "Run this in a NEW terminal:"
echo "  npx localtunnel --port $PORT"
echo ""

# Method 2: Using SSH tunneling (No installation needed)
echo "Option 2: Using localhost.run (via SSH)"
echo "Run this in a NEW terminal:"
echo "  ssh -R 80:localhost:$PORT localhost.run"
echo ""

echo "--------------------------------------------------"
echo "💡 Note: Keep the tunnel terminal open while you share the link."
echo "If your friend sees a blank screen, restart Streamlit with:"
echo "  streamlit run ai_humanizer.py --server.enableCORS=false"
echo "--------------------------------------------------"
