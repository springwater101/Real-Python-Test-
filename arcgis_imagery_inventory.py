"""
ArcGIS Portal Imagery Layer Inventory Script

This script connects to ArcGIS Portal 11.3+ using token authentication,
finds all published Imagery Layers, and exports their metadata to an Excel file.

Required Fields in Export:
- Name of the Imagery Layer
- URL of the Imagery Layer
- Summary
- Description
- Source
- Owner
- Tags

Author: Generated for ArcGIS Portal Inventory
Date: 2026-01-09
"""

import os
import sys
from datetime import datetime
from arcgis.gis import GIS
from arcgis.mapping import ImageryLayer
import pandas as pd


def connect_to_portal(portal_url, token):
    """
    Connect to ArcGIS Portal using token authentication.

    Args:
        portal_url (str): The URL of the ArcGIS Portal (e.g., 'https://portal.example.com/portal')
        token (str): The authentication token for Portal access

    Returns:
        GIS: Connected GIS object
    """
    try:
        print(f"Connecting to Portal at: {portal_url}")
        gis = GIS(portal_url, token=token)
        print(f"Successfully connected as: {gis.properties.user.username}")
        return gis
    except Exception as e:
        print(f"Error connecting to Portal: {str(e)}")
        sys.exit(1)


def find_imagery_layers(gis, max_items=1000):
    """
    Search for all Imagery Layers in the Portal.

    Args:
        gis (GIS): Connected GIS object
        max_items (int): Maximum number of items to retrieve (default: 1000)

    Returns:
        list: List of imagery layer items
    """
    try:
        print("\nSearching for Imagery Layers...")

        # Search for all Imagery Layers
        # Item types for imagery: 'Image Service', 'Imagery Layer'
        imagery_layers = gis.content.search(
            query="",
            item_type="Imagery Layer",
            max_items=max_items
        )

        # Also search for Image Services (legacy)
        image_services = gis.content.search(
            query="",
            item_type="Image Service",
            max_items=max_items
        )

        # Combine both lists and remove duplicates
        all_imagery = imagery_layers + image_services
        unique_imagery = list({item.id: item for item in all_imagery}.values())

        print(f"Found {len(unique_imagery)} Imagery Layer(s)")
        return unique_imagery

    except Exception as e:
        print(f"Error searching for imagery layers: {str(e)}")
        return []


def extract_imagery_metadata(imagery_items):
    """
    Extract metadata from imagery layer items.

    Args:
        imagery_items (list): List of imagery layer items

    Returns:
        list: List of dictionaries containing metadata
    """
    metadata_list = []

    print("\nExtracting metadata from imagery layers...")

    for idx, item in enumerate(imagery_items, 1):
        try:
            print(f"Processing {idx}/{len(imagery_items)}: {item.title}")

            # Get the URL - handle different item types
            url = ""
            if hasattr(item, 'url') and item.url:
                url = item.url
            elif hasattr(item, 'access') and hasattr(item, 'id'):
                # Construct URL from item ID
                portal_url = item._gis.url
                url = f"{portal_url}/sharing/rest/content/items/{item.id}"

            # Extract tags as comma-separated string
            tags = ", ".join(item.tags) if item.tags else ""

            # Get description and summary
            description = item.description if hasattr(item, 'description') and item.description else ""
            snippet = item.snippet if hasattr(item, 'snippet') and item.snippet else ""

            # Try to get source information
            source = ""
            if hasattr(item, 'properties') and item.properties:
                source = item.properties.get('source', '')

            # If source not in properties, check item metadata
            if not source and hasattr(item, 'metadata') and item.metadata:
                try:
                    # Sometimes source is in metadata
                    source = item.metadata.get('source', '')
                except:
                    pass

            # Get owner
            owner = item.owner if hasattr(item, 'owner') else ""

            metadata = {
                'Name': item.title,
                'URL': url,
                'Summary': snippet,
                'Description': description,
                'Source': source,
                'Owner': owner,
                'Tags': tags
            }

            metadata_list.append(metadata)

        except Exception as e:
            print(f"  Warning: Error processing item {item.title}: {str(e)}")
            continue

    print(f"\nSuccessfully extracted metadata for {len(metadata_list)} imagery layer(s)")
    return metadata_list


def export_to_excel(metadata_list, output_filename=None):
    """
    Export metadata to Excel file.

    Args:
        metadata_list (list): List of dictionaries containing metadata
        output_filename (str): Output Excel filename (optional)

    Returns:
        str: Path to the created Excel file
    """
    try:
        if not output_filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"arcgis_imagery_inventory_{timestamp}.xlsx"

        # Ensure .xlsx extension
        if not output_filename.endswith('.xlsx'):
            output_filename += '.xlsx'

        print(f"\nExporting to Excel: {output_filename}")

        # Create DataFrame
        df = pd.DataFrame(metadata_list)

        # Reorder columns to match requested order
        columns_order = ['Name', 'URL', 'Summary', 'Description', 'Source', 'Owner', 'Tags']
        df = df[columns_order]

        # Export to Excel with formatting
        with pd.ExcelWriter(output_filename, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Imagery Layers', index=False)

            # Get the worksheet to apply formatting
            worksheet = writer.sheets['Imagery Layers']

            # Auto-adjust column widths
            for idx, col in enumerate(df.columns):
                max_length = max(
                    df[col].astype(str).apply(len).max(),
                    len(col)
                )
                # Set a reasonable max width
                max_length = min(max_length, 100)
                worksheet.column_dimensions[chr(65 + idx)].width = max_length + 2

        print(f"Successfully exported to: {output_filename}")
        return output_filename

    except Exception as e:
        print(f"Error exporting to Excel: {str(e)}")
        sys.exit(1)


def main():
    """
    Main function to run the imagery layer inventory process.
    """
    print("=" * 60)
    print("ArcGIS Portal Imagery Layer Inventory Tool")
    print("=" * 60)

    # Get Portal URL from user or environment variable
    portal_url = os.environ.get('ARCGIS_PORTAL_URL')
    if not portal_url:
        portal_url = input("Enter ArcGIS Portal URL (e.g., https://portal.example.com/portal): ").strip()

    # Get Token from user or environment variable
    token = os.environ.get('ARCGIS_TOKEN')
    if not token:
        token = input("Enter your ArcGIS Portal Token: ").strip()

    if not portal_url or not token:
        print("Error: Portal URL and Token are required!")
        sys.exit(1)

    # Optional: Get output filename
    output_file = input("Enter output Excel filename (press Enter for default): ").strip()
    if not output_file:
        output_file = None

    # Connect to Portal
    gis = connect_to_portal(portal_url, token)

    # Find all imagery layers
    imagery_items = find_imagery_layers(gis)

    if not imagery_items:
        print("\nNo imagery layers found in the Portal.")
        sys.exit(0)

    # Extract metadata
    metadata_list = extract_imagery_metadata(imagery_items)

    if not metadata_list:
        print("\nNo metadata could be extracted.")
        sys.exit(1)

    # Export to Excel
    excel_file = export_to_excel(metadata_list, output_file)

    print("\n" + "=" * 60)
    print("Inventory Complete!")
    print(f"Total Imagery Layers: {len(metadata_list)}")
    print(f"Excel File: {excel_file}")
    print("=" * 60)


if __name__ == "__main__":
    main()
