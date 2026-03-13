#!/bin/bash
# setup_vault.sh - AI Employee Vault Setup Script

echo "🔧 Setting up AI Employee Vault..."

VAULT_DIR="/mnt/d/AI_Employee"

# Create required folders
echo "📁 Creating folders..."
mkdir -p "$VAULT_DIR/attachments"
mkdir -p "$VAULT_DIR/logs"
mkdir -p "$VAULT_DIR/whatsapp_session"
mkdir -p "$VAULT_DIR/Needs_Action"
mkdir -p "$VAULT_DIR/Plans"
mkdir -p "$VAULT_DIR/Done"
mkdir -p "$VAULT_DIR/Approved"
mkdir -p "$VAULT_DIR/Rejected"
mkdir -p "$VAULT_DIR/Pending_Approval"
mkdir -p "$VAULT_DIR/Briefings"

# Create .gitkeep files
echo "📄 Creating .gitkeep files..."
touch "$VAULT_DIR/attachments/.gitkeep"
touch "$VAULT_DIR/logs/.gitkeep"
touch "$VAULT_DIR/whatsapp_session/.gitkeep"

# Set permissions
echo "🔐 Setting permissions..."
chmod 755 "$VAULT_DIR/attachments"
chmod 755 "$VAULT_DIR/logs"
chmod 755 "$VAULT_DIR/whatsapp_session"
chmod +x "$VAULT_DIR/scripts/start_watchers.sh"

# Check for sensitive files
echo "🔒 Checking sensitive files..."
if [ -f "$VAULT_DIR/credentials.json" ]; then
    echo "  ⚠️  credentials.json found - Keep this secure!"
fi
if [ -f "$VAULT_DIR/token.json" ]; then
    echo "  ⚠️  token.json found - Keep this secure!"
fi

echo ""
echo "✅ Vault setup complete!"
echo ""
echo "📁 Vault Structure:"
echo "   AI_EMPLOYEE/"
echo "   ├── scripts/          (6 files)"
echo "   ├── logs/             (3 log files)"
echo "   ├── Needs_Action/     (ready for new items)"
echo "   ├── Plans/            (action plans)"
echo "   ├── Done/             (completed items)"
echo "   ├── attachments/      (Obsidian attachments)"
echo "   └── *.md              (documentation)"
echo ""
echo "🚀 To start watchers:"
echo "   cd $VAULT_DIR/scripts"
echo "   ./start_watchers.sh"
echo ""
