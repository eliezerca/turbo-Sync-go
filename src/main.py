#!/usr/bin/env python3
"""
Turbo Sync Go - Multi-chain DeFi Analytics and Historical Data Aggregator
A real-time cryptocurrency data collection and analysis utility for Base, Mantle, and Solana.
"""

import json
import csv
import logging
import time
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from threading import Thread, Lock
from pathlib import Path
from config import CONFIG, NETWORKS, API_ENDPOINTS

# Configure logging
log_dir = Path('logs')
log_dir.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_dir / f'turbo_sync_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class MultiChainAggregator:
    """Aggregates DeFi data across multiple blockchain networks."""

    def __init__(self) -> None:
        """Initialize the multi-chain aggregator."""
        self.data_lock = Lock()
        self.aggregated_data: Dict[str, Any] = {}
        self.snapshots: List[Dict[str, Any]] = []
        logger.info('MultiChainAggregator initialized')

    def _exponential_backoff_request(
        self,
        url: str,
        max_retries: int = CONFIG['MAX_RETRIES'],
        initial_delay: float = CONFIG['INITIAL_BACKOFF_DELAY']
    ) -> Optional[Dict[str, Any]]:
        """Execute HTTP request with exponential backoff retry logic.
        
        Args:
            url: The API endpoint URL to request
            max_retries: Maximum number of retry attempts
            initial_delay: Initial delay in seconds before first retry
            
        Returns:
            Response JSON data or None if request fails after all retries
        """
        delay = initial_delay
        for attempt in range(max_retries):
            try:
                response = requests.get(
                    url,
                    timeout=CONFIG['REQUEST_TIMEOUT'],
                    headers={'User-Agent': 'TurboSyncGo/1.0'}
                )
                response.raise_for_status()
                logger.debug(f'Successfully fetched {url}')
                return response.json()
            except requests.exceptions.RequestException as e:
                if attempt < max_retries - 1:
                    logger.warning(
                        f'Request failed (attempt {attempt + 1}/{max_retries}): {str(e)}. '
                        f'Retrying in {delay}s...'
                    )
                    time.sleep(delay)
                    delay *= CONFIG['BACKOFF_MULTIPLIER']
                else:
                    logger.error(f'Request failed after {max_retries} attempts: {str(e)}')
                    return None
        return None

    def fetch_ethereum_data(self, chain_name: str) -> None:
        """Fetch Ethereum-based chain (Base/Mantle) data from Etherscan-compatible APIs.
        
        Args:
            chain_name: Name of the chain ('base' or 'mantle')
        """
        try:
            network = NETWORKS.get(chain_name)
            if not network:
                logger.error(f'Network {chain_name} not found')
                return

            # Fetch latest block data
            block_url = (
                f"{network['rpc_url'].replace('/rpc', '')}?"
                f"module=proxy&action=eth_blockNumber&apikey={network.get('api_key', '')}"
            )
            block_data = self._exponential_backoff_request(block_url)

            if block_data:
                with self.data_lock:
                    self.aggregated_data[chain_name] = {
                        'chain': chain_name,
                        'timestamp': datetime.utcnow().isoformat(),
                        'block_number': block_data.get('result', 'N/A'),
                        'source': 'Etherscan API'
                    }
                logger.info(f'Successfully fetched {chain_name} block data')
            else:
                logger.error(f'Failed to fetch {chain_name} data')
        except Exception as e:
            logger.exception(f'Error fetching {chain_name} data: {str(e)}')

    def fetch_solana_data(self) -> None:
        """Fetch Solana blockchain data from RPC endpoint."""
        try:
            network = NETWORKS.get('solana')
            if not network:
                logger.error('Solana network not found')
                return

            payload = {
                'jsonrpc': '2.0',
                'id': 1,
                'method': 'getBlockHeight',
                'params': []
            }

            url = network['rpc_url']
            headers = {'Content-Type': 'application/json'}
            response = requests.post(
                url,
                json=payload,
                headers=headers,
                timeout=CONFIG['REQUEST_TIMEOUT']
            )
            response.raise_for_status()
            block_data = response.json()

            with self.data_lock:
                self.aggregated_data['solana'] = {
                    'chain': 'solana',
                    'timestamp': datetime.utcnow().isoformat(),
                    'block_height': block_data.get('result', 'N/A'),
                    'source': 'Solana RPC'
                }
            logger.info('Successfully fetched Solana block data')
        except Exception as e:
            logger.exception(f'Error fetching Solana data: {str(e)}')

    def fetch_market_data(self) -> None:
        """Fetch cryptocurrency market data from CoinGecko API."""
        try:
            coin_ids = 'ethereum,solana,usd-coin'
            url = f"{API_ENDPOINTS['coingecko']}/simple/price"
            params = {
                'ids': coin_ids,
                'vs_currencies': 'usd',
                'include_market_cap': 'true',
                'include_24hr_vol': 'true'
            }

            response = requests.get(
                url,
                params=params,
                timeout=CONFIG['REQUEST_TIMEOUT']
            )
            response.raise_for_status()
            market_data = response.json()

            with self.data_lock:
                self.aggregated_data['market_data'] = {
                    'timestamp': datetime.utcnow().isoformat(),
                    'prices': market_data,
                    'source': 'CoinGecko API'
                }
            logger.info('Successfully fetched market data')
        except Exception as e:
            logger.exception(f'Error fetching market data: {str(e)}')

    def create_snapshot(self) -> None:
        """Create and store a historical snapshot of current aggregated data."""
        try:
            with self.data_lock:
                snapshot = {
                    'snapshot_time': datetime.utcnow().isoformat(),
                    'data': self.aggregated_data.copy()
                }
                self.snapshots.append(snapshot)
            logger.info(f'Created snapshot with {len(self.aggregated_data)} data points')
        except Exception as e:
            logger.exception(f'Error creating snapshot: {str(e)}')

    def parallel_fetch(self) -> None:
        """Execute all data fetching operations in parallel threads."""
        threads: List[Thread] = []

        # Create threads for each chain
        for chain in ['base', 'mantle']:
            thread = Thread(target=self.fetch_ethereum_data, args=(chain,), daemon=False)
            threads.append(thread)

        # Solana thread
        solana_thread = Thread(target=self.fetch_solana_data, daemon=False)
        threads.append(solana_thread)

        # Market data thread
        market_thread = Thread(target=self.fetch_market_data, daemon=False)
        threads.append(market_thread)

        # Start all threads
        logger.info(f'Starting {len(threads)} parallel data fetch threads')
        for thread in threads:
            thread.start()

        # Wait for all threads to complete
        for thread in threads:
            thread.join(timeout=CONFIG['REQUEST_TIMEOUT'] * 2)

        logger.info('All parallel fetch operations completed')

    def export_to_csv(self, filename: Optional[str] = None) -> str:
        """Export aggregated data to CSV format.
        
        Args:
            filename: Optional custom filename for CSV export
            
        Returns:
            Path to exported CSV file
        """
        try:
            output_dir = Path('exports')
            output_dir.mkdir(exist_ok=True)

            if filename is None:
                filename = f"turbo_sync_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

            filepath = output_dir / filename

            with self.data_lock:
                if not self.aggregated_data:
                    logger.warning('No data to export to CSV')
                    return str(filepath)

                # Flatten the data structure
                flattened_rows = []
                for chain, data in self.aggregated_data.items():
                    row = {'chain': chain, **data}
                    flattened_rows.append(row)

                if flattened_rows:
                    fieldnames = set()
                    for row in flattened_rows:
                        fieldnames.update(row.keys())

                    with open(filepath, 'w', newline='', encoding='utf-8') as csvfile:
                        writer = csv.DictWriter(csvfile, fieldnames=sorted(fieldnames))
                        writer.writeheader()
                        writer.writerows(flattened_rows)

                    logger.info(f'Data exported to CSV: {filepath}')
                    return str(filepath)
        except Exception as e:
            logger.exception(f'Error exporting to CSV: {str(e)}')
            return ''

    def export_to_json(self, filename: Optional[str] = None) -> str:
        """Export aggregated data and snapshots to JSON format.
        
        Args:
            filename: Optional custom filename for JSON export
            
        Returns:
            Path to exported JSON file
        """
        try:
            output_dir = Path('exports')
            output_dir.mkdir(exist_ok=True)

            if filename is None:
                filename = f"turbo_sync_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

            filepath = output_dir / filename

            with self.data_lock:
                export_data = {
                    'export_timestamp': datetime.utcnow().isoformat(),
                    'aggregated_data': self.aggregated_data,
                    'snapshots_count': len(self.snapshots),
                    'recent_snapshots': self.snapshots[-CONFIG['EXPORT_SNAPSHOT_LIMIT']:]
                }

            with open(filepath, 'w', encoding='utf-8') as jsonfile:
                json.dump(export_data, jsonfile, indent=2, ensure_ascii=False)

            logger.info(f'Data exported to JSON: {filepath}')
            return str(filepath)
        except Exception as e:
            logger.exception(f'Error exporting to JSON: {str(e)}')
            return ''

    def run_collection_cycle(self, cycles: int = 1) -> None:
        """Execute complete data collection cycle with snapshots.
        
        Args:
            cycles: Number of collection cycles to run
        """
        logger.info(f'Starting {cycles} collection cycle(s)')
        for cycle in range(cycles):
            logger.info(f'Collection cycle {cycle + 1}/{cycles}')
            self.parallel_fetch()
            self.create_snapshot()
            if cycle < cycles - 1:
                time.sleep(CONFIG['COLLECTION_INTERVAL'])
        logger.info(f'Completed {cycles} collection cycle(s)')

    def display_summary(self) -> None:
        """Display summary of collected data."""
        logger.info('=== Data Collection Summary ===')
        with self.data_lock:
            logger.info(f'Total data points collected: {len(self.aggregated_data)}')
            logger.info(f'Total snapshots stored: {len(self.snapshots)}')
            for chain, data in self.aggregated_data.items():
                logger.info(f'{chain.upper()}: {data}')


def main() -> None:
    """Main entry point for the Turbo Sync Go application."""
    logger.info('Starting Turbo Sync Go - Multi-chain DeFi Analytics')
    logger.info(f'Configuration loaded: {CONFIG}')

    aggregator = MultiChainAggregator()

    # Run collection cycles
    aggregator.run_collection_cycle(cycles=CONFIG['COLLECTION_CYCLES'])

    # Display summary
    aggregator.display_summary()

    # Export data
    csv_path = aggregator.export_to_csv()
    json_path = aggregator.export_to_json()

    logger.info(f'CSV export: {csv_path}')
    logger.info(f'JSON export: {json_path}')
    logger.info('Turbo Sync Go execution completed successfully')


if __name__ == '__main__':
    main()