# Itqan AI (إتقان AI) - Real-Time Quran Recitation & Tajweed Analyzer

![Itqan AI Screenshot]([result-image.png](https://github.com/Waqar-Hassan786/Itqan-AI-/blob/main/result-image/result-image.jpg))

**Itqan AI is a state-of-the-art web application designed to help users perfect their Quran recitation (Tilawah) by providing real-time, word-by-word feedback on their pronunciation and Tajweed rules. Using a sophisticated pipeline of AI models, it listens to your recitation, transcribes it, and meticulously analyzes it for accuracy.**

[![AI Engine](https://img.shields.io/badge/AI_Engine-Azure_GPT--4_&_Whisper-0078D4?logo=microsoftazure)](https://azure.microsoft.com/en-us/services/openai-service/)
[![Framework](https://img.shields.io/badge/Framework-Flask-black.svg?logo=flask)](https://flask.palletsprojects.com/)
[![Frontend](https://img.shields.io/badge/Frontend-Bootstrap_5_&_JS-7952B3?logo=bootstrap)](https://getbootstrap.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## ✨ Core Features

*   **Real-Time Recitation Analysis**: Recite ayahs directly into your browser and receive instant visual feedback.
*   **Word-by-Word Feedback**: Each word is individually color-coded based on its pronunciation accuracy:
    *   **<span style="color:green;">■</span> Green:** Correct pronunciation according to Tajweed rules.
    *   **<span style="color:red;">■</span> Red:** Incorrect pronunciation (e.g., wrong letter, incorrect vowel/diacritic, or flawed letter characteristic).
    *   **<span style="color:orange;">■</span> Yellow:** Skipped or missing word.
*   **Strict Tajweed Evaluation**: Leverages a powerful **Azure GPT-4** model with a meticulously crafted prompt to act as a strict Tajweed examiner, going beyond simple text comparison.
*   **High-Performance Transcription**: Utilizes a fine-tuned **ONNX Whisper model** for fast and accurate transcription of Arabic speech, even in noisy environments.
*   **Interactive UI**: A beautiful and intuitive interface with a focus on the Arabic language, including right-to-left (RTL) support and custom Quranic fonts.
*   **Asynchronous Processing Queue**: A smart frontend queue manages audio processing, allowing for a smooth user experience without overwhelming the backend.

## 🛠️ Technology & Architecture

Itqan AI is built on a sophisticated pipeline that connects the user interface to a powerful AI backend.

| Component              | Technology / Service                                                                                                                                                                                                         | Purpose                                                                                                 |
| ---------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------- |
| **Web Framework**      | ![Flask](https://img.shields.io/badge/-Flask-000000?logo=flask)                                                                                                                                                              | Serves the frontend application and handles API requests.                                               |
| **Frontend**           | ![HTML5](https://img.shields.io/badge/-HTML5-E34F26?logo=html5) ![Bootstrap](https://img.shields.io/badge/-Bootstrap-7952B3?logo=bootstrap) ![JavaScript](https://img.shields.io/badge/-JavaScript-F7DF1E?logo=javascript)       | Captures audio via the Web Audio API and displays real-time results.                                    |
| **Audio Transcription**| **ONNX Whisper API** (via `requests`)                                                                                                                                                                                        | Converts the user's spoken recitation from audio (WAV) into text with high accuracy.                    |
| **Tajweed Analysis**   | ![Azure OpenAI](https://img.shields.io/badge/-Azure_OpenAI_GPT--4-0078D4?logo=microsoftazure)                                                                                                                                 | Compares the transcribed text against the original ayah and performs a strict, rule-based analysis.     |
| **Audio Conversion**   | ![FFmpeg](https://img.shields.io/badge/-FFmpeg-007824?logo=ffmpeg)                                                                                                                                                           | Converts the browser's native WebM audio format into the WAV format required by the Whisper model.      |

---

## 🚀 Getting Started

To run Itqan AI locally, you will need Python, FFmpeg, and API keys for the AI services.

### 1. Prerequisites

*   **Python 3.9+**
*   **FFmpeg**: Essential for audio conversion. Download from the [official website](https://ffmpeg.org/download.html) and ensure it's in your system's PATH or provide the direct path in `app.py`.
*   **API Keys & Endpoints**: Create a `.env` file in the root directory and populate it with your credentials:

    ```env
    # Azure OpenAI Credentials
    AZURE_OPENAI_KEY="your_azure_openai_key"
    AZURE_OPENAI_ENDPOINT="your_azure_openai_endpoint"

    # URL to your deployed ONNX Whisper Transcription API
    ONNX_WHISPER_API_URL="your_ngrok_or_deployment_url_for_whisper"
    ```

### 2. Clone & Install Dependencies

```bash
# Clone the repository
git clone https://github.com/Waqar-Hassan786/itqan-ai.git
cd itqan-ai

# Set up a virtual environment
python -m venv venv
# Activate it (Windows)
venv\Scripts\activate
# Activate it (macOS/Linux)
source venv/bin/activate

# Install the required packages
pip install -r requirements.txt
```

### 3. Run the Application

Once the setup is complete, run the Flask application:

```bash
flask run
```

Navigate to `http://127.0.0.1:5000` in your browser to start using Itqan AI.

## 🤝 Contributing

Contributions are welcome and highly appreciated! If you have ideas for new features, bug fixes, or improvements, please feel free to:

1.  Fork the repository.
2.  Create a new feature branch (`git checkout -b feature/NewFeature`).
3.  Commit your changes (`git commit -m 'Add some NewFeature'`).
4.  Push to the branch (`git push origin feature/NewFeature`).
5.  Open a Pull Request.

## 📄 License

This project is licensed under the MIT License. See the `LICENSE` file for more details.

## 🙏 Acknowledgments

This project would not be possible without the incredible advancements in AI and the open-source community. Special thanks to:
*   OpenAI for the powerful GPT and Whisper models.
*   The developers of Flask, Bootstrap, and FFmpeg.
*   The broader community working on tools for the preservation and proper recitation of the Holy Quran.

---

*Developed with a passion for technology and a deep respect for the Holy Quran by Waqar Hassan.*
