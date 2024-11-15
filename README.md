

# Quiz Automation Tool

This project automates the process of logging in to a quiz platform, extracting questions and answers, analyzing them using AI, and submitting responses. It is designed to work efficiently with platforms requiring frequent quizzes.

## Features

- **Browser Automation**: Uses Selenium to interact with the quiz platform.
- **AI Integration**: Leverages the Groq AI model for analyzing and answering quiz questions.
- **Dynamic Question Parsing**: Handles text and LaTeX-based content.
- **Option Selection**: Automatically selects and submits answers based on AI recommendations.
- **Quiz Progress Tracking**: Monitors and completes multiple quizzes in a session.

## Note

⚠️ **This tool is specifically configured to work with the GRMS platform of Garden City University (`grms.gardencity.university`).**  
If you wish to use this tool for another website, you may need to fine-tune the code, especially the sections handling login, question extraction, and option selection.

## Installation

### Prerequisites

1. Python 3.7 or higher.
2. [Google Chrome](https://www.google.com/chrome/) installed on your machine.
3. [ChromeDriver](https://sites.google.com/a/chromium.org/chromedriver/) compatible with your Chrome version.
4. Required Python packages.

### Steps

1. Clone this repository:
   ```bash
   git clone https://github.com/manohar1404/QuizAutomationBot.git
   cd quiz-automation
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Set up your Groq API key:
   - Replace `your_groq_api_key` in the script with your actual API key.

## Usage

1. Launch the tool:
   ```bash
   python main.py
   ```

2. Provide your login credentials and navigate to the quiz page manually.

3. Follow on-screen prompts to start the automation process.

## File Structure

- **main.py**: Contains the main script for automation.
- **requirements.txt**: Lists the Python dependencies.

## Dependencies

- `selenium`: For browser automation.
- `pytesseract`: For image-based text extraction.
- `groq`: For AI-powered question analysis.
- `re`, `urllib.parse`: For data handling and URL parsing.

Install them via:
```bash
pip install selenium pytesseract groq
```

## Limitations

- Configured specifically for the GRMS platform of Garden City University.
- Requires a valid Groq API key.
- May need adjustments for non-standard quiz interfaces or other platforms.

## Contributing

1. Fork the repository.
2. Create a feature branch:
   ```bash
   git checkout -b feature-name
   ```
3. Commit your changes:
   ```bash
   git commit -m "Description of changes"
   ```
4. Push to the branch:
   ```bash
   git push origin feature-name
   ```
5. Open a pull request.

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
