# 🤖 AI CAPTCHA Solver v2.0

A powerful, flexible tool that solves reCAPTCHA v2 image challenges on **any website** using GPT-4 Vision AI. Now with full custom selector support!

## ✨ Key Features

- 🌐 **Universal**: Works on any website with reCAPTCHA v2
- 🎯 **Custom Selectors**: Configure CSS/XPath selectors for different websites
- 📝 **Form Automation**: Automatically fill form fields before CAPTCHA
- 🔘 **Trigger Support**: Click buttons/links to reveal CAPTCHAs
- 🤖 **AI-Powered**: Uses GPT-4 Vision for accurate image recognition
- 💻 **Multiple Interfaces**: Web UI, REST API, and CLI
- 🔧 **Flexible Configuration**: Support for CSS, XPath, name, and ID selectors

## 🚀 Quick Start

### 1. Installation

```bash
# Clone the repository
git clone <your-repo>
cd ai-captcha-solver

# Install dependencies
pip install -r requirements.txt

# Set your OpenAI API key
export OPENAI_API_KEY="your-api-key-here"
```

### 2. Start the Server

```bash
python captcha_solver.py
```

Server will start at `http://localhost:8000`

### 3. Use the Web Interface

Open your browser and navigate to `http://localhost:8000`

## 📚 Usage Examples

### Web Interface

1. **Basic Usage**: Enter URL and click "Solve CAPTCHA"
2. **Advanced Settings**: Click "Advanced Settings" to configure:
   - Form fields to fill
   - Trigger elements to click
   - Custom selector types
   - Timing adjustments

#### Quick Presets

The web interface includes presets for common websites:
- **NYC Towed Vehicle**: Pre-configured for NYC's towed vehicle lookup

### CLI Usage

#### Basic Example
```bash
python cli_solver.py --url https://example.com/form
```

#### With Form Fields (CSS Selectors)
```bash
python cli_solver.py \
  --url https://example.com/contact \
  --form-fields '{"#email": "test@test.com", "#name": "John Doe"}'
```

#### With Trigger Element (XPath)
```bash
python cli_solver.py \
  --url https://example.com \
  --trigger '//button[@id="show-captcha"]' \
  --trigger-type xpath
```

#### NYC Towed Vehicle Example
```bash
python cli_solver.py \
  --url https://nycserv.nyc.gov/NYCServWeb/NYCSERVMain \
  --trigger '//img[@alt="Locate Towed Vehicle"]/parent::a' \
  --trigger-type xpath \
  --form-fields '{"searchplate": "ABC1234"}' \
  --field-type name
```

#### Complete Example with All Options
```bash
python cli_solver.py \
  --url https://example.com/form \
  --trigger '#submit-btn' \
  --trigger-type css \
  --form-fields '{"#username": "john", "#email": "john@example.com"}' \
  --field-type css \
  --captcha-selector '.g-recaptcha' \
  --wait-before 3 \
  --wait-after 2 \
  --json
```

### REST API Usage

#### Simple Request
```bash
curl -X POST http://localhost:8000/solve \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}'
```

#### Request with Custom Selectors
```bash
curl -X POST http://localhost:8000/solve \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://example.com/form",
    "trigger_selector": "#show-captcha",
    "trigger_type": "css",
    "form_fields": {
      "#email": "test@test.com",
      "#phone": "1234567890"
    },
    "field_selector_type": "css",
    "wait_before_captcha": 2,
    "wait_after_form": 1
  }'
```

#### Python Requests Example
```python
import requests

response = requests.post(
    "http://localhost:8000/solve",
    json={
        "url": "https://example.com",
        "trigger_selector": "//button[@class='submit']",
        "trigger_type": "xpath",
        "form_fields": {
            "email": "test@example.com",
            "name": "John Doe"
        },
        "field_selector_type": "name"
    }
)

result = response.json()
print(f"Status: {result['status']}")
print(f"Tiles selected: {result['tiles_selected']}")
```

## 🔧 Configuration Options

### API Request Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `url` | string | **required** | Target URL with reCAPTCHA |
| `captcha_selector` | string | `.g-recaptcha` | CSS selector for CAPTCHA div |
| `trigger_selector` | string | `null` | Selector for element to click |
| `trigger_type` | string | `css` | Selector type: `css` or `xpath` |
| `form_fields` | object | `null` | Form fields to fill: `{selector: value}` |
| `field_selector_type` | string | `css` | Field selector type: `css`, `xpath`, `name`, `id` |
| `wait_before_captcha` | int | `2` | Seconds to wait before CAPTCHA interaction |
| `wait_after_form` | int | `1` | Seconds to wait after filling form |

### Selector Types

**CSS Selectors** (most common):
- `#email` - ID selector
- `.submit-button` - Class selector
- `input[name="email"]` - Attribute selector
- `form > input` - Child selector

**XPath** (for complex elements):
- `//button[@id="submit"]` - Element with ID
- `//img[@alt="Click me"]/parent::a` - Parent of image
- `//div[contains(@class, 'captcha')]` - Contains class

**Name Attribute**:
- `email` - Finds element with `name="email"`
- `searchplate` - For `<input name="searchplate">`

**ID Attribute**:
- `submit-btn` - Finds element with `id="submit-btn"`

## 📁 File Structure

