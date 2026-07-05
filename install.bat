@echo off
echo ============================================================
echo AUTONOMOUS AI SYSTEM - INSTALLATION SCRIPT
echo ============================================================
echo.

:: Check Python installation
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.9+ from https://www.python.org/
    pause
    exit /b 1
)

echo [1/6] Checking Python version...
python -c "import sys; exit(0 if sys.version_info >= (3, 9) else 1)"
if errorlevel 1 (
    echo ERROR: Python 3.9+ is required
    pause
    exit /b 1
)
echo Python version OK

:: Check CUDA availability
echo.
echo [2/6] Checking for NVIDIA GPU...
nvidia-smi >nul 2>&1
if errorlevel 1 (
    echo WARNING: NVIDIA GPU not detected or drivers not installed
    echo The system will run on CPU only (slower)
    set USE_CPU=1
) else (
    echo NVIDIA GPU detected
    set USE_CPU=0
)

:: Create virtual environment
echo.
echo [3/6] Creating virtual environment...
if exist venv (
    echo Virtual environment already exists
) else (
    python -m venv venv
    echo Virtual environment created
)

:: Activate virtual environment
echo.
echo [4/6] Activating virtual environment...
call venv\Scripts\activate.bat

:: Upgrade pip
echo.
echo [5/6] Upgrading pip...
python -m pip install --upgrade pip

:: Install PyTorch
echo.
echo [6/6] Installing PyTorch...
if "%USE_CPU%"=="1" (
    echo Installing CPU version...
    pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
) else (
    echo Installing CUDA version...
    pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
)

:: Install other requirements
echo.
echo [7/8] Installing required packages...
pip install -r requirements.txt

:: Download models
echo.
echo [8/8] Downloading AI models (this may take a while)...
python -c "from transformers import AutoTokenizer, AutoModelForCausalLM; from sentence_transformers import SentenceTransformer; import whisper; tokenizer = AutoTokenizer.from_pretrained('TinyLlama/TinyLlama-1.1B-Chat-v1.0', cache_dir='.autonomous_ai/models'); model = AutoModelForCausalLM.from_pretrained('TinyLlama/TinyLlama-1.1B-Chat-v1.0', cache_dir='.autonomous_ai/models'); embed_model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2', cache_folder='.autonomous_ai/models'); whisper_model = whisper.load_model('base', download_root='.autonomous_ai/models'); print('Models downloaded successfully')"

echo.
echo ============================================================
echo INSTALLATION COMPLETE!
echo ============================================================
echo.
echo To start the AI system:
echo   1. Activate the virtual environment: venv\Scripts\activate.bat
echo   2. Run the system: python main.py
echo.
echo For voice activation, say: "Hey Assistant"
echo.
pause
