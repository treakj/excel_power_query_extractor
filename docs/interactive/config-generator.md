# Configuration Generator

This section provides guidance on using the configuration generator to create customized `Excel Power Query Extractor` configuration files. This tool helps you quickly set up configurations for different environments and use cases without manually editing YAML files.

## Overview

The configuration generator is a Python script that automates the creation of `YAML` configuration files and environment variable `.env` files. It allows you to generate predefined configurations for common scenarios like development, production, high-security, and performance-optimized environments.

## Usage

### Generating Sample Configurations

To generate a set of predefined sample configuration files, run the `generate_config_samples.py` script located in the `docs/scripts` directory:

```bash
python docs/scripts/generate_config_samples.py
```

This script will create the following files in the `_static/generated` directory:

- `development.yaml`
- `production.yaml`
- `high-security.yaml`
- `performance.yaml`
- `docker.yaml`
- `development.env`
- `production.env`
- `docker.env`

You can then copy these files to your `config/` directory or use them as a reference.

### Example: Generated `development.yaml`

```yaml
# _static/generated/development.yaml
application:
  name: "Excel Power Query Extractor"
  version: "1.0.0"
  environment: "development"
  debug_mode: True
processing:
  max_file_size_mb: 25
  timeout_seconds: 900
  concurrent_files: 2
logging:
  level: "DEBUG"
  console_enabled: True
  console_format: "colored"
  file_enabled: True
caching:
  enabled: True
  ttl_hours: 1
  max_size_mb: 100
security:
  scan_enabled: True
  enable_audit_logging: False
```

### Example: Generated `production.env`

```bash
# _static/generated/production.env
# Production Environment Variables
EXCEL_PQ_ENV=production
EXCEL_PQ_LOG_LEVEL=WARNING
EXCEL_PQ_MAX_FILE_SIZE_MB=100
EXCEL_PQ_TIMEOUT_SECONDS=3600
EXCEL_PQ_CONCURRENT_FILES=10
EXCEL_PQ_CACHE_ENABLED=true
EXCEL_PQ_SECURITY_SCAN_ENABLED=true
EXCEL_PQ_AUDIT_LOGGING_ENABLED=true
```

## Customizing Generated Configurations

The `generate_config_samples.py` script can be modified to generate custom configurations tailored to your specific needs. You can:

- **Modify existing templates**: Adjust the values within the `dev_config`, `prod_config`, etc., dictionaries in the script.
- **Add new templates**: Define new dictionaries for additional configuration scenarios.
- **Add interactive prompts**: Enhance the script to ask for user input to dynamically generate configurations.

### Adding Interactive Prompts (Advanced)

You can extend the `generate_config_samples.py` script to include interactive prompts using libraries like `inquirer` or `click` to guide users through configuration generation.

**Example (Conceptual using `inquirer`):**

```python
# Modified docs/scripts/generate_config_samples.py
import inquirer
import yaml
from pathlib import Path

def interactive_config_generator():
    questions = [
        inquirer.List('environment',
                      message="Which environment configuration do you need?",
                      choices=['development', 'production', 'security-focused', 'performance-optimized']),
        inquirer.Confirm('enable_caching',
                         message="Enable caching?",
                         default=True),
        inquirer.Text('max_file_size',
                      message="Maximum file size for processing (MB)",
                      default='50'),
    ]
    
    answers = inquirer.prompt(questions)
    
    # Based on answers, construct the config dictionary
    generated_config = {
        "application": {
            "environment": answers['environment']
        },
        "processing": {
            "max_file_size_mb": int(answers['max_file_size'])
        },
        "caching": {
            "enabled": answers['enable_caching']
        }
    }
    
    output_path = Path(f"_static/generated/custom_{answers['environment']}.yaml")
    with open(output_path, 'w') as f:
        yaml.dump(generated_config, f, default_flow_style=False, indent=2)
    print(f"Generated custom config: {output_path}")

if __name__ == "__main__":
    # create_sample_configs() # Keep this if you want to generate default samples too
    interactive_config_generator()
    print("Configuration samples generated successfully!")
```

To use the `inquirer` library, you would need to install it:
```bash
pip install inquirer
```

## Best Practices for Configuration Generation

- **Version Control**: Keep your configuration generation scripts under version control.
- **Validation**: Always validate generated configurations using `excel-pq-extractor config validate`.
- **Security**: Be cautious when generating configurations with sensitive information. Avoid hardcoding secrets.
- **Documentation**: Document any custom logic or interactive prompts added to the generator.

## Troubleshooting

### Script Execution Errors

- **`ModuleNotFoundError`**: Ensure all required Python packages (e.g., `PyYAML`, `inquirer`) are installed.
- **`PermissionError`**: Check if the script has write permissions to the `_static/generated` directory.
- **YAML Syntax Errors**: If you manually modify the script's config dictionaries, ensure valid YAML syntax.

### Generated Config Issues

- **Invalid Configuration**: Use `excel-pq-extractor config validate <path_to_generated_config.yaml>` to check for errors.
- **Unexpected Values**: Review the `generate_config_samples.py` script to understand how values are being set.

## Resources

- [Configuration Schema Reference](../reference/configuration-schema.md)
- [CLI Reference](../user/cli-reference.md)
- [Python `PyYAML` Documentation](https://pyyaml.org/wiki/PyYAMLDocumentation)
- [Python `inquirer` Library](https://github.com/magmax/python-inquirer)