# Turbo Sync Go

![Python Version](https://img.shields.io/badge/python-3.9%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Status](https://img.shields.io/badge/status-active-brightgreen)
![Tests](https://img.shields.io/badge/tests-passing-brightgreen)

> Multi-chain DeFi Analytics and Historical Data Aggregator for Base, Mantle, and Solana

Turbo Sync Go is a real-time cryptocurrency data collection and analysis utility that aggregates DeFi metrics across multiple blockchain networks. It provides historical data tracking, price feeds, liquidity pools, and on-chain analytics with a focus on speed and reliability.

## Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [API Endpoints](#api-endpoints)
- [Data Structure](#data-structure)
- [Performance](#performance)
- [Docker Deployment](#docker-deployment)
- [Troubleshooting](#troubleshooting)
- [FAQ](#faq)
- [Contributing](#contributing)
- [License](#license)

## Features

- **Multi-Chain Support**: Real-time data aggregation from Base, Mantle, and Solana networks
- **Historical Data Tracking**: Persistent storage of price, volume, and liquidity metrics
- **Concurrent Processing**: Multi-threaded architecture for simultaneous network requests
- **Real-Time Monitoring**: Live DeFi pool data and token price feeds
- **Export Capabilities**: JSON and CSV export formats for data analysis
- **Error Recovery**: Automatic retry logic with exponential backoff
- **Comprehensive Logging**: Detailed logs for debugging and monitoring
- **Docker Support**: Production-ready containerization

## Architecture

```
┌─────────────────────────────────────────┐
│   Turbo Sync Go Main Application        │
├─────────────────────────────────────────┤
│  MultiChainAggregator (Core Engine)     │
│  ├── Base Chain Handler                 │
│  ├── Mantle Chain Handler               │
│  └── Solana Chain Handler               │
├─────────────────────────────────────────┤
│  Data Processing Layer                  │
│  ├── Validation & Normalization         │
│  ├── Time-Series Analytics              │
│  └── Cache Management                   │
├─────────────────────────────────────────┤
│  Storage & Export                       │
│  ├── JSON Database                      │
│  ├── CSV Export                         │
│  └── Historical Archives                │
└─────────────────────────────────────────┘
```

## Installation

### Prerequisites

- Python 3.9 or higher
- pip package manager
- 2GB RAM minimum
- Internet connection for API access

### Quick Start

```bash
git clone https://github.com/turbo-sync-go/turbo-sync-go.git
cd turbo-sync-go

pip install -r requirements.txt

cp .env.example .env
# Edit .env with your API keys

python main.py
```

### Using pip

```bash
pip install turbo-sync-go
turbo-sync-go --help
```

## Configuration

Create a `.env` file in the project root:

```env
# API Keys
BASE_RPC_URL=https://mainnet.base.org
MANTLE_RPC_URL=https://rpc.mantle.xyz
SOLANA_RPC_URL=https://api.mainnet-beta.solana.com

# Analytics
ETHERSCAN_API_KEY=your_key_here
SQLANCH_API_KEY=your_key_here

# Storage
DATA_DIR=./data
LOG_LEVEL=INFO
RETENTION_DAYS=90

# Performance
MAX_WORKERS=10
REQUEST_TIMEOUT=30
RETRY_ATTEMPTS=3
```

## Usage

### Command Line

```bash
# Start real-time aggregation
python main.py --mode=live

# Historical data collection
python main.py --mode=history --days=30

# Specific blockchain
python main.py --chain=base --mode=live

# Export data
python main.py --export=csv --output=data.csv

# View help
python main.py --help
```

### Python Script

```python
from main import MultiChainAggregator
from config import CONFIG

# Initialize aggregator
agg = MultiChainAggregator()

# Start collection
agg.start_collection()

# Get current data
data = agg.get_chain_data('base')
print(data)

# Export results
agg.export_data('output.csv', format='csv')
```

## API Endpoints

### Supported Chains

| Chain | Network | Endpoint | Status |
|-------|---------|----------|--------|
| Base | Ethereum Layer 2 | api.basescan.io | ✅ Active |
| Mantle | Ethereum Layer 2 | api.mantle.xyz | ✅ Active |
| Solana | Solana Mainnet | api.solana.com | ✅ Active |

## Data Structure

### Sample Output

```json
{
  "timestamp": "2025-01-15T10:30:45Z",
  "network": "base",
  "chains": {
    "base": {
      "block_height": 15432100,
      "gas_price": "0.045",
      "total_supply": "18945000.50",
      "active_addresses": 234567,
      "transactions_24h": 1234567
    }
  },
  "pools": [
    {
      "address": "0x1234...",
      "token0": "USDC",
      "token1": "ETH",
      "liquidity": "45000000.50",
      "volume_24h": "2300000.00",
      "fee_tier": "0.05%"
    }
  ]
}
```

## Performance

- **Data Collection**: ~100ms per chain
- **Historical Sync**: ~5 requests/second with rate limiting
- **Memory Usage**: ~150MB for 30-day history
- **Concurrent Requests**: Up to 10 simultaneous connections

## Docker Deployment

```bash
# Build image
docker build -t turbo-sync-go .

# Run container
docker run -d \
  --name turbo-sync \
  -e BASE_RPC_URL=https://mainnet.base.org \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/logs:/app/logs \
  turbo-sync-go

# Check health
docker ps | grep turbo-sync
```

## Troubleshooting

### Connection Timeout

```bash
# Increase timeout in .env
REQUEST_TIMEOUT=60
```

### High Memory Usage

```bash
# Reduce retention period
RETENTION_DAYS=30
```

### Rate Limiting

```bash
# Reduce concurrent workers
MAX_WORKERS=5
```

## FAQ

**Q: What blockchains are supported?**
A: Base, Mantle, and Solana. Additional chains can be added via configuration.

**Q: How often is data refreshed?**
A: Every 15 seconds by default, configurable via `REFRESH_INTERVAL` parameter.

**Q: Is historical data backed up?**
A: Yes, automatic daily backups are created in the `backups/` directory.

**Q: Can I use this in production?**
A: Yes, with proper configuration and monitoring. Docker deployment recommended.

**Q: What's the data retention policy?**
A: Default 90 days, configurable via `RETENTION_DAYS` in .env.

**Q: Does it support real-time alerts?**
A: Alert system is in development for v2.0.

## Contributing

Contributions are welcome! Please read our [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## License

MIT License 2025 - turbo-Sync-go contributors

See [LICENSE](LICENSE) file for details.