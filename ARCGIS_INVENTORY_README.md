# ArcGIS Portal Imagery Layer Inventory Tool

A Python script to inventory all Imagery Layers published in ArcGIS Portal 11.3+ and export their metadata to Excel.

## Features

- **Token Authentication**: Securely connects to ArcGIS Portal using token-based authentication
- **Comprehensive Search**: Finds all Imagery Layers and Image Services in the Portal
- **Detailed Metadata Export**: Extracts and exports:
  - Name of the Imagery Layer
  - URL of the Imagery Layer
  - Summary
  - Description
  - Source
  - Owner
  - Tags
- **Excel Export**: Generates a formatted Excel spreadsheet with auto-adjusted column widths

## Requirements

- Python 3.7 or higher
- ArcGIS Portal 11.3 or higher
- Valid ArcGIS Portal authentication token

## Installation

1. **Clone or download this repository**

2. **Install required Python packages:**

   ```bash
   pip install -r arcgis_requirements.txt
   ```

   Or install packages individually:
   ```bash
   pip install arcgis>=2.0.0 pandas>=1.3.0 openpyxl>=3.0.0
   ```

## Getting Your ArcGIS Portal Token

To obtain a token for authentication:

### Method 1: Via Portal UI (Generate Token Page)
1. Navigate to: `https://your-portal.com/portal/sharing/rest/generateToken`
2. Enter your username and password
3. Set a reasonable expiration time (e.g., 60 minutes)
4. Click "Generate Token"
5. Copy the generated token

### Method 2: Via ArcGIS Pro
1. Open ArcGIS Pro
2. Go to Project → Portals
3. Manage your Portal connection
4. Use Python to generate a token programmatically

### Method 3: Via REST API
```bash
curl -X POST "https://your-portal.com/portal/sharing/rest/generateToken" \
  -d "username=your_username" \
  -d "password=your_password" \
  -d "referer=https://your-portal.com" \
  -d "f=json"
```

## Usage

### Basic Usage (Interactive Mode)

Run the script and provide credentials when prompted:

```bash
python arcgis_imagery_inventory.py
```

You will be prompted to enter:
1. ArcGIS Portal URL (e.g., `https://portal.example.com/portal`)
2. Authentication Token
3. Output Excel filename (optional - press Enter for auto-generated name)

### Using Environment Variables

For automation or repeated use, set environment variables:

**Linux/Mac:**
```bash
export ARCGIS_PORTAL_URL="https://portal.example.com/portal"
export ARCGIS_TOKEN="your_token_here"
python arcgis_imagery_inventory.py
```

**Windows (Command Prompt):**
```cmd
set ARCGIS_PORTAL_URL=https://portal.example.com/portal
set ARCGIS_TOKEN=your_token_here
python arcgis_imagery_inventory.py
```

**Windows (PowerShell):**
```powershell
$env:ARCGIS_PORTAL_URL="https://portal.example.com/portal"
$env:ARCGIS_TOKEN="your_token_here"
python arcgis_imagery_inventory.py
```

## Output

The script generates an Excel file with the following structure:

| Name | URL | Summary | Description | Source | Owner | Tags |
|------|-----|---------|-------------|--------|-------|------|
| Imagery Layer 1 | https://... | Brief summary | Full description | Data source | username | tag1, tag2 |
| Imagery Layer 2 | https://... | Brief summary | Full description | Data source | username | tag3, tag4 |

### Output Filename

- **Default**: `arcgis_imagery_inventory_YYYYMMDD_HHMMSS.xlsx`
- **Custom**: Specify your own filename when prompted

## Script Behavior

1. **Connection**: Connects to Portal using provided URL and token
2. **Search**: Searches for all "Imagery Layer" and "Image Service" items
3. **Deduplication**: Removes duplicate entries
4. **Metadata Extraction**: Extracts all requested fields for each layer
5. **Excel Export**: Creates formatted Excel file with auto-adjusted columns
6. **Summary**: Displays count of layers found and location of output file

## Troubleshooting

### Connection Issues

**Error: "Error connecting to Portal"**
- Verify Portal URL is correct and accessible
- Ensure token is valid and not expired
- Check network connectivity

### Token Expired

Tokens have an expiration time. If you get authentication errors:
1. Generate a new token
2. Use a longer expiration time for large inventories

### No Imagery Layers Found

**If script returns 0 results:**
- Verify you have permissions to view imagery layers in Portal
- Check if imagery layers exist in the Portal
- Confirm you're searching the correct Portal instance

### Missing Metadata Fields

Some fields (especially "Source") may be empty if:
- The metadata was not populated when the layer was published
- You don't have permissions to view all metadata
- The field doesn't exist for that particular layer type

## Customization

### Modify Search Criteria

Edit the `find_imagery_layers()` function to change search parameters:

```python
imagery_layers = gis.content.search(
    query="owner:specific_user",  # Add filters
    item_type="Imagery Layer",
    max_items=1000
)
```

### Add Additional Metadata Fields

Modify the `extract_imagery_metadata()` function to include more fields:

```python
metadata = {
    'Name': item.title,
    'URL': url,
    'Created': item.created,  # Add new field
    'Modified': item.modified,  # Add new field
    # ... existing fields ...
}
```

## Supported ArcGIS Portal Versions

- ArcGIS Portal 11.3 and higher
- ArcGIS Enterprise 11.3 and higher
- Should also work with ArcGIS Online (modify authentication as needed)

## Security Notes

- **Never commit tokens to version control**
- Tokens should be treated as passwords
- Use environment variables for production use
- Consider implementing token refresh for long-running scripts
- Use short-lived tokens when possible

## License

This script is provided as-is for use with ArcGIS Portal environments.

## Support

For issues or questions:
1. Check Portal connectivity and permissions
2. Verify Python package versions
3. Review ArcGIS API for Python documentation: https://developers.arcgis.com/python/

## Version History

- **1.0.0** (2026-01-09): Initial release
  - Token-based authentication
  - Imagery Layer and Image Service search
  - Excel export with 7 metadata fields
