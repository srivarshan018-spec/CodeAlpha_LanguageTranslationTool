\# 🌐 Lingua AI 3.0



\### Intelligent Offline AI Language Translation Tool



!\[Python](https://img.shields.io/badge/Python-3.12-blue?logo=python)

!\[Platform](https://img.shields.io/badge/Platform-Windows-blue?logo=windows)

!\[GUI](https://img.shields.io/badge/GUI-CustomTkinter-green)

!\[AI](https://img.shields.io/badge/AI-NLLB--200-purple)

!\[Translation](https://img.shields.io/badge/Translation-Offline-success)

!\[Internship](https://img.shields.io/badge/Internship-CodeAlpha-orange)



\## 📖 About the Project



Lingua AI 3.0 is an AI-powered multilingual language

translation application developed using Python as part

of the CodeAlpha Artificial Intelligence Internship.



The application uses Meta's NLLB-200 Distilled 600M

neural machine translation model to translate text

without requiring an active internet connection

after the initial model download.



It provides a modern graphical interface with voice

recognition, text-to-speech, document translation,

automatic language detection and translation history.



\## ✨ Features



\- 🌍 Offline AI-powered text translation

\- 🗣️ 25 supported translation languages

\- 🔍 Automatic source language detection

\- 🎙️ Voice input and speech recognition

\- 🔊 Text-to-speech conversion

\- 📄 PDF, DOCX and TXT document import

\- 💾 Translation export in TXT and DOCX formats

\- 🕒 Translation history using SQLite

\- 🔎 Searchable language selection

\- 🔄 Language swapping

\- 📋 Copy and clear options

\- 🌙 Dark and light themes

\- 📝 Long text translation with automatic chunking

\- ⚡ Background processing and error handling

\- 🚫 No external API key required for text translation

\- 🚫 No daily online translation request quota



\## 🧠 AI Translation Model



\- Model: NLLB-200 Distilled 600M

\- Developed by: Meta AI

\- Architecture: Transformer

\- Parameters: 600 million

\- Execution: Local CPU inference

\- Model size: Approximately 2.5 GB

\- Model license: CC-BY-NC 4.0



Model:

https://huggingface.co/facebook/nllb-200-distilled-600M



The underlying model supports around 200 languages.

The current application integrates 25 language codes.



\## 🌍 Supported Languages



| | | |

|---|---|---|

| English | Tamil | Hindi |

| Telugu | Malayalam | Kannada |

| Bengali | Marathi | Gujarati |

| Urdu | French | German |

| Spanish | Italian | Portuguese |

| Russian | Japanese | Korean |

| Simplified Chinese | Traditional Chinese | Arabic |

| Thai | Turkish | Vietnamese |

| Indonesian | | |



\## 🛠️ Technologies Used



| Technology | Purpose |

|---|---|

| Python 3.12 | Programming language |

| CustomTkinter | Graphical user interface |

| NLLB-200 | Neural machine translation |

| PyTorch | AI model execution |

| Hugging Face Transformers | Model integration |

| SentencePiece | Text tokenization |

| Langdetect | Automatic language detection |

| Googletrans | Language name mapping |

| SpeechRecognition | Voice recognition |

| gTTS | Text-to-speech |

| Pygame | Audio playback |

| PyMuPDF | PDF text extraction |

| python-docx | Word document processing |

| SQLite | Translation history |

| Threading and Asyncio | Background processing |



\## 📸 Application Screenshots





\### 🖥️ Main Dashboard



!\[Main Dashboard](screenshots/dashboard.png)



\### 🌍 Offline AI Translation



!\[Offline Translation](screenshots/translation.png)



\### 🔍 Automatic Language Detection



!\[Auto Detection](screenshots/auto\_detect.png)



\### 🕒 Translation History



!\[Translation History](screenshots/history.png)



\### ☀️ Light Mode



!\[Light Mode](screenshots/light\_mode.png)





\## 📁 Project Structure



&#x20;   CodeAlpha\_LanguageTranslationTool/

&#x20;   ├── translator.py

&#x20;   ├── offline\_engine.py

&#x20;   ├── requirements.txt

&#x20;   ├── README.md

&#x20;   ├── .gitignore

&#x20;   └── screenshots/



The translation\_history.db file is automatically

created when the application runs.



The AI model is stored in the local Hugging Face

cache and is not included in the GitHub repository.



\## 💻 System Requirements



\- Windows 10 or Windows 11

\- Python 3.12

\- 8 GB RAM recommended for basic CPU inference

\- At least 5 GB of available storage

\- Internet connection for initial setup

\- Microphone for voice recognition

\- Dedicated GPU is not required



\## 🚀 Installation



\### 1. Clone the repository



&#x20;   git clone https://github.com/srivarshan018-spec/CodeAlpha\_LanguageTranslationTool.git



\### 2. Open the project folder



&#x20;   cd CodeAlpha\_LanguageTranslationTool



\### 3. Install CPU-only PyTorch



&#x20;   py -3.12 -m pip install torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu



\### 4. Install the remaining dependencies



&#x20;   py -3.12 -m pip install -r requirements.txt



\### 5. Download the AI model



Keep your internet connection enabled.



Run the following commands in PowerShell:



&#x20;   $env:HF\_HUB\_OFFLINE = "0"

&#x20;   $env:TRANSFORMERS\_OFFLINE = "0"



&#x20;   py -3.12 -c "from transformers import AutoTokenizer, AutoModelForSeq2SeqLM; AutoTokenizer.from\_pretrained('facebook/nllb-200-distilled-600M'); AutoModelForSeq2SeqLM.from\_pretrained('facebook/nllb-200-distilled-600M')"



The initial model download is approximately 2.5 GB.



\### 6. Enable offline mode



After the model has downloaded successfully, run:



&#x20;   $env:HF\_HUB\_OFFLINE = "1"

&#x20;   $env:TRANSFORMERS\_OFFLINE = "1"



\### 7. Run the application



&#x20;   py -3.12 translator.py



Text translation can now work without an internet

connection.



Set the offline environment variables again when

opening a new PowerShell session.



\## 📌 How to Use



1\. Launch Lingua AI 3.0.

2\. Select the source and target languages.

3\. Alternatively, select Auto Detect.

4\. Enter text or import a document.

5\. Click Translate Now.

6\. Wait for the AI model to generate the translation.

7\. Listen to, copy or export the translated text.

8\. Access previous translations using Translation History.



\## 🔐 Privacy



Text translation is processed locally on the user's

computer using the downloaded AI model.



Translation history is stored locally using SQLite.



Voice recognition and text-to-speech use online

services and require an internet connection.



\## ⚠️ Limitations



\- The initial AI model download requires internet.

\- The first translation may take longer due to model loading.

\- Translation speed depends on CPU and available RAM.

\- Voice recognition and text-to-speech require internet.

\- Automatic language detection may be inaccurate for short text.

\- Only 25 language codes are currently integrated.

\- Scanned PDFs and image translation are not supported.

\- Long documents may require additional processing time.

\- AI-generated translations may contain inaccuracies.

\- The NLLB-200 model is licensed for non-commercial use.



\## 🔮 Future Enhancements



\- Expand translation support to around 200 languages

\- Offline speech recognition

\- Offline text-to-speech

\- Improved automatic language detection

\- Faster AI model inference

\- Real-time conversation translation

\- Mobile application support

\- Standalone Windows executable



\## 🎓 Internship Details



\- Organization: CodeAlpha

\- Domain: Artificial Intelligence

\- Project: Language Translation Tool

\- Application Name: Lingua AI 3.0



\## 👨‍💻 Developer



\*\*K V Srivarshan\*\*



Information Technology Student



GitHub: \[srivarshan018-spec](https://github.com/srivarshan018-spec)



\## 🙏 Acknowledgements



\- CodeAlpha

\- Meta AI

\- Hugging Face

\- PyTorch

\- CustomTkinter

\- Open-source Python community



\## ⭐ Support



If you find this project useful, consider giving

the repository a star.



\---



Developed as part of the CodeAlpha AI Internship.

