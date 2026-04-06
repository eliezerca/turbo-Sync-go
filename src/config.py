#!/usr/bin/env python3
"""
Configuration module for Turbo Sync Go
Contains API endpoints, network configurations, and application settings.
"""

from typing import Dict, Any

# Application configuration
CONFIG: Dict[str, Any] = {
    'MAX_RETRIES': 3,
    'INITIAL_BACKOFF_DELAY': 1.0,
    'BACKOFF_MULTIPLIER': 2.0,
    'REQUEST_TIMEOUT': 10,
    'COLLECTION_INTERVAL': 5,
    'COLLECTION_CYCLES': 2,
    'EXPORT_SNAPSHOT_LIMIT': 10,
}

# Blockchain network configurations
NETWORKS: Dict[str, Dict[str, str]] = {
    'base': {
        'name': 'Base',
        'chain_id': '8453',
        'rpc_url': 'https://mainnet.base.org',
        'explorer': 'https://basescan.org',
        'currency': 'ETH',
    },
    'mantle': {
        'name': 'Mantle',
        'chain_id': '5000',
        'rpc_url': 'https://rpc.mantle.xyz',
        'explorer': 'https://explorer.mantle.xyz',
        'currency': 'MNT',
    },
    'solana': {
        'name': 'Solana',
        'chain_id': '101',
        'rpc_url': 'https://api.mainnet-beta.solana.com',
        'explorer': 'https://solscan.io',
        'currency': 'SOL',
    },
}

# Public API endpoints
API_ENDPOINTS: Dict[str, str] = {
    'coingecko': 'https://api.coingecko.com/api/v3',
    'defillama': 'https://api.llama.fi',
    'alchemy_base': 'https://base-mainnet.g.alchemy.com/v2',
    'alchemy_solana': 'https://solana-mainnet.g.alchemy.com/v2',
}
