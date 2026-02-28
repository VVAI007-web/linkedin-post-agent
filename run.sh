#!/bin/bash
# ============================================
# Quick Run — LinkedIn Post Agent Pipeline
# ============================================
# Make executable: chmod +x run.sh
# Usage: ./run.sh

set -e

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  LinkedIn Post Agent — Quick Start"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Check .env exists
if [ ! -f .env ]; then
    echo ""
    echo "⚠  No .env file found. Creating from template..."
    cp .env.example .env
    echo "   → Edit .env with your API key from server.dev/api/keys"
    echo "   → Then run this script again."
    echo ""
    exit 1
fi

# Install dependencies if needed
if ! python -c "import crewai" 2>/dev/null; then
    echo ""
    echo "📦 Installing dependencies..."
    pip install -r requirements.txt
    echo ""
fi

# Run with example topic
python main.py \
    --topic "The Explainability Governance Gap: Why 89% of banks aren't ready for AI at scale" \
    --audience "CIOs, CTOs, Tier-1 Bank Leaders, Big 4 Consultancy Leaders, Regulators, Recruiters" \
    --goal authority \
    --tone strategic \
    --geography "UK / EMEA"

echo ""
echo "✅ Done. Check the outputs/ directory for your LinkedIn post."
echo ""
