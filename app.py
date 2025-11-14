from flask import Flask, request, render_template, jsonify
from openai import AzureOpenAI
import io, os, json, subprocess
import requests
from dotenv import load_dotenv
from functools import lru_cache
import logging

load_dotenv()

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration
AZURE_OPENAI_KEY = ""
AZURE_OPENAI_ENDPOINT = ""
GPT4_DEPLOYMENT = "gpt4-tajweed"

# URL for your ONNX Whisper model running on Colab via ngrok
ONNX_WHISPER_API_URL = ""

FFMPEG_PATH = r"C:\Users\DELL\Desktop\finnal\ffmpeg.exe"

if not all([AZURE_OPENAI_KEY, AZURE_OPENAI_ENDPOINT, ONNX_WHISPER_API_URL]):
    logger.warning("Missing required environment variables!")

client = AzureOpenAI(
    api_key=AZURE_OPENAI_KEY,
    azure_endpoint=AZURE_OPENAI_ENDPOINT,
    api_version="2024-02-15-preview"
)

# ========================================
# 🎧 Audio Processing
# ========================================
def convert_webm_to_wav_bytes(webm_data):
    """Convert WebM to WAV format"""
    try:
        command = [
            FFMPEG_PATH,
            '-i', 'pipe:0',
            '-ar', '16000',
            '-ac', '1',
            '-f', 'wav',
            'pipe:1'
        ]
        process = subprocess.Popen(
            command,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        wav_bytes, stderr = process.communicate(input=webm_data, timeout=30)

        if process.returncode != 0:
            raise IOError(stderr.decode())
        return wav_bytes
    except Exception as e:
        logger.error(f"Conversion error: {str(e)}")
        raise

def transcribe_via_onnx_api(wav_bytes, max_retries=2):
    """Transcribe audio via ONNX API"""
    for attempt in range(max_retries):
        try:
            files = {'audio_file': ('audio.wav', io.BytesIO(wav_bytes), 'audio/wav')}
            response = requests.post(ONNX_WHISPER_API_URL, files=files, timeout=60)
            response.raise_for_status()
            
            data = response.json()
            transcription = data.get("transcription", "").strip()
            
            if transcription:
                logger.info(f"✅ Transcription: {transcription}")
                return transcription
        except Exception as e:
            logger.warning(f"Attempt {attempt + 1}: {str(e)}")
            if attempt < max_retries - 1:
                continue
    
    return ""

# ========================================
# 🕌 STRICT TAJWEED ANALYSIS
# ========================================
def analyze_tajweed_strict(reference, spoken):
    """
    STRICT word-by-word Tajweed analysis
    
    Rules:
    - "correct" = Word is pronounced PERFECTLY with all Tajweed rules
    - "incorrect" = Word has ANY error (wrong letters, wrong diacritics, wrong pronunciation)
    - "skipped" = Word is COMPLETELY missing from spoken text
    
    IMPORTANT: Be VERY STRICT:
    - If 1 letter is wrong → INCORRECT (RED)
    - If pronunciation is slightly off → INCORRECT (RED)
    - If Tajweed rule not followed → INCORRECT (RED)
    - Only mark CORRECT if ALL is perfect
    """
    
    if not reference or not spoken:
        return [], 0, 0

    ref_words = reference.split()
    
    # STRICT prompt for OpenAI
    prompt = f"""You are a VERY STRICT Quran Tajweed examiner. 

YOUR TASK: Compare SPOKEN recitation WORD-BY-WORD against REFERENCE ayah.

RULES (BE STRICT):
1. "correct" = Word pronounced PERFECTLY with all Tajweed rules (makhaarij, ghunna, idghaam, etc)
2. "incorrect" = Word has ANY pronunciation error (wrong letters, wrong tashkeel, wrong letter sound)
3. "skipped" = Word is COMPLETELY MISSING from spoken text

IMPORTANT STRICTNESS RULES:
- If speaker says different letter → INCORRECT (RED)
- If diacritics/vowels wrong → INCORRECT (RED)
- If letter characteristics wrong (emphatic vs non-emphatic) → INCORRECT (RED)
- If Tajweed rules violated → INCORRECT (RED)
- Only mark CORRECT if EXACTLY right pronunciation

Example:
- Reference: الرَّحْمَـٰنِ (with specific diacritics)
- If spoken: الرَحمَان (missing/wrong diacritics) → INCORRECT
- If spoken: الرَّحْمان (different pronunciation) → INCORRECT
- If spoken perfectly: الرَّحْمَـٰنِ → CORRECT

RETURN FORMAT - ONLY valid JSON array (no explanation):
[
  {{"word": "الحمد", "status": "correct"}},
  {{"word": "لله", "status": "incorrect", "reason": "wrong letter pronunciation"}},
  {{"word": "الرحمن", "status": "incorrect", "reason": "Raá not properly pronounced"}},
  {{"word": "الرحيم", "status": "skipped"}}
]

Reference Ayah (with diacritics): {reference}
Spoken Text: {spoken}

RETURN ONLY THE JSON ARRAY - NO EXPLANATIONS"""

    try:
        response = client.chat.completions.create(
            model=GPT4_DEPLOYMENT,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
            max_tokens=2000
        )
        text = response.choices[0].message.content.strip()
        
        json_start = text.find('[')
        json_end = text.rfind(']') + 1
        
        if json_start >= 0 and json_end > json_start:
            json_str = text[json_start:json_end]
            analysis = json.loads(json_str)
            
            # Count correct words
            correct_count = sum(1 for item in analysis if item.get("status") == "correct")
            total_count = len(ref_words)
            
            logger.info(f"✅ Strict Analysis: {correct_count}/{total_count} correct")
            logger.info(f"Analysis details: {json.dumps(analysis, ensure_ascii=False)}")
            
            return analysis, correct_count, total_count
            
    except Exception as e:
        logger.error(f"GPT-4 error: {str(e)}")
    
    return [], 0, 0

# ========================================
# 🎨 WORD HIGHLIGHTING - RED FOR ERRORS
# ========================================
@app.route('/get_surahs')
def get_surahs():
    """Return all surahs from JSON"""
    try:
        surah_data = load_surah_data()
        return jsonify(surah_data)
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return jsonify(status="error", message=str(e)), 500

def highlight_words_strict(reference, analysis):
    """
    Highlight with STRICT coloring:
    - GREEN = Correct (perfectly pronounced)
    - RED = Incorrect (any error - wrong letter, wrong pronunciation)
    - YELLOW = Skipped (missing completely)
    """
    if not analysis:
        words = reference.split()
        return " ".join([f'<span style="padding:4px 6px;">{w}</span>' for w in words])
    
    words = reference.split()
    html_parts = []
    
    # Create word lookup
    analysis_map = {}
    for item in analysis:
        word = item.get("word", "").strip()
        if word:
            analysis_map[word] = item

    for word in words:
        clean_word = word.strip()
        if not clean_word:
            continue

        analysis_item = analysis_map.get(clean_word, {})
        status = analysis_item.get("status", "skipped")
        reason = analysis_item.get("reason", "")

        if status == "correct":
            # ✅ GREEN - Correct pronunciation
            html_parts.append(
                f'<span style="background-color: #90EE90; color: #1e5631; padding: 6px 8px; border-radius: 4px; margin: 2px; display: inline-block; font-weight: bold; border: 2px solid #27ae60;">{clean_word}</span>'
            )
        elif status == "incorrect":
            # ❌ RED - Wrong pronunciation (ANY error)
            html_parts.append(
                f'<span style="background-color: #FFB6B6; color: #8B0000; padding: 6px 8px; border-radius: 4px; margin: 2px; display: inline-block; font-weight: bold; border: 2px solid #e74c3c; text-decoration: underline red 2px;" title="{reason}">{clean_word}</span>'
            )
        elif status == "skipped":
            # ⚠️ YELLOW - Missing word
            html_parts.append(
                f'<span style="background-color: #FFD700; color: #b8860b; padding: 6px 8px; border-radius: 4px; margin: 2px; display: inline-block; font-weight: bold; border: 2px solid #f39c12; text-decoration: underline wavy 2px;">{clean_word}</span>'
            )
        else:
            html_parts.append(
                f'<span style="padding: 4px 6px; margin: 2px;">{clean_word}</span>'
            )

    return " ".join(html_parts)

# ========================================
# 📂 Load Surah Data
# ========================================
@lru_cache(maxsize=1)
def load_surah_data():
    try:
        with open('surahs.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        logger.error("surahs.json not found")
        return {}

# ========================================
# 🌐 Routes
# ========================================


@app.route('/')
def index():
    try:
        return render_template('first.html')
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return f"Error: {str(e)}", 500
    

@app.route('/home/<surahIndex>')
def home(surahIndex):
    try:
        surah_data = load_surah_data()
        if not surah_data or "1" not in surah_data:
            return "Error: Surah data missing", 500
        return render_template('index.html', surah_data=surah_data[surahIndex])
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return f"Error: {str(e)}", 500
    

        
@app.route('/analyze_ayah', methods=['POST'])
def analyze_ayah():
    """Analyze ayah with STRICT Tajweed rules"""
    try:
        if 'audio' not in request.files:
            return jsonify(status="error", message="No audio"), 400
        
        file = request.files['audio']
        ayah_text = request.form.get('ayah_text', '').strip()
        ayah_num = request.form.get('ayah_num', '0')

        if not file or not ayah_text:
            return jsonify(status="error", message="Missing data"), 400

        logger.info(f"Processing ayah {ayah_num}: {ayah_text}")

        # Convert audio
        audio_data = file.read()
        if len(audio_data) < 100:
            return jsonify(status="error", message="Audio too short"), 400

        wav_bytes = convert_webm_to_wav_bytes(audio_data)

        # Transcribe
        spoken_text = transcribe_via_onnx_api(wav_bytes)
        if not spoken_text:
            return jsonify(status="error", message="Transcription failed"), 503

        logger.info(f"Spoken text: {spoken_text}")

        # STRICT ANALYSIS
        analysis, correct_count, total_count = analyze_tajweed_strict(ayah_text, spoken_text)

        # Generate highlighting
        highlighted_html = highlight_words_strict(ayah_text, analysis)
        
        # Calculate accuracy
        accuracy = round((correct_count / total_count * 100), 1) if total_count > 0 else 0

        logger.info(f"Result: {correct_count}/{total_count} = {accuracy}%")
        logger.info(f"Analysis: {json.dumps(analysis, ensure_ascii=False)}")

        return jsonify(
            status="success",
            ayah_num=int(ayah_num),
            reference=ayah_text,
            spoken=spoken_text,
            result=highlighted_html,
            analysis=analysis,
            accuracy=accuracy,
            correct_words=correct_count,
            total_words=total_count
        )

    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return jsonify(status="error", message=str(e)), 500

@app.route('/health')
def health():
    return jsonify(status="ok", message="Server running")

if __name__ == '__main__':
    app.run(debug=True,host='0.0.0.0', port=5000)