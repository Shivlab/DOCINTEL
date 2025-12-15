# Setup Guide

## Virtual Environment Created ✓

A virtual environment has been created and all dependencies are installed!

## Quick Start

### Option 1: Use the Virtual Environment (Recommended)

Activate the virtual environment:
```bash
source venv/bin/activate
```

Then run the dataset generator:
```bash
python generate_dataset.py
```

When done, deactivate:
```bash
deactivate
```

### Option 2: Use the Activation Script

Run the helper script:
```bash
source activate_venv.sh
```

This will activate the environment and show you're ready to go!

## Installed Dependencies

✓ pandas (2.3.3) - For CSV generation
✓ requests (2.32.5) - For API calls
✓ pdf2image (1.17.0) - For PDF processing
✓ Pillow (12.0.0) - For image handling

## Environment Variables

Make sure your API key is set:
```bash
export OPENROUTER_API_KEY="your-api-key-here"
```

Or it will use the key from `qwen.py` if already configured.

## Verify Installation

Test that everything works:
```bash
source venv/bin/activate
python -c "import pandas, requests, pdf2image, PIL; print('✓ All dependencies loaded successfully!')"
```

## Next Steps

1. **Organize your images** in folders:
   - aadharfront_images/
   - aadharback_images/
   - pan_images/
   - passportfront_images/
   - passportback_images/

2. **Run the generator**:
   ```bash
   source venv/bin/activate
   python generate_dataset.py
   ```

3. **Check the output**:
   - dataset.csv (your generated dataset)
   - dataset_errors.log (any errors)

## Troubleshooting

**Virtual environment not activating?**
```bash
# Make sure you're in the project directory
cd /path/to/your/project
source venv/bin/activate
```

**Dependencies not found?**
```bash
# Reinstall dependencies
source venv/bin/activate
pip install -r requirements.txt
```

**Permission errors?**
```bash
# Make activation script executable
chmod +x activate_venv.sh
```

## Files Created

- `venv/` - Virtual environment directory
- `requirements.txt` - Python dependencies
- `activate_venv.sh` - Helper activation script
- `SETUP.md` - This file

## Ready to Go! 🚀

Your environment is set up and ready. Just run:
```bash
source venv/bin/activate
python generate_dataset.py
```

See `QUICKSTART.md` for usage examples!
