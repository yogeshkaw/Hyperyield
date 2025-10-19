# MultiversX Wallet Setup Guide

## What is a MultiversX Wallet Address?

A MultiversX wallet address is your unique identifier on the MultiversX blockchain. It looks like:
```
erd1qyu5wthldzr8wx5c9ucg8kjagg0jfs53s8nr3zpz3hypefsdd8ssycr6th
```

All MultiversX addresses start with `erd1`.

---

## 🚀 Quick Options to Get a Wallet

### Option 1: xPortal Mobile App (Recommended for Beginners)
**Best for**: Mobile users, beginners

1. **Download xPortal App**
   - iOS: https://apps.apple.com/app/maiar/id1519405832
   - Android: https://play.google.com/store/apps/details?id=com.elrond.maiar.wallet

2. **Create Account**
   - Open app
   - Tap "Create new wallet"
   - Save your secret phrase (24 words) - **VERY IMPORTANT!**
   - Set a PIN code

3. **Get Your Address**
   - Tap your profile
   - Copy your address (starts with `erd1`)
   - Use this for registration

**Your address will look like:**
```
erd1qyu5wthldzr8wx5c9ucg8kjagg0jfs53s8nr3zpz3hypefsdd8ssycr6th
```

---

### Option 2: Web Wallet (Recommended for Desktop)
**Best for**: Desktop users, developers

1. **Visit**: https://wallet.multiversx.com

2. **Create Wallet**
   - Click "Create Wallet"
   - Download your JSON keystore file
   - Save your secret phrase (24 words)
   - Set a password

3. **Access Your Wallet**
   - Upload keystore file OR enter secret phrase
   - Enter password
   - Copy your address from the top

---

### Option 3: DeFi Wallet (For Advanced Users)
**Best for**: DeFi traders, advanced users

1. **Visit**: https://devnet-wallet.multiversx.com (for testing)
   - OR https://wallet.multiversx.com (for mainnet)

2. **Create New Wallet**
   - Follow the same steps as Web Wallet
   - Download keystore + save secret phrase

---

### Option 4: Hardware Wallet (Most Secure)
**Best for**: Large holdings, maximum security

**Supported Hardware Wallets:**
- Ledger Nano S/X
- Trezor Model T

**Setup:**
1. Connect hardware wallet
2. Install MultiversX app on device
3. Visit https://wallet.multiversx.com
4. Click "Ledger" or "Trezor"
5. Follow connection instructions
6. Your address will be generated on the device

---

## 🧪 Getting a Test Wallet (For Development)

### Devnet Wallet (Free Test EGLD)

1. **Create Devnet Wallet**
   - Visit: https://devnet-wallet.multiversx.com
   - Click "Create Wallet"
   - Save credentials

2. **Get Free Test EGLD**
   - Visit: https://devnet-faucet.multiversx.com
   - Paste your `erd1...` address
   - Click "Request 30 xEGLD"
   - Wait 30 seconds

3. **Use for Testing**
   - You now have 30 xEGLD for testing
   - Free to use on devnet
   - Perfect for development

---

## 🔐 Security Best Practices

### ⚠️ CRITICAL - Never Share These:
- ❌ Secret Phrase (24 words)
- ❌ Private Key
- ❌ JSON Keystore File
- ❌ Password

### ✅ Safe to Share:
- ✅ Wallet Address (erd1...)
- ✅ Public Key

### 💾 Backup Your Wallet
1. **Write down** your 24-word secret phrase
2. **Store offline** in a safe place
3. **Never** take screenshots
4. **Never** store in cloud/email
5. **Test recovery** before funding

---

## 📝 For HyperYield Registration

### What You Need:
```json
{
  "wallet_address": "erd1qyu5wthldzr8wx5c9ucg8kjagg0jfs53s8nr3zpz3hypefsdd8ssycr6th",
  "email": "your.email@example.com",
  "password": "your-secure-password"
}
```

### Registration API Endpoint:
```bash
POST http://localhost:8000/api/auth/register

{
  "email": "user@example.com",
  "password": "secure-password",
  "wallet_address": "erd1..."
}
```

