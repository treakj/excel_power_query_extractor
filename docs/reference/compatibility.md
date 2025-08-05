# Compatibility Reference

This reference document provides detailed information about compatibility requirements, supported platforms, and version compatibility for Excel Power Query Extractor.

## Overview

Excel Power Query Extractor is designed to work across multiple platforms and with various Excel versions. This document outlines system requirements, compatibility matrices, and upgrade considerations.

## System Requirements

### Operating Systems

#### Windows
- **Supported Versions**: Windows 10, Windows 11, Windows Server 2016+
- **Architecture**: x64 (x86 support limited)
- **Excel Integration**: Full COM integration support

#### macOS
- **Supported Versions**: macOS 10.15+, macOS 11+, macOS 12+
- **Architecture**: Apple Silicon (M1/M2) and Intel
- **Excel Integration**: Limited (requires Excel for Mac 2016+)

#### Linux
- **Supported Distributions**: Ubuntu 20.04+, CentOS 8+, Debian 11+
- **Architecture**: x64
- **Excel Integration**: None (file-based processing only)

### Hardware Requirements

#### Minimum Requirements
- **CPU**: 2 cores
- **RAM**: 4 GB
- **Disk Space**: 1 GB free space
- **Display**: 1024x768 minimum resolution

#### Recommended Requirements
- **CPU**: 4+ cores
- **RAM**: 8+ GB
- **Disk Space**: 10+ GB free space (SSD recommended)
- **Display**: 1920x1080 recommended resolution

### Software Dependencies

#### Python
- **Supported Versions**: Python 3.8, 3.9, 3.10, 3.11
- **Required Packages**: 
  - pandas >= 1.3.0
  - openpyxl >= 3.0.0
  - lxml >= 4.6.0
  - networkx >= 2.6.0
  - jinja2 >= 3.0.0
  - pyyaml >= 5.4.0

#### Excel (Windows)
- **Supported Versions**: Excel 2016, Excel 2019, Excel 365
- **COM Integration**: Required for full Excel functionality
- **Macro Security**: Must allow programmatic access

#### Excel (macOS)
- **Supported Versions**: Excel for Mac 2016+
- **Limitations**: No COM integration, file-based processing only

## Excel File Format Compatibility

### Supported Formats

| Format | Extension | Read | Write | Notes |
|--------|-----------|------|-------|-------|
| Excel Workbook | .xlsx | ✅ | ✅ | Primary format |
| Excel Macro-Enabled Workbook | .xlsm | ✅ | ✅ | Supports macros |
| Excel Binary Workbook | .xlsb | ✅ | ❌ | Read-only |
| Excel 97-2003 Workbook | .xls | ⚠️ | ❌ | Limited support |

### Power Query Compatibility

| Power Query Version | Supported | Notes |
|---------------------|-----------|-------|
| Power Query M | ✅ | Full support |
| Power Query Editor | ✅ | Metadata extraction |
| Dataflows | ⚠️ | Limited support |
| Power BI Queries | ⚠️ | Partial support |

### M Language Features

| Feature | Supported | Version Required | Notes |
|---------|-----------|------------------|-------|
| Basic Functions | ✅ | All versions | Table, List, Text functions |
| Advanced Functions | ✅ | Excel 2019+ | DateTimeZone, Binary functions |
| Custom Functions | ✅ | All versions | User-defined functions |