```
.
├── captcha_solver.py       # Main FastAPI server
├── cli_solver.py          # Command-line interface
├── index.html             # Web interface
├── requirements.txt       # Python dependencies
├── tiles/                 # Generated CAPTCHA tile images
│   ├── tile0.png
│   ├── tile1.png
│   ├── ...
│   └── metadata.json      # Solve metadata
└── README.md
```

## 🔍 How It Works

1. **Navigation**: Selenium navigates to the target URL
2. **Form Filling**: (Optional) Fill specified form fields
3. **Trigger**: (Optional) Click element to reveal CAPTCHA
4. **Detection**: Locate reCAPTCHA iframe and checkbox
5. **Activation**: Click checkbox to trigger image challenge
6. **Extraction**: Screenshot each CAPTCHA tile
7. **AI Analysis**: GPT-4 Vision analyzes each tile
8. **Selection**: Click tiles identified by AI
9. **Verification**: Submit and verify solution

## 🎯 API Endpoints

### `GET /`
Serves the web interface

### `POST /solve`
Solve CAPTCHA on specified URL

**Request Body**:
```json
{
  "url": "https://example.com",
  "trigger_selector": "#show-captcha",
  "trigger_type": "css",
  "form_fields": {"#email": "test@test.com"},
  "field_selector_type": "css",
  "wait_before_captcha": 2,
  "wait_after_form": 1
}
```

**Response**:
```json
{
  "status": "success",
  "prompt": "Select all images with traffic lights",
  "tiles_selected": 3,
  "selected_indices": [0, 3, 7],
  "metadata": {
    "url": "https://example.com",
    "custom_selectors": {...},
    "recaptcha": {...},
    "challenge": {...},
    "ai_selection": [0, 3, 7],
    "success": true
  }
}
```

### `GET /health`
Health check endpoint

### `GET /api`
API information and documentation

## ⚙️ Environment Variables

```bash
# Required
export OPENAI_API_KEY="sk-..."

# Optional
export PORT=8000
```

## 🛠️ CLI Options

```bash
python cli_solver.py --help

Options:
  --url URL              Target URL (required)
  --trigger SELECTOR     Trigger element selector
  --trigger-type TYPE    Trigger selector type (css|xpath)
  --form-fields JSON     Form fields to fill
  --field-type TYPE      Field selector type (css|xpath|name|id)
  --captcha-selector     reCAPTCHA container selector
  --wait-before SECS     Wait before CAPTCHA interaction
  --wait-after SECS      Wait after form filling
  --api URL             API server URL
  --json                Output raw JSON
```

## 📊 Response Status Codes

- `success` - CAPTCHA solved successfully
- `failed` - CAPTCHA failed (AI selected wrong tiles)
- `no_challenge` - No image challenge appeared (checkbox passed)
- `error` - Technical error occurred

## 🚨 Common Issues

### Browser Driver Issues
```bash
# Update ChromeDriver
pip install --upgrade webdriver-manager
```

### OpenAI API Key Not Set
```bash
export OPENAI_API_KEY="your-key-here"
```

### Element Not Found
- Verify selectors using browser DevTools
- Try different selector types (CSS vs XPath)
- Increase wait times if page loads slowly

### CAPTCHA Verification Failed
- Check if AI selected correct tiles (view `tiles/` folder)
- Some CAPTCHAs are ambiguous - try again
- Ensure page isn't detecting automation

## 📝 Example Configurations

### Generic Contact Form
```json
{
  "url": "https://example.com/contact",
  "form_fields": {
    "#name": "John Doe",
    "#email": "john@example.com",
    "#message": "Hello world"
  },
  "trigger_selector": "#submit",
  "trigger_type": "css"
}
```

### Login Form with CAPTCHA
```json
{
  "url": "https://example.com/login",
  "form_fields": {
    "username": "john_doe",
    "password": "secret123"
  },
  "field_selector_type": "name"
}
```

### Custom CAPTCHA Container
```json
{
  "url": "https://example.com",
  "captcha_selector": "#custom-recaptcha-div",
  "wait_before_captcha": 5
}
```

## 🔐 Security & Ethics

⚠️ **Educational Purposes Only**

This tool is designed for:
- Testing your own websites
- Educational research
- Accessibility testing
- Automated testing environments

Do NOT use for:
- Bypassing legitimate security measures
- Automated spam or abuse
- Unauthorized access attempts

## 📄 License

For educational and research purposes only.

## 🤝 Contributing

Contributions welcome! Please test thoroughly before submitting PRs.

## 🆘 Support

For issues or questions:
1. Check this README
2. Review example configurations
3. Test with simple cases first
4. Open an issue with full error details

## 🎓 Advanced Tips

### Debugging Selectors
Use browser DevTools Console:
```javascript
// Test CSS selector
document.querySelector('#email')

// Test XPath
$x('//button[@id="submit"]')
```

### Optimizing Wait Times
- Increase `wait_before_captcha` for slow-loading pages
- Increase `wait_after_form` if CAPTCHA doesn't appear immediately
- Decrease for faster sites to improve speed

### Handling Dynamic Content
For JavaScript-heavy sites, increase wait times or add additional triggers to ensure content loads before CAPTCHA interaction.

---

**Version**: 2.0  
**Last Updated**: 2024  
**Status**: Active Development