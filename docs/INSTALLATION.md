# Installation Guide

## Prerequisites

- Python 3.8 or higher
- pip package manager
- Git (for version control)

## Installation Steps

### 1. Clone the Repository
```bash
git clone <repository-url>
cd stock-market-analytics
```

### 2. Create Virtual Environment (Recommended)
```bash
# Using venv
python -m venv venv

# Activate on Windows
venv\Scripts\activate

# Activate on macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Verify Installation
```bash
python -c "import pandas, numpy, sklearn, yfinance; print('All packages installed successfully!')"
```

## Configuration

1. Review `config/config.json` for project settings
2. Modify `config/stock_universe.json` to customize stock universe
3. Set up any required API keys (if using external data sources)

## Troubleshooting

### Common Issues

1. **Module Import Errors**: Ensure you're in the project root directory
2. **Permission Errors**: Check file/directory permissions
3. **Network Issues**: Verify internet connection for data downloads

### Getting Help

- Check documentation in `docs/` directory
- Review code comments and docstrings
- Contact team members for project-specific questions