### Example with curl:
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "password123",
    "wallet_address": "erd1qyu5wthldzr8wx5c9ucg8kjagg0jfs53s8nr3zpz3hypefsdd8ssycr6th"
  }'
```

---

## 🌐 Network Types

### Mainnet (Real Money)
- **Wallet**: https://wallet.multiversx.com
- **Explorer**: https://explorer.multiversx.com
- **Real EGLD tokens**
- Use for production

### Devnet (Testing)
- **Wallet**: https://devnet-wallet.multiversx.com
- **Explorer**: https://devnet-explorer.multiversx.com
- **Faucet**: https://devnet-faucet.multiversx.com
- **Free test tokens**
- Use for development

### Testnet
- **Wallet**: https://testnet-wallet.multiversx.com
- **Explorer**: https://testnet-explorer.multiversx.com
- For integration testing

---

## 🎯 Quick Start for Testing (5 Minutes)

### Step 1: Create Devnet Wallet
```
1. Go to: https://devnet-wallet.multiversx.com
2. Click "Create Wallet"
3. Save secret phrase (24 words)
4. Download keystore.json
5. Copy your erd1... address
```

### Step 2: Get Free Test Tokens
```
1. Go to: https://devnet-faucet.multiversx.com
2. Paste your address
3. Click "Request 30 xEGLD"
4. Wait 30 seconds
5. Check balance in wallet
```

### Step 3: Register on HyperYield
```
1. Use your erd1... address
2. Create account on frontend
3. Start testing xExchange features
```

---

## 📱 Wallet Apps Comparison

| Feature | xPortal | Web Wallet | Hardware |
|---------|---------|------------|----------|
| Platform | Mobile | Browser | Device |
| Security | 🟢 High | 🟡 Medium | 🟢 Highest |
| Ease of Use | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ |
| DeFi Support | ✅ Yes | ✅ Yes | ✅ Yes |
| NFT Support | ✅ Yes | ✅ Yes | ✅ Yes |
| Staking | ✅ Yes | ✅ Yes | ✅ Yes |
| Free | ✅ Yes | ✅ Yes | ❌ $59+ |

---

## 🔗 Official Resources

- **Official Website**: https://multiversx.com
- **Wallet**: https://wallet.multiversx.com
- **xPortal App**: https://xportal.com
- **Documentation**: https://docs.multiversx.com
- **Explorer**: https://explorer.multiversx.com
- **xExchange**: https://xexchange.com

---

## 💡 Example Wallet Addresses

### Valid Mainnet Address:
```
erd1qyu5wthldzr8wx5c9ucg8kjagg0jfs53s8nr3zpz3hypefsdd8ssycr6th
```

### Valid Devnet Address:
```
erd1qqqqqqqqqqqqqpgqp699jngundfqw07d8jzkepucvpzush6k3wvqyc44rx
```

### Format:
- Always starts with `erd1`
- 62 characters total
- Case-sensitive
- Alphanumeric (lowercase)

---

## ⚠️ Common Mistakes

### ❌ Wrong Format:
```
0x1234567890abcdef1234567890abcdef12345678  (Ethereum address)
cosmos1abc...                                 (Cosmos address)
bnb1abc...                                    (Binance address)
```

### ✅ Correct Format:
```
erd1qyu5wthldzr8wx5c9ucg8kjagg0jfs53s8nr3zpz3hypefsdd8ssycr6th
```

---

## 🚀 Ready to Start

For the **fastest setup**:

1. **Download xPortal app** (2 minutes)
2. **Create wallet** (1 minute)
3. **Copy your erd1... address** (10 seconds)
4. **Register on HyperYield** (1 minute)
5. **Start trading!** ✨

---

## 📞 Need Help?

- **MultiversX Support**: https://multiversx.com/support
- **Community**: https://t.me/MultiversX
- **Discord**: https://discord.gg/multiversxbuilders
- **Forum**: https://forum.multiversx.com

---

**Your wallet address is your identity on MultiversX - keep it safe and enjoy trading!** 🎉
