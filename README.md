# Bitcoin Dashboard

A comprehensive web-based dashboard for managing and monitoring Bitcoin Core nodes. This application provides an intuitive interface for wallet management, blockchain exploration, transaction monitoring, and node health tracking.

## Features

### 🏥 Node Health Monitoring
- Real-time node status and uptime tracking
- Network connection statistics (inbound/outbound)
- Blockchain synchronization progress
- Mempool statistics
- Node version information

### 💰 Wallet Management
- Multi-wallet support
- View balances across all wallets
- Generate new Bitcoin addresses (legacy, P2SH-SegWit, Bech32)
- Send Bitcoin transactions
- View UTXOs (Unspent Transaction Outputs)
- Transaction history with detailed information
- Fund wallets (regtest mining or testnet faucet)

### 🔍 Block Explorer
- Browse recent blocks
- View detailed block information
- Search transactions by TXID
- Explore transaction details
- Block height and hash lookup

### ⏱️ Mempool Monitor
- View pending transactions
- Monitor mempool size and usage
- Real-time mempool statistics

## Tech Stack

### Backend
- **Django 4.2+** - Web framework
- **Django REST Framework** - API endpoints
- **Celery** - Asynchronous task processing
- **Redis** - Caching and message broker
- **PostgreSQL** - Database

### Frontend
- **HTML/CSS/JavaScript** - UI components
- **QRCode.js** - QR code generation for addresses

### Infrastructure
- **Docker & Docker Compose** - Containerization
- **Bitcoin Core** - Bitcoin node (regtest mode)
- **Gunicorn** - WSGI HTTP server

### Bitcoin Integration
- **python-bitcoinrpc** - Bitcoin Core RPC client

## Prerequisites

- Docker and Docker Compose
- Python 3.13+ (if running without Docker)
- Bitcoin Core node (included in docker-compose)

## Installation

### Using Docker (Recommended)

1. **Clone the repository**
```bash
git clone <repository-url>
cd bitcoin-dashboard
```

2. **Start the services**
```bash
docker-compose up -d
```

This will start:
- Bitcoin Core node (regtest mode) on port 18443
- PostgreSQL database on port 5432

3. **Set up the Django application**
```bash
cd django
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r ../requirements.txt
```

4. **Run migrations**
```bash
python manage.py migrate
```

5. **Start the development server**
```bash
python manage.py runserver
```

6. **Access the dashboard**
Open your browser and navigate to: `http://127.0.0.1:8000`

### Manual Installation

If you prefer to run without Docker:

1. **Install Bitcoin Core**
   - Download from [bitcoin.org](https://bitcoin.org/en/download)
   - Configure for regtest mode

2. **Install PostgreSQL**
   - Set up a database named `btc_dashboard`

3. **Install Redis**
   - Required for Celery task queue

4. **Follow steps 3-6 from Docker installation**

## Configuration

### Bitcoin RPC Settings

Edit `django/btc_dashboard/settings.py`:

```python
BITCOIN_RPC = {
    "HOST": "127.0.0.1",
    "PORT": "18443",      # 18443 for regtest, 8332 for mainnet
    "USER": "rpcuser",
    "PASSWORD": "rpcpass",
}
```

### Database Configuration

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'btc_dashboard',
        'USER': 'postgres',
        'PASSWORD': 'postgres',
        'HOST': '127.0.0.1',
        'PORT': '5432',
    }
}
```

## Usage

### Creating a Wallet

1. Navigate to the Wallet page
2. Click "Create New Wallet"
3. Enter a wallet name
4. The wallet will be created on your Bitcoin node

### Funding a Wallet (Regtest)

1. Select a wallet
2. Click "Fund Wallet"
3. Specify number of blocks to mine (default: 101 for mature coinbase)
4. Funds will be available after mining

### Sending Bitcoin

1. Go to the Wallet page
2. Select the source wallet
3. Enter recipient address and amount
4. Click "Send Transaction"
5. Transaction ID will be displayed upon success

### Exploring Blocks

1. Navigate to the Block Explorer
2. Browse recent blocks
3. Click on any block to view details
4. Search for transactions using TXID

## API Endpoints

### Node Health
- `GET /api/health/` - Get node health information

### Wallet Management
- `GET /api/wallet/balance/` - Get wallet balances
- `GET /api/wallet/utxos/` - List UTXOs
- `POST /api/wallet/create/` - Create new wallet
- `POST /api/wallet/fund/` - Fund wallet (regtest/testnet)
- `POST /api/wallet/mine/` - Mine blocks (regtest only)

### Address Management
- `GET /api/wallet/addresses/` - List all addresses
- `POST /api/wallet/addresses/new/` - Generate new address

### Transactions
- `GET /api/wallet/transactions/` - List transactions
- `GET /api/wallet/transactions/<txid>/` - Get transaction details
- `POST /api/wallet/send/` - Send Bitcoin

### Block Explorer
- `GET /api/explorer/blocks/` - List recent blocks
- `GET /api/explorer/block/<hash_or_height>/` - Get block details
- `GET /api/explorer/tx/<txid>/` - Get transaction details

### Mempool
- `GET /api/mempool/info/` - Get mempool information

## Project Structure

```
bitcoin-dashboard/
├── django/
│   ├── btc_dashboard/          # Django project settings
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   ├── wallet/                 # Wallet app (API endpoints)
│   │   ├── rpc_client.py      # Bitcoin RPC client
│   │   ├── views.py           # API views
│   │   └── urls.py            # API routes
│   ├── dashboard/              # Dashboard app (UI views)
│   │   ├── views.py
│   │   └── urls.py
│   ├── templates/              # HTML templates
│   │   ├── base.html
│   │   └── dashboard/
│   │       ├── home.html
│   │       ├── health.html
│   │       ├── wallet.html
│   │       ├── explorer.html
│   │       └── mempool.html
│   ├── static/                 # Static files (CSS, JS)
│   └── manage.py
├── docker-compose.yml          # Docker services configuration
├── requirements.txt            # Python dependencies
└── README.md
```

## Development

### Running Celery Worker (Optional)

For background tasks:

```bash
celery -A btc_dashboard worker -l info
```

### Running Celery Beat (Optional)

For scheduled tasks:

```bash
celery -A btc_dashboard beat -l info
```

## Troubleshooting

### Cannot connect to Bitcoin RPC

- Ensure Bitcoin Core is running
- Verify RPC credentials in `settings.py`
- Check that the RPC port is correct (18443 for regtest)

### Database connection errors

- Ensure PostgreSQL is running
- Verify database credentials
- Run migrations: `python manage.py migrate`

### Wallet not found errors

- Create a wallet first using the UI or API
- Ensure the wallet name is correct

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is open source and available under the MIT License.

## Acknowledgments

- Built with Django and Django REST Framework
- Bitcoin Core for blockchain functionality
- Bitcoin community for documentation and support
